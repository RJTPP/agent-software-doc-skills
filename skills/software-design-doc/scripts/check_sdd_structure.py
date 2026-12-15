#!/usr/bin/env python3
# Script: check_sdd_structure.py (software-design-doc skill only; not duplicated)
# Version: 1.0.0
# Updated-On: 2026-12-15
"""Check the structure of a project's Software Design Description (Lite or Full).

Deterministic checks only: required files and headings, Document Control
bullets, an architecture diagram, Covers:/Decisions: lines under design
sections, a generated coverage table, links in the SDD, and leftover template
placeholders. Cross-document IDs (dangling or retired citations, suspect
sections) are checked by check_doc_trace.py. Prints failures only, then one
summary line.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPT_VERSION = "1.0.0"

# (name, heading pattern) in template order.
LITE_SECTIONS: list[tuple[str, str]] = [
    ("Overview And Scope", r"^overview"),
    ("Context And Constraints", r"^context"),
    ("Architecture", r"^architecture\b"),
    ("Key Flows", r"\bflows?\b"),
    ("Data", r"^data\b"),
    ("Interfaces", r"^interfaces?\b"),
    ("Decisions And Risks", r"^decisions"),
    ("Coverage", r"^coverage\b"),
]
# (file, required sections). 03-components.md lists one section per component instead.
FULL_FILES: list[tuple[str, list[tuple[str, str]]]] = [
    ("index.md", [("Overview And Scope", r"^overview"), ("Document Map", r"^document\s+map")]),
    ("01-context-and-concerns.md", [
        ("System Context", r"^system\s+context"),
        ("Constraints", r"^constraints"),
        ("Stakeholders And Concerns", r"^stakeholders"),
        ("Viewpoints And Views", r"^viewpoints"),
    ]),
    ("02-architecture.md", [
        ("Architecture Overview", r"^architecture\s+overview"),
        ("Key Flows", r"\bflows?\b"),
        ("Decisions", r"^decisions"),
    ]),
    ("03-components.md", []),
    ("04-data.md", [("Data Model", r"^data\s+model"), ("Storage And Lifecycle", r"^storage")]),
    ("05-interfaces.md", [("Provided Interfaces", r"^provided"), ("Consumed Interfaces", r"^consumed")]),
    ("06-runtime-and-deployment.md", [("Deployment", r"^deployment"), ("Operations", r"^operations")]),
    ("07-quality-and-risks.md", [("Quality Scenarios", r"^quality"), ("Risks", r"^risks")]),
    ("08-coverage.md", [("Coverage", r"^coverage\b")]),
]
# Sections that describe the document rather than the design carry no Covers:/Decisions: lines.
NON_DESIGN_RE = re.compile(r"^(document\s+map|document\s+control|coverage)\b", re.I)
COMPONENT_FIELDS = ("Responsibility", "Inputs", "Outputs", "Dependencies", "Interfaces")
SCENARIO_FIELDS = ("Stimulus", "Environment", "Response", "Measure")
STATUSES = ("Draft", "Accepted", "As-built")
DIAGRAM_FENCES = ("mermaid", "plantuml", "dot", "text", "ascii", "svgbob")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
META_RE = re.compile(r"^\s*[-*+]\s+(?:\*\*)?([A-Za-z][A-Za-z ]*?)(?:\*\*)?\s*:\s*(.*?)\s*$")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)\s*([\w+-]*)")
CITE_RE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?(Covers|Decisions)(?:\*\*)?\s*:\s*(.*?)\s*$", re.I)
COVERS_VALUE_RE = re.compile(r"^(?:none|(?:US|FR|NFR)-\d{3,}(?:\s*,\s*(?:US|FR|NFR)-\d{3,})*)\.?$", re.I)
DECISIONS_VALUE_RE = re.compile(r"^(?:none|ADR-\d{4,}(?:\s*,\s*ADR-\d{4,})*)\.?$", re.I)
REQ_ID_RE = re.compile(r"\b(?:US|FR|NFR)-\d{3,}\b")
SHA_RE = re.compile(r"^`?[0-9a-fA-F]{7,40}`?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
NUMBERED_FILE_RE = re.compile(r"^\d{2}-[a-z0-9-]+\.md$")
ADR_FILE_RE = re.compile(r"^\d{4,}-.+\.md$")
TABLE_ROW_RE = re.compile(r"^\|(.*)\|\s*$")
HTML_TAGS = "br|details|summary|kbd|sub|sup|b|i|em|strong|code|a|img|p|div|span|ul|ol|li|table|tr|td|th"
PLACEHOLDER_RE = re.compile(rf"<(?!/?(?:{HTML_TAGS})\b)(?!https?:|mailto:)[A-Za-z][^<>\n]*>")
MARKER_RE = re.compile(r"\b(TODO|TBD|FIXME|YYYY-MM-DD)\b|\b(?:ADR-NNNN|(?:US|FR|NFR|G)-NNN)\b")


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
    text: str  # HTML comments removed
    plain: str  # HTML comments and inline code removed


@dataclass
class Section:
    title: str
    line: int
    lines: list[Line] = field(default_factory=list)  # body lines outside fences
    fences: list[str] = field(default_factory=list)  # info strings of fenced blocks in the body


@dataclass
class Document:
    rel: str
    path: Path
    title_line: int | None
    metadata: dict[str, tuple[str, int]]
    sections: list[Section]  # level-2 sections
    lines: list[Line]  # all lines outside fences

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


def _loc(doc: Document, line: int | None) -> str:
    return f"{doc.rel}:{line}" if line else doc.rel


def parse_document(path: Path, rel: str) -> Document:
    """Split a Markdown file into metadata bullets and level-2 sections, recording fenced-block languages."""
    raw_lines = _strip_comments(path.read_text(encoding="utf-8", errors="replace")).splitlines()
    title_line: int | None = None
    metadata: dict[str, tuple[str, int]] = {}
    sections: list[Section] = []
    lines: list[Line] = []
    current: Section | None = None
    fence: str | None = None
    for number, raw in enumerate(raw_lines, start=1):
        opener = FENCE_RE.match(raw)
        if fence is not None:
            if opener and opener.group(1)[0] == fence[0] and len(opener.group(1)) >= len(fence) and not opener.group(2):
                fence = None
            continue
        if opener:
            fence = opener.group(1)
            if current is not None:
                current.fences.append(opener.group(2).lower())
            continue
        line = Line(number, raw, _strip_code(raw))
        lines.append(line)
        heading = HEADING_RE.match(raw)
        if heading and len(heading.group(1)) == 1 and title_line is None:
            title_line = number
            continue
        if heading and len(heading.group(1)) == 2:
            current = Section(heading.group(2).strip(), number)
            sections.append(current)
            continue
        if current is None or re.match(r"^document\s+control\b", current.title, re.I):
            meta = META_RE.match(raw)
            if meta:
                metadata.setdefault(meta.group(1).strip().lower(), (meta.group(2).strip(), number))
            if current is None:
                continue
        current.lines.append(line)
    return Document(rel, path, title_line, metadata, sections, lines)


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


def check_common(doc: Document, report: Report) -> None:
    for line in doc.lines:
        for match in PLACEHOLDER_RE.finditer(line.plain):
            report.add("error", "placeholder", _loc(doc, line.number), f"template placeholder left in: {match.group(0)}")
        for match in MARKER_RE.finditer(line.plain):
            report.add("error", "placeholder", _loc(doc, line.number), f"unfinished marker left in: {match.group(0)}")
    if doc.title_line is None:
        report.add("error", "missing-title", doc.rel, "no '# ' title line")


def check_sections(doc: Document, required: list[tuple[str, str]], report: Report) -> None:
    positions: list[int] = []
    for name, pattern in required:
        index = next((i for i, s in enumerate(doc.sections) if re.search(pattern, s.title, re.I)), None)
        if index is None:
            report.add("error", "missing-section", doc.rel, f"missing '## {name}' section")
        else:
            positions.append(index)
    if positions != sorted(positions):
        report.add("warning", "section-order", doc.rel, "required sections are out of the template order")


def check_metadata(doc: Document, have_prd: bool, report: Report) -> dict[str, str | None]:
    values: dict[str, str | None] = {}

    def get(key: str, required: bool = True) -> tuple[str, int] | None:
        entry = doc.metadata.get(key.lower())
        if entry is None and required:
            report.add("error", "missing-metadata", doc.rel, f"missing '- {key}: ...' Document Control bullet")
        return entry

    status = get("Status")
    if status:
        values["status"] = status[0]
        if status[0] not in STATUSES:
            report.add("error", "bad-metadata", _loc(doc, status[1]),
                       f"Status must be one of {', '.join(STATUSES)} (found '{status[0]}')")
    baseline = get("Doc Baseline Commit")
    has_sha = False
    if baseline:
        values["baseline"] = baseline[0]
        has_sha = bool(SHA_RE.match(baseline[0]))
        if not has_sha and "unavailable" not in baseline[0].lower():
            report.add("error", "bad-metadata", _loc(doc, baseline[1]),
                       "Doc Baseline Commit must be a commit SHA from `git rev-parse HEAD` "
                       "or a note saying it is unavailable (found '" + baseline[0] + "')")
    reviewed = get("Last Reviewed On")
    if reviewed and not DATE_RE.match(reviewed[0]):
        report.add("error", "bad-metadata", _loc(doc, reviewed[1]),
                   f"Last Reviewed On must be a YYYY-MM-DD date (found '{reviewed[0]}')")
    variant = get("Variant", required=False)
    if variant:
        values["variant"] = variant[0]
        if variant[0] not in ("Lite", "Full"):
            report.add("error", "bad-metadata", _loc(doc, variant[1]), f"Variant must be Lite or Full (found '{variant[0]}')")
    derived = get("Derived From", required=have_prd)
    if derived and have_prd and "prd" not in derived[0].lower():
        report.add("warning", "derived-from-unclear", _loc(doc, derived[1]),
                   "Derived From should name the PRD path and its commit or date")
    if values.get("status") == "As-built" and baseline and not has_sha:
        report.add("warning", "as-built-without-baseline", _loc(doc, baseline[1]),
                   "Status is As-built but no baseline commit is recorded, so drift cannot be checked")
    return values


def check_citations(doc: Document, have_prd: bool, have_adrs: bool, report: Report) -> int:
    """Covers:/Decisions: lines directly under each design section. Returns the number of design sections."""
    count = 0
    for section in doc.sections:
        cites: dict[str, tuple[str, int, bool]] = {}  # key -> (value, line, after other content)
        seen_other = False
        for line in section.lines:
            if not line.text.strip():
                continue
            if HEADING_RE.match(line.text):
                break  # sub-sections may carry their own lines; only this section's own lines count
            match = CITE_RE.match(line.text)
            if match is None:
                seen_other = True
            elif match.group(1).lower() not in cites:
                cites[match.group(1).lower()] = (match.group(2), line.number, seen_other)
        if NON_DESIGN_RE.match(section.title):
            continue
        count += 1
        location = f"{doc.rel}:{section.line} ({section.title})"
        for key, pattern, needed in (("covers", COVERS_VALUE_RE, have_prd), ("decisions", DECISIONS_VALUE_RE, have_prd or have_adrs)):
            label = key.capitalize()
            if key not in cites:
                if needed:
                    example = "FR-001, NFR-002" if key == "covers" else "ADR-0001"
                    report.add("error", f"{key}-missing", location,
                               f"add a '{label}: {example}' (or '{label}: none') line directly under the heading")
                continue
            value, line_number, misplaced = cites[key]
            if not pattern.match(value.strip()):
                report.add("error", f"{key}-malformed", f"{doc.rel}:{line_number}",
                           f"'{label}:' must be 'none' or a comma-separated list of bare IDs, without backticks (found '{value}')")
            elif misplaced:
                report.add("warning", f"{key}-misplaced", f"{doc.rel}:{line_number}",
                           f"put the '{label}:' line directly under the section heading")
            if key == "covers" and not have_prd and REQ_ID_RE.search(value):
                report.add("warning", "covers-without-prd", f"{doc.rel}:{line_number}",
                           "cites requirement IDs but no PRD was found; use 'Covers: none' or point --product-dir at the PRD")
    return count


def check_diagram(doc: Document, section: Section | None, report: Report) -> None:
    if section is None:
        return
    has_fence = any(info in DIAGRAM_FENCES for info in section.fences)
    has_image = any(IMAGE_RE.search(line.text) for line in section.lines)
    if not (has_fence or has_image):
        report.add("error", "diagram-missing", f"{doc.rel}:{section.line} ({section.title})",
                   "add an architecture diagram (a ```mermaid block, or an image of one)")


def check_links(doc: Document, report: Report) -> list[str]:
    """Relative links must resolve. Returns resolved link targets (file names) for map checks."""
    targets: list[str] = []
    for line in doc.lines:
        for match in list(LINK_RE.finditer(line.plain)) + list(IMAGE_RE.finditer(line.plain)):
            target = match.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if not file_part:
                continue
            targets.append(Path(file_part).name)
            if not (doc.path.parent / file_part).exists():
                report.add("error", "broken-link", _loc(doc, line.number), f"link target not found: {target}")
    return targets


def check_coverage(doc: Document, section: Section | None, expected: dict[str, str] | None, report: Report) -> None:
    """With a PRD, Coverage must hold the table generated by check_doc_trace.py --coverage-table."""
    if section is None or expected is None:
        return
    rows = table_rows(section)
    header = next((cells for _, cells in rows if cells and cells[0].lower() == "requirement"), None)
    if header is None:
        report.add("error", "coverage-not-generated", f"{doc.rel}:{section.line} ({section.title})",
                   "paste the table printed by check_doc_trace.py --coverage-table; do not write it by hand")
        return
    found: dict[str, str] = {}
    for _, cells in rows:
        if len(cells) >= 4 and re.fullmatch(r"(?:FR|NFR)-\d{3,}", cells[0]):
            found[cells[0]] = f"{cells[-2]} | {cells[-1].lower()}"  # sections (with lines) and status
    if found != expected:
        stale = sorted(set(found) ^ set(expected) | {k for k in found if k in expected and found[k] != expected[k]})
        report.add("warning", "coverage-stale", f"{doc.rel}:{section.line} ({section.title})",
                   f"coverage table does not match the current Covers: lines ({', '.join(stale) or 'rows differ'}); "
                   "regenerate it with check_doc_trace.py --coverage-table")


def check_components(doc: Document, report: Report) -> None:
    components = [s for s in doc.sections if not NON_DESIGN_RE.match(s.title)]
    if not components:
        report.add("error", "components-missing", doc.rel, "describe each component in its own '## <Component>' section")
    for section in components:
        text = " ".join(line.plain for line in section.lines)
        missing = [name for name in COMPONENT_FIELDS if not re.search(rf"\b{name}\b", text, re.I)]
        if missing:
            report.add("warning", "component-fields", f"{doc.rel}:{section.line} ({section.title})",
                       f"missing component fields: {', '.join(missing)}")


def check_scenarios(doc: Document, report: Report) -> None:
    section = doc.find(r"^quality")
    if section is None:
        return
    text = " ".join(line.plain for line in section.lines)
    if re.search(r"\bnot\s+applicable\b|\bn/?a\b", text, re.I) and not re.search(r"\bstimulus\b", text, re.I):
        return
    missing = [name for name in SCENARIO_FIELDS if not re.search(rf"\b{name}", text, re.I)]
    if missing:
        report.add("warning", "scenario-fields", f"{doc.rel}:{section.line} ({section.title})",
                   f"quality scenarios should name {', '.join(SCENARIO_FIELDS)} (missing: {', '.join(missing)})")


def load_trace_module() -> Any | None:
    path = Path(__file__).with_name("check_doc_trace.py")
    if not path.is_file():
        return None
    name = "check_doc_trace_for_sdd_structure"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses need the module registered
    spec.loader.exec_module(module)
    return module


def expected_coverage(args: argparse.Namespace) -> dict[str, str] | None:
    trace = load_trace_module()
    if trace is None:
        return None
    trace_args = trace.parse_args(["--root", args.root, "--product-dir", args.product_dir,
                                   "--sdd-dir", args.sdd_dir, "--adr-dir", args.adr_dir])
    _, details = trace.run(trace_args)
    return {
        item: f"{'<br>'.join(info['sections']) or '-'} | {'covered' if info['sections'] else 'missing'}"
        for item, info in details["coverage"].items()
    }


def resolve_dir(root: Path, raw: str, label: str) -> Path:
    candidate = (root / raw).resolve()
    inside = candidate == root or root in candidate.parents
    if Path(raw).is_absolute() or ".." in Path(raw).parts or not inside:
        raise ValueError(f"{label} must be a relative path inside the project root: {raw}")
    return candidate


def run(args: argparse.Namespace) -> tuple[Report, dict[str, Any]]:
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError(f"project root not found: {args.root}")
    sdd_dir = resolve_dir(root, args.sdd_dir, "--sdd-dir")
    product_dir = resolve_dir(root, args.product_dir, "--product-dir")
    adr_dir = resolve_dir(root, args.adr_dir, "--adr-dir")
    index_path = sdd_dir / "index.md"
    if not index_path.is_file():
        raise ValueError(f"no SDD found: {index_path.relative_to(root)} does not exist")
    have_prd = (product_dir / "prd.md").is_file()
    adr_count = len([p for p in adr_dir.glob("*.md") if ADR_FILE_RE.match(p.name)]) if adr_dir.is_dir() else 0

    report = Report()
    rel = lambda p: str(p.relative_to(root))  # noqa: E731
    index = parse_document(index_path, rel(index_path))
    numbered = sorted(p.name for p in sdd_dir.glob("*.md") if NUMBERED_FILE_RE.match(p.name))
    meta_variant = index.metadata.get("variant", (None, 0))[0]
    if args.variant != "auto":
        variant = args.variant.capitalize()
    elif meta_variant in ("Lite", "Full"):
        variant = meta_variant
    else:
        variant = "Full" if numbered else "Lite"
    if meta_variant == "Lite" and numbered:
        report.add("warning", "variant-mismatch", index.rel,
                   f"Variant is Lite but numbered section files exist ({', '.join(numbered)})")

    values = check_metadata(index, have_prd, report)
    coverage = expected_coverage(args) if have_prd else None
    docs: list[Document] = [index]
    design_sections = 0
    if variant == "Lite":
        check_common(index, report)
        check_sections(index, LITE_SECTIONS, report)
        design_sections += check_citations(index, have_prd, adr_count > 0, report)
        check_diagram(index, index.find(r"^architecture\b"), report)
        check_coverage(index, index.find(r"^coverage\b"), coverage, report)
        check_links(index, report)
    else:
        for name, required in FULL_FILES:
            path = sdd_dir / name
            if name == "index.md":
                doc = index
            elif not path.is_file():
                report.add("error", "missing-file", rel(path), f"Full SDD file {name} is missing")
                continue
            else:
                doc = parse_document(path, rel(path))
                docs.append(doc)
            check_common(doc, report)
            check_sections(doc, required, report)
            design_sections += check_citations(doc, have_prd, adr_count > 0, report)
            if name == "02-architecture.md":
                check_diagram(doc, doc.find(r"^architecture\s+overview"), report)
            elif name == "03-components.md":
                check_components(doc, report)
            elif name == "07-quality-and-risks.md":
                check_scenarios(doc, report)
            elif name == "08-coverage.md":
                check_coverage(doc, doc.find(r"^coverage\b"), coverage, report)
            targets = check_links(doc, report)
            if name == "index.md":
                for other in numbered:
                    if other not in targets:
                        report.add("error", "map-missing-link", index.rel, f"Document Map does not link to {other}")
        known = {name for name, _ in FULL_FILES}
        for extra in numbered:
            if extra not in known:
                doc = parse_document(sdd_dir / extra, rel(sdd_dir / extra))
                docs.append(doc)
                check_common(doc, report)
                design_sections += check_citations(doc, have_prd, adr_count > 0, report)
                check_links(doc, report)

    details = {
        "root": str(root),
        "variant": variant,
        "status": values.get("status"),
        "baseline": values.get("baseline"),
        "files": [d.rel for d in docs],
        "design_sections": design_sections,
        "prd": have_prd,
        "adrs": adr_count,
    }
    return report, details


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check the structure of a Lite or Full SDD under docs/sdd/.")
    parser.add_argument("--root", default=".", help="Project root (default: current directory).")
    parser.add_argument("--sdd-dir", default="docs/sdd", help="SDD folder, relative to root.")
    parser.add_argument("--product-dir", default="docs/product",
                        help="Vision and PRD folder, relative to root. With a prd.md, design sections need Covers: lines.")
    parser.add_argument("--adr-dir", default="docs/adr", help="ADR folder, relative to root.")
    parser.add_argument("--variant", choices=("auto", "lite", "full"), default="auto",
                        help="Force a variant (default: 'Variant:' bullet, else Full when numbered files exist).")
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
        print(f"sdd: {errors} errors, {warnings} warnings "
              f"(variant={details['variant']}, status={details['status'] or '-'}, files={len(details['files'])}, "
              f"design sections={details['design_sections']}, prd={'yes' if details['prd'] else 'no'}, "
              f"adrs={details['adrs']})")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
