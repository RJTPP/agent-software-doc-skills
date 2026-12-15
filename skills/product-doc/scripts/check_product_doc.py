#!/usr/bin/env python3
# Script: check_product_doc.py (product-doc skill only; not duplicated)
# Version: 1.0.0
# Updated-On: 2026-12-15
"""Check the structure of a project's product vision and PRD.

Deterministic checks only: required sections and metadata, vision length,
principle and non-goal counts, outcome IDs, story and requirement shape, ID
format, and leftover template placeholders. Cross-document links (dangling or
duplicate IDs) are checked by check_doc_trace.py. Prints failures only, then
one summary line.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPT_VERSION = "1.0.0"
DEFAULT_MAX_VISION_WORDS = 700

VISION_SECTIONS: list[tuple[str, str]] = [
    ("One-Liner", r"one[\s-]*liner"),
    ("Why It Exists", r"why\s+it\s+exists"),
    ("For Whom, And Not For Whom", r"for\s+whom"),
    ("The Job And The Switch", r"\bjob\b"),
    ("Feel And Mental Model", r"\bfeel\b"),
    ("Principles", r"principles"),
    ("Non-Goals And Appetite", r"non[\s-]*goals"),
    ("Outcomes", r"outcomes"),
    ("Leaps Of Faith", r"leaps?\s+of\s+faith"),
]
# (name, heading pattern, Full only), in template order.
PRD_SECTIONS: list[tuple[str, str, bool]] = [
    ("Goals Served", r"goals\s+served", False),
    ("User Stories", r"(?:user\s+|job\s+)?stories", False),
    ("Functional Requirements", r"^functional\s+requirements", False),
    ("Non-Functional Requirements", r"non[\s-]*functional\s+requirements", True),
    ("Key Entities", r"key\s+entities", True),
    ("Success Criteria", r"success\s+criteria", True),
    ("Out Of Scope This Release", r"out\s+of\s+scope", False),
    ("Assumptions And Open Questions", r"open\s+questions", False),
    ("Technical Questions For Design", r"technical\s+questions", True),
    ("Clarifications", r"clarifications", True),
    ("Definition Of Done", r"definition\s+of\s+done", True),
    ("Retired IDs", r"retired\s+ids?", False),
]
PRD_PATTERN = {name: pattern for name, pattern, _ in PRD_SECTIONS}
VISION_PATTERN = dict(VISION_SECTIONS)

ID_PREFIXES = r"(?:G|US|FR|NFR|SC|Q)"
MALFORMED_ID_RE = re.compile(rf"\b({ID_PREFIXES}-\d{{1,2}}|ADR-\d{{1,3}})\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
META_RE = re.compile(r"^\s*[-*+]\s+(?:\*\*)?([A-Za-z][A-Za-z ]*?)(?:\*\*)?\s*:\s*(.*?)\s*$")
TOP_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+(.*)$")
STORY_HEADING_RE = re.compile(r"^(US-\d{3,})\b(.*)$")
PRIORITY_RE = re.compile(r"\(\s*P[123]\s*\)")
GOAL_LINE_RE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Goals?(?:\*\*)?\s*:\s*(.*)$", re.I)
GOAL_ID_RE = re.compile(r"\bG-\d{3,}\b")
REQ_ITEM_RE = re.compile(r"^[-*+]\s+(?:\*\*|`)?((?:FR|NFR)-\d{3,})(?:\*\*|`)?(.*)$")
REQ_LINK_RE = re.compile(r"^\s*\[\s*(?:US|G)-\d{3,}(?:\s*,\s*(?:US|G)-\d{3,})*\s*\]")
QUESTION_ITEM_RE = re.compile(r"^[-*+]\s+(?:\*\*|`)?(Q-\d{3,})(?:\*\*|`)?(.*)$")
TABLE_ROW_RE = re.compile(r"^\|(.*)\|\s*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
HTML_TAGS = "br|details|summary|kbd|sub|sup|b|i|em|strong|code|a|img|p|div|span|ul|ol|li|table|tr|td|th"
PLACEHOLDER_RE = re.compile(rf"<(?!/?(?:{HTML_TAGS})\b)(?!https?:|mailto:)[A-Za-z][^<>\n]*>")
MARKER_RE = re.compile(r"\b(TODO|TBD|FIXME|YYYY-MM-DD)\b|\b[A-Z]{1,3}-NNNN?\b")
PROPOSED_RE = re.compile(r"\(\s*proposed\s*[—–-]+\s*confirm\s*\)", re.I)


@dataclass
class Finding:
    level: str  # error | warning
    code: str
    location: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"level": self.level, "code": self.code, "location": self.location, "message": self.message}


@dataclass
class Line:
    number: int
    text: str  # HTML comments removed; inline code kept
    plain: str  # HTML comments and inline code removed


@dataclass
class Section:
    title: str
    line: int
    lines: list[Line]


@dataclass
class Document:
    rel: str
    title_line: int | None
    metadata: dict[str, tuple[str, int]]
    sections: list[Section]
    lines: list[Line]

    def find(self, pattern: str) -> Section | None:
        for section in self.sections:
            if re.search(pattern, section.title, re.I):
                return section
        return None


class Report:
    def __init__(self) -> None:
        self.findings: list[Finding] = []

    def add(self, level: str, code: str, location: str, message: str) -> None:
        self.findings.append(Finding(level, code, location, message))

    def count(self, level: str) -> int:
        return sum(1 for f in self.findings if f.level == level)


def _strip_comments(text: str) -> str:
    """Remove HTML comments, keeping line numbers stable."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def _strip_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def parse_document(path: Path, rel: str) -> Document:
    """Split a Markdown file into metadata bullets and level-2 sections, skipping fenced code."""
    raw_lines = _strip_comments(path.read_text(encoding="utf-8", errors="replace")).splitlines()
    lines: list[Line] = []
    in_code = False
    for number, raw in enumerate(raw_lines, start=1):
        if raw.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code:
            continue
        lines.append(Line(number, raw, _strip_code(raw)))

    title_line: int | None = None
    metadata: dict[str, tuple[str, int]] = {}
    sections: list[Section] = []
    current: Section | None = None
    for line in lines:
        heading = HEADING_RE.match(line.text)
        if heading and len(heading.group(1)) == 1 and title_line is None:
            title_line = line.number
            continue
        if heading and len(heading.group(1)) == 2:
            current = Section(heading.group(2).strip(), line.number, [])
            sections.append(current)
            continue
        if current is None:
            meta = META_RE.match(line.text)
            if meta:
                metadata.setdefault(meta.group(1).strip().lower(), (meta.group(2).strip(), line.number))
            continue
        current.lines.append(line)
    return Document(rel, title_line, metadata, sections, lines)


def top_items(section: Section) -> list[Line]:
    """Top-level (unindented) list items in a section."""
    return [line for line in section.lines if TOP_ITEM_RE.match(line.text)]


def table_rows(section: Section) -> list[tuple[Line, list[str]]]:
    rows: list[tuple[Line, list[str]]] = []
    for line in section.lines:
        match = TABLE_ROW_RE.match(line.text.strip())
        if not match:
            continue
        cells = [cell.strip() for cell in match.group(1).split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
            continue
        rows.append((line, cells))
    return rows


@dataclass
class Story:
    id: str
    line: int
    has_priority: bool
    has_goal: bool = False
    has_scenario: bool = False


def collect_stories(sections: list[Section]) -> list[Story]:
    """Stories are headings that start with a US- ID; their body runs to the next heading."""
    stories: list[Story] = []
    for section in sections:
        story: Story | None = None
        for line in section.lines:
            heading = HEADING_RE.match(line.text)
            if heading:
                found = STORY_HEADING_RE.match(re.sub(r"^[`*]+", "", heading.group(2)))
                story = None
                if found:
                    story = Story(found.group(1), line.number, bool(PRIORITY_RE.search(heading.group(2))))
                    stories.append(story)
                continue
            if story is None:
                continue
            goal = GOAL_LINE_RE.match(line.plain)
            if goal and GOAL_ID_RE.search(goal.group(1)):
                story.has_goal = True
            if re.search(r"\bgiven\b", line.plain, re.I) and re.search(r"\bthen\b", line.plain, re.I):
                story.has_scenario = True
    return stories


def _loc(doc: Document, line: int | None) -> str:
    return f"{doc.rel}:{line}" if line else doc.rel


def check_common(doc: Document, report: Report) -> None:
    for line in doc.lines:
        for match in PLACEHOLDER_RE.finditer(line.plain):
            report.add("error", "placeholder", _loc(doc, line.number), f"template placeholder left in: {match.group(0)}")
        for match in MARKER_RE.finditer(line.plain):
            report.add("error", "placeholder", _loc(doc, line.number), f"unfinished marker left in: {match.group(0)}")
        for match in MALFORMED_ID_RE.finditer(line.plain):
            report.add("error", "id-malformed", _loc(doc, line.number),
                       f"{match.group(1)} is not a valid ID (use at least three digits, four for ADRs)")
    if doc.title_line is None:
        report.add("error", "missing-title", doc.rel, "no '# ' title line")


def check_sections(doc: Document, required: list[tuple[str, str]], report: Report) -> None:
    positions: list[int] = []
    for name, pattern in required:
        found = None
        for index, section in enumerate(doc.sections):
            if re.search(pattern, section.title, re.I):
                found = index
                break
        if found is None:
            report.add("error", "missing-section", doc.rel, f"missing '## {name}' section")
        else:
            positions.append(found)
    if positions != sorted(positions):
        report.add("warning", "section-order", doc.rel, "required sections are out of the template order")


def check_metadata(doc: Document, key: str, allowed: tuple[str, ...] | None, report: Report) -> str | None:
    entry = doc.metadata.get(key.lower())
    if entry is None:
        report.add("error", "missing-metadata", doc.rel, f"missing '- {key}: ...' metadata bullet")
        return None
    value, line = entry
    if allowed is not None and value not in allowed:
        report.add("error", "bad-metadata", _loc(doc, line), f"{key} must be one of {', '.join(allowed)} (found '{value}')")
    if key == "Last Changed" and not DATE_RE.match(value):
        report.add("error", "bad-metadata", _loc(doc, line), f"Last Changed must be a YYYY-MM-DD date (found '{value}')")
    return value


def vision_word_count(doc: Document) -> int:
    first = doc.sections[0].line if doc.sections else 0
    return sum(len(WORD_RE.findall(line.text)) for line in doc.lines if line.number >= first)


def check_vision(doc: Document, max_words: int, report: Report) -> int:
    check_common(doc, report)
    status = check_metadata(doc, "Status", ("Draft", "Current"), report)
    check_metadata(doc, "Owner", None, report)
    check_metadata(doc, "Last Changed", None, report)
    check_sections(doc, VISION_SECTIONS, report)

    words = vision_word_count(doc)
    if words > max_words:
        report.add("error", "vision-too-long", doc.rel,
                   f"vision body is {words} words (limit {max_words}); cut to about one page")

    principles = doc.find(VISION_PATTERN["Principles"])
    if principles is not None:
        items = top_items(principles)
        if not 3 <= len(items) <= 5:
            report.add("error", "principles-count", _loc(doc, principles.line),
                       f"{len(items)} principles; write 3 to 5")
        for item in items:
            if not re.search(r"\bover\b", item.plain, re.I):
                report.add("warning", "principle-not-tradeoff", _loc(doc, item.number),
                           "principle is not phrased as a tradeoff ('X over Y')")

    non_goals = doc.find(VISION_PATTERN["Non-Goals And Appetite"])
    if non_goals is not None:
        items = [i for i in top_items(non_goals) if not re.match(r"^\W*appetite\b", TOP_ITEM_RE.match(i.text).group(1), re.I)]
        if not items:
            report.add("error", "non-goals-missing", _loc(doc, non_goals.line), "list at least one non-goal")

    outcomes = doc.find(VISION_PATTERN["Outcomes"])
    if outcomes is not None:
        goal_rows = [(line, cells) for line, cells in table_rows(outcomes) if re.fullmatch(r"(?:\*\*)?G-\d{3,}(?:\*\*)?", cells[0])]
        if not goal_rows:
            report.add("error", "outcomes-missing", _loc(doc, outcomes.line),
                       "define outcomes as table rows starting with a G-### ID")
        for line, cells in goal_rows:
            if re.search(r"\d", _strip_code(" ".join(cells[1:]))):
                report.add("warning", "outcome-has-number", _loc(doc, line.number),
                           "outcomes carry no numbers; put targets in the PRD success criteria")

    if status == "Current":
        for line in doc.lines:
            if PROPOSED_RE.search(line.text):
                report.add("error", "unconfirmed-text", _loc(doc, line.number),
                           "Status is Current but text is still marked '(proposed — confirm)'")
    if not any(re.match(r"^\W*stability\b", line.plain, re.I) for line in doc.lines):
        report.add("warning", "stability-footer-missing", doc.rel, "add the closing 'Stability:' line")
    return words


def check_prd(doc: Document, force_full: bool, report: Report) -> str:
    check_common(doc, report)
    check_metadata(doc, "Status", ("Draft", "Accepted"), report)
    check_metadata(doc, "Last Changed", None, report)
    derived = check_metadata(doc, "Derived From", None, report)
    if derived is not None and "vision" not in derived.lower():
        report.add("warning", "derived-from-unclear", _loc(doc, doc.metadata["derived from"][1]),
                   "Derived From should name the vision file and its commit or date")
    variant_entry = doc.metadata.get("variant")
    variant = variant_entry[0] if variant_entry else "Lite"
    if variant_entry and variant not in ("Lite", "Full"):
        report.add("error", "bad-metadata", _loc(doc, variant_entry[1]), f"Variant must be Lite or Full (found '{variant}')")
    full = force_full or variant == "Full"
    check_sections(doc, [(name, pattern) for name, pattern, full_only in PRD_SECTIONS if full or not full_only], report)

    retired = doc.find(PRD_PATTERN["Retired IDs"])
    active = [s for s in doc.sections if s is not retired]

    # Stories: priority, Goal line, scenarios.
    stories = collect_stories(active)
    for story in stories:
        location = _loc(doc, story.line)
        if not story.has_priority:
            report.add("error", "story-no-priority", location,
                       f"{story.id} heading needs a priority: '### {story.id} (P1) Title'")
        if not story.has_goal:
            report.add("error", "story-without-goal", location,
                       f"{story.id} needs a 'Goal: G-###' line directly under its heading")
        if not story.has_scenario:
            report.add("warning", "story-no-scenario", location, f"{story.id} has no Given/When/Then scenario")
    if not stories:
        report.add("error", "stories-missing", doc.rel, "define at least one story as '### US-001 (P1) Title'")

    # Requirements: ID first, story or goal in brackets, EARS 'shall'.
    requirement_sections = [doc.find(PRD_PATTERN["Functional Requirements"])]
    if full:
        requirement_sections.append(doc.find(PRD_PATTERN["Non-Functional Requirements"]))
    fr_count = 0
    for section in requirement_sections:
        if section is None:
            continue
        for item in top_items(section):
            match = REQ_ITEM_RE.match(item.text.strip())
            if not match:
                report.add("error", "requirement-no-id", _loc(doc, item.number),
                           "each requirement item must start with its ID, e.g. '- **FR-001** [US-001] ...'")
                continue
            fr_count += match.group(1).startswith("FR")
            if not REQ_LINK_RE.match(match.group(2)):
                report.add("error", "requirement-unlinked", _loc(doc, item.number),
                           f"{match.group(1)} must cite its story or goal in brackets right after the ID, e.g. [US-001]")
            if not re.search(r"\bshall\b", _strip_code(match.group(2)), re.I):
                report.add("warning", "requirement-not-ears", _loc(doc, item.number),
                           f"{match.group(1)} is not an EARS 'shall' sentence")
    if fr_count == 0 and requirement_sections[0] is not None:
        report.add("error", "requirements-missing", _loc(doc, requirement_sections[0].line),
                   "define at least one functional requirement")

    questions = doc.find(PRD_PATTERN["Assumptions And Open Questions"])
    if questions is not None:
        for item in top_items(questions):
            match = QUESTION_ITEM_RE.match(item.text.strip())
            if match and not re.search(r"\bblocks\s+(?:none\b|(?:US|FR|NFR|SC)-\d{3,})", match.group(2), re.I):
                report.add("warning", "question-blocks-nothing", _loc(doc, item.number),
                           f"{match.group(1)} should name what it blocks: '- **{match.group(1)}** blocks FR-###: ...'")

    criteria = doc.find(PRD_PATTERN["Success Criteria"])
    if full and criteria is not None:
        for line, cells in table_rows(criteria):
            if not re.fullmatch(r"(?:\*\*)?SC-\d{3,}(?:\*\*)?", cells[0]):
                continue
            if len(cells) < 2 or not re.fullmatch(r"G-\d{3,}(?:\s*,\s*G-\d{3,})*", cells[1]):
                report.add("error", "criterion-without-goal", _loc(doc, line.number),
                           f"{cells[0]} needs a vision goal ID in its second cell")
            if len(cells) < 6:
                report.add("warning", "criterion-incomplete", _loc(doc, line.number),
                           f"{cells[0]} needs ID, Goal, Signal, Metric, Baseline, and Target cells")
    return "Full" if full else "Lite"


def resolve_dir(root: Path, raw: str) -> Path:
    candidate = (root / raw).resolve()
    inside = candidate == root or root in candidate.parents
    if Path(raw).is_absolute() or ".." in Path(raw).parts or not inside:
        raise ValueError(f"--product-dir must be a relative path inside the project root: {raw}")
    return candidate


def run(args: argparse.Namespace) -> tuple[Report, dict[str, Any]]:
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError(f"project root not found: {args.root}")
    product_dir = resolve_dir(root, args.product_dir)
    vision_path, prd_path = product_dir / "vision.md", product_dir / "prd.md"
    have_vision = vision_path.is_file() and args.only in (None, "vision")
    have_prd = prd_path.is_file() and args.only in (None, "prd")
    if args.only is None and not have_vision and not have_prd:
        raise ValueError(f"no vision.md or prd.md to check in {product_dir}")

    report = Report()
    details: dict[str, Any] = {"root": str(root), "documents": {"vision": have_vision, "prd": have_prd},
                               "vision_words": None, "variant": None}
    if args.only is not None and not (have_vision or have_prd):
        missing = vision_path if args.only == "vision" else prd_path
        report.add("error", "missing-document", str(missing.relative_to(root)), f"{missing.name} not found")
    if have_vision:
        doc = parse_document(vision_path, str(vision_path.relative_to(root)))
        details["vision_words"] = check_vision(doc, args.max_vision_words, report)
    if have_prd:
        doc = parse_document(prd_path, str(prd_path.relative_to(root)))
        details["variant"] = check_prd(doc, args.full, report)
    return report, details


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check the structure of docs/product/vision.md and docs/product/prd.md.")
    parser.add_argument("--root", default=".", help="Project root (default: current directory).")
    parser.add_argument("--product-dir", default="docs/product", help="Vision and PRD folder, relative to root.")
    parser.add_argument("--only", choices=("vision", "prd"), default=None, help="Check one document only.")
    parser.add_argument("--full", action="store_true", help="Require Full PRD sections even without 'Variant: Full'.")
    parser.add_argument("--max-vision-words", type=int, default=DEFAULT_MAX_VISION_WORDS,
                        help=f"Word limit for the vision body (default: {DEFAULT_MAX_VISION_WORDS}).")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {SCRIPT_VERSION}")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        report, details = run(args)
    except ValueError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    errors, warnings = report.count("error"), report.count("warning")
    if args.format == "json":
        payload = {"version": SCRIPT_VERSION, "errors": errors, "warnings": warnings,
                   "findings": [f.as_dict() for f in report.findings], **details}
        print(json.dumps(payload, indent=2))
    else:
        for finding in report.findings:
            print(f"{finding.level.upper():7} {finding.code:24} {finding.location}: {finding.message}")
        docs = details["documents"]
        words = details["vision_words"]
        print(f"product-doc: {errors} errors, {warnings} warnings "
              f"(vision={'yes' if docs['vision'] else 'no'}"
              f"{f', {words} words' if words is not None else ''}, "
              f"prd={details['variant'] if docs['prd'] else 'no'})")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
