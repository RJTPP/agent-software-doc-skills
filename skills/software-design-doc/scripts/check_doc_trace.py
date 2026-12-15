#!/usr/bin/env python3
# Copy Reference: check_doc_trace.py
# Version: 1.0.0
# Synced-On: 2026-12-15
# NOTE: This file is intentionally duplicated in:
# - scripts/check_doc_trace.py
# - skills/product-doc/scripts/check_doc_trace.py
# - skills/software-design-doc/scripts/check_doc_trace.py
# - skills/architecture-decision-record/scripts/check_doc_trace.py
"""Check IDs and citations across the product, SDD, and ADR documents of a project.

Follows shared/doc-tree-conventions.md: IDs are defined once in their owner
document and cited downstream. Prints failures only, then one summary line.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

SCRIPT_VERSION = "1.0.0"

PRODUCT_PREFIXES = ("G", "US", "FR", "NFR", "SC", "Q")
OWNER_FILE = {"G": "vision", "US": "prd", "FR": "prd", "NFR": "prd", "SC": "prd", "Q": "prd"}
ID_PATTERN = r"(?:G|US|FR|NFR|SC|Q)-\d{3,}"
ID_RE = re.compile(rf"\b({ID_PATTERN})\b")
ADR_REF_RE = re.compile(r"\bADR-(\d{4,})\b")
DEF_RE = re.compile(rf"^\s*(?:#{{1,6}}\s+|[-*+]\s+|\|\s*)(?:\*\*|`)?({ID_PATTERN})\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
CITE_LINE_RE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?(Goal|Goals|Covers|Decisions|Drivers)(?:\*\*)?\s*:\s*(.*)$", re.I)
PRIORITY_RE = re.compile(r"\(\s*(P[123])\s*\)")
STATUS_RE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Status(?:\*\*)?\s*:\s*\**\s*([A-Za-z-]+)", re.I)
BASELINE_RE = re.compile(r"Doc Baseline Commit\s*\**\s*:\s*`?([0-9a-fA-F]{7,40})`?")
ADR_FILE_RE = re.compile(r"^(\d{4,})-.+\.md$")
RETIRED_HEADING_RE = re.compile(r"retired\s+ids?", re.I)
TEST_ID_RE = re.compile(r"(?<![A-Za-z])(fr|nfr)[-_ ]?(\d{3,})(?!\d)", re.I)


@dataclass
class Finding:
    level: str  # error | warning | info
    code: str
    location: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"level": self.level, "code": self.code, "location": self.location, "message": self.message}


@dataclass
class Definition:
    id: str
    file: str
    line: int
    retired: bool = False
    priority: str | None = None
    refs: list[str] = field(default_factory=list)  # IDs cited by this item (Goal:, [US-001], SC goal cell)


@dataclass
class Section:
    file: str
    line: int
    title: str
    covers: list[str] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    decisions_line: int = 0

    @property
    def location(self) -> str:
        return f"{self.file}:{self.line} ({self.title})"


@dataclass
class Adr:
    id: str
    file: str
    status: str | None
    drivers: list[str] = field(default_factory=list)


class Report:
    def __init__(self) -> None:
        self.findings: list[Finding] = []

    def add(self, level: str, code: str, location: str, message: str) -> None:
        self.findings.append(Finding(level, code, location, message))

    def count(self, level: str) -> int:
        return sum(1 for f in self.findings if f.level == level)


def _rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def _strip_code(line: str) -> str:
    """Drop inline code spans so example IDs in backticks are not treated as citations."""
    return re.sub(r"`[^`]*`", "", line)


def _ids_in(text: str) -> list[str]:
    return ID_RE.findall(text)


def _adr_ids_in(text: str) -> list[str]:
    return [f"ADR-{n}" for n in ADR_REF_RE.findall(text)]


def parse_product_doc(path: Path, kind: str, root: Path, report: Report) -> tuple[dict[str, Definition], list[tuple[str, int, str]]]:
    """Return definitions and citations (id, line, text) from the vision or PRD."""
    defs: dict[str, Definition] = {}
    cites: list[tuple[str, int, str]] = []
    rel = _rel(path, root)
    in_code = False
    retired_level: int | None = None
    current: Definition | None = None
    current_level = 7
    for number, raw in enumerate(_read_lines(path), start=1):
        if raw.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        heading = HEADING_RE.match(raw)
        if heading:
            level = len(heading.group(1))
            if retired_level is not None and level <= retired_level:
                retired_level = None
            if RETIRED_HEADING_RE.search(heading.group(2)):
                retired_level = level
            if current is not None and level <= current_level:
                current = None
        line = _strip_code(raw)
        match = DEF_RE.match(raw)
        if match:
            item_id = match.group(1)
            prefix = item_id.split("-")[0]
            if OWNER_FILE[prefix] != kind:
                report.add("error", "id-wrong-owner", f"{rel}:{number}",
                           f"{item_id} is defined here but {prefix}- IDs belong in the {OWNER_FILE[prefix]}")
                continue
            if item_id in defs:
                report.add("error", "id-duplicate", f"{rel}:{number}",
                           f"{item_id} is defined more than once (first at line {defs[item_id].line})")
                continue
            definition = Definition(item_id, rel, number, retired=retired_level is not None)
            priority = PRIORITY_RE.search(raw)
            if priority:
                definition.priority = priority.group(1).upper()
            rest = _strip_code(raw[match.end():])
            definition.refs.extend(i for i in _ids_in(rest) if i != item_id)
            defs[item_id] = definition
            if heading:
                current, current_level = definition, len(heading.group(1))
            else:
                current = None
            for cited in definition.refs:
                cites.append((cited, number, raw))
            continue
        cite_line = CITE_LINE_RE.match(line)
        ids = _ids_in(line)
        if cite_line and current is not None and cite_line.group(1).lower().startswith("goal"):
            current.refs.extend(ids)
        for cited in ids:
            cites.append((cited, number, raw))
    return defs, cites


def parse_sdd(sdd_dir: Path, root: Path) -> tuple[list[Section], list[tuple[str, str, int]], str | None]:
    """Return sections with Covers/Decisions, all ID citations (id, file, line), and the baseline commit."""
    sections: list[Section] = []
    cites: list[tuple[str, str, int]] = []
    baseline: str | None = None
    for path in sorted(sdd_dir.glob("**/*.md")):
        if not _inside(path, sdd_dir):
            continue
        rel = _rel(path, root)
        current: Section | None = None
        in_code = False
        for number, raw in enumerate(_read_lines(path), start=1):
            if raw.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            if baseline is None and path.name == "index.md":
                found = BASELINE_RE.search(raw)
                if found:
                    baseline = found.group(1)
            heading = HEADING_RE.match(raw)
            if heading:
                current = Section(rel, number, heading.group(2).strip())
                sections.append(current)
                continue
            line = _strip_code(raw)
            cite_line = CITE_LINE_RE.match(line)
            if cite_line and current is not None:
                key = cite_line.group(1).lower()
                if key == "covers":
                    current.covers.extend(_ids_in(cite_line.group(2)))
                elif key == "decisions":
                    current.decisions.extend(_adr_ids_in(cite_line.group(2)))
                    current.decisions_line = number
            for cited in _ids_in(line) + _adr_ids_in(line):
                cites.append((cited, rel, number))
    return sections, cites, baseline


def parse_adrs(adr_dir: Path, root: Path, report: Report) -> tuple[dict[str, Adr], list[tuple[str, str, int]]]:
    adrs: dict[str, Adr] = {}
    cites: list[tuple[str, str, int]] = []
    for path in sorted(adr_dir.glob("*.md")):
        file_match = ADR_FILE_RE.match(path.name)
        if not file_match:
            continue
        adr_id = f"ADR-{file_match.group(1)}"
        rel = _rel(path, root)
        if adr_id in adrs:
            report.add("error", "adr-duplicate", rel, f"{adr_id} is used by more than one file")
            continue
        adr = Adr(adr_id, rel, None)
        in_code = False
        for number, raw in enumerate(_read_lines(path), start=1):
            if raw.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            status = STATUS_RE.match(raw)
            if status and adr.status is None:
                adr.status = status.group(1).capitalize()
            line = _strip_code(raw)
            cite_line = CITE_LINE_RE.match(line)
            if cite_line and cite_line.group(1).lower() == "drivers":
                adr.drivers.extend(_ids_in(cite_line.group(2)))
            for cited in _ids_in(line) + [a for a in _adr_ids_in(line) if a != adr_id]:
                cites.append((cited, rel, number))
        adrs[adr_id] = adr
    return adrs, cites


def changed_ids_since(root: Path, rev: str, paths: list[Path], report: Report) -> set[str] | None:
    """IDs whose definition lines changed in the given paths since rev, or None when git fails."""
    rel_paths = [_rel(p, root) for p in paths if p.exists()]
    if not rel_paths:
        return set()
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "diff", "--unified=0", f"{rev}", "--", *rel_paths],
            capture_output=True, text=True, check=False,
        )
    except OSError as exc:
        report.add("error", "baseline-unavailable", rev, f"git is not available: {exc}")
        return None
    if result.returncode != 0:
        report.add("error", "baseline-unavailable", rev, f"cannot diff against {rev}: {result.stderr.strip()}")
        return None
    changed: set[str] = set()
    for line in result.stdout.splitlines():
        if line.startswith(("+++", "---")) or not line.startswith(("+", "-")):
            continue
        match = DEF_RE.match(line[1:])
        if match:
            changed.add(match.group(1))
    return changed


def scan_tests(root: Path, patterns: list[str]) -> set[str]:
    found: set[str] = set()
    for pattern in patterns:
        for path in root.glob(pattern):
            if not path.is_file() or not _inside(path, root):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for prefix, digits in TEST_ID_RE.findall(text):
                found.add(f"{prefix.upper()}-{int(digits):03d}")
    return found


def resolve_dir(root: Path, raw: str, label: str) -> Path:
    candidate = (root / raw).resolve()
    if Path(raw).is_absolute() or ".." in Path(raw).parts or not _inside(candidate, root):
        raise ValueError(f"{label} must be a relative path inside the project root: {raw}")
    return candidate


def run(args: argparse.Namespace) -> tuple[Report, dict[str, Any]]:
    report = Report()
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError(f"project root not found: {args.root}")
    product_dir = resolve_dir(root, args.product_dir, "--product-dir")
    sdd_dir = resolve_dir(root, args.sdd_dir, "--sdd-dir")
    adr_dir = resolve_dir(root, args.adr_dir, "--adr-dir")
    vision_path, prd_path = product_dir / "vision.md", product_dir / "prd.md"

    defs: dict[str, Definition] = {}
    citations: list[tuple[str, str, int]] = []  # (id, file, line)
    for path, kind in ((vision_path, "vision"), (prd_path, "prd")):
        if path.is_file():
            file_defs, file_cites = parse_product_doc(path, kind, root, report)
            for item_id, definition in file_defs.items():
                if item_id in defs:
                    report.add("error", "id-duplicate", f"{definition.file}:{definition.line}",
                               f"{item_id} is also defined in {defs[item_id].file}")
                else:
                    defs[item_id] = definition
            citations.extend((cid, _rel(path, root), line) for cid, line, _ in file_cites)

    sections: list[Section] = []
    baseline = None
    if sdd_dir.is_dir():
        sections, sdd_cites, baseline = parse_sdd(sdd_dir, root)
        citations.extend(sdd_cites)
    adrs: dict[str, Adr] = {}
    if adr_dir.is_dir():
        adrs, adr_cites = parse_adrs(adr_dir, root, report)
        citations.extend(adr_cites)

    have_vision, have_prd = vision_path.is_file(), prd_path.is_file()
    have_sdd = any(s.covers or s.decisions for s in sections)

    # Dangling and retired citations.
    for cited, file, line in citations:
        prefix = cited.split("-")[0]
        if prefix == "ADR":
            if adr_dir.is_dir() and cited not in adrs:
                report.add("error", "dangling-adr", f"{file}:{line}", f"{cited} is cited but no ADR file defines it")
            continue
        owner_present = have_vision if OWNER_FILE[prefix] == "vision" else have_prd
        if cited not in defs:
            if owner_present:
                report.add("error", "dangling-id", f"{file}:{line}", f"{cited} is cited but never defined")
            continue
        definition = defs[cited]
        if definition.retired and not (file == definition.file):
            level = "info" if file.startswith(_rel(adr_dir, root)) else "warning"
            report.add(level, "retired-id-cited", f"{file}:{line}", f"{cited} is retired; cite its successor")

    # Story and requirement links.
    for item in defs.values():
        if item.retired:
            continue
        prefix = item.id.split("-")[0]
        if prefix == "US" and not any(r.startswith("G-") for r in item.refs):
            report.add("error" if have_vision else "warning", "story-without-goal", f"{item.file}:{item.line}",
                       f"{item.id} has no 'Goal:' line citing a vision goal")
        if prefix in ("FR", "NFR") and not item.refs:
            report.add("warning", "requirement-unlinked", f"{item.file}:{item.line}",
                       f"{item.id} cites no story or goal (add [US-###] or [G-###])")
        if prefix == "SC" and not any(r.startswith("G-") for r in item.refs):
            report.add("warning", "criterion-without-goal", f"{item.file}:{item.line}",
                       f"{item.id} cites no vision goal")

    # Priorities: a requirement inherits the highest priority of the stories it cites.
    def priority_of(item: Definition) -> str | None:
        if item.priority:
            return item.priority
        story_priorities = [defs[r].priority for r in item.refs if r in defs and defs[r].priority]
        return min(story_priorities) if story_priorities else None

    coverage: dict[str, list[str]] = {}
    for section in sections:
        for cid in section.covers:
            coverage.setdefault(cid, []).append(section.location)
        for adr_id in section.decisions:
            adr = adrs.get(adr_id)
            if adr and adr.status == "Superseded":
                report.add("warning", "superseded-adr-cited",
                           f"{section.file}:{section.decisions_line} ({section.title})",
                           f"{adr_id} is superseded; cite its replacement")

    requirements = [d for d in defs.values() if d.id.split("-")[0] in ("FR", "NFR") and not d.retired]
    if have_sdd:
        for item in requirements:
            if priority_of(item) == "P1" and item.id not in coverage:
                report.add("warning", "p1-uncovered", f"{item.file}:{item.line}",
                           f"{item.id} (P1) is not covered by any SDD section 'Covers:' line")

    for adr in adrs.values():
        if adr.status is None:
            report.add("warning", "adr-no-status", adr.file, f"{adr.id} has no 'Status:' line")
        elif adr.status not in ("Proposed", "Accepted", "Rejected", "Superseded"):
            report.add("warning", "adr-bad-status", adr.file, f"{adr.id} has unknown status '{adr.status}'")

    # Suspect sections since a baseline.
    suspect: list[dict[str, Any]] = []
    rev = args.since
    if args.since_baseline:
        if baseline:
            rev = baseline
        else:
            report.add("warning", "baseline-missing", _rel(sdd_dir, root),
                       "no 'Doc Baseline Commit' found in the SDD index; skipped the suspect check")
    if rev:
        changed = changed_ids_since(root, rev, [vision_path, prd_path], report)
        if changed:
            for section in sections:
                hits = sorted(set(section.covers) & changed)
                if hits:
                    suspect.append({"section": section.location, "changed": hits})
                    report.add("warning", "suspect-section", section.location,
                               f"cites {', '.join(hits)}, changed since {rev[:12]}; review this section")
            for item in defs.values():
                hits = sorted(set(item.refs) & changed - {item.id})
                if hits and item.id.split("-")[0] in ("US", "SC", "FR", "NFR"):
                    report.add("info", "suspect-item", f"{item.file}:{item.line}",
                               f"{item.id} cites {', '.join(hits)}, changed since {rev[:12]}")

    # Requirement IDs named in tests.
    tested: set[str] = set()
    if args.tests:
        tested = scan_tests(root, args.tests)
        for item in requirements:
            if priority_of(item) == "P1" and item.id not in tested:
                report.add("warning", "p1-untested", f"{item.file}:{item.line}",
                           f"no test names {item.id} (P1)")

    details = {
        "root": str(root),
        "documents": {
            "vision": have_vision, "prd": have_prd,
            "sdd_sections_with_citations": sum(1 for s in sections if s.covers or s.decisions),
            "adrs": len(adrs),
        },
        "ids_defined": len([d for d in defs.values() if not d.retired]),
        "ids_retired": len([d for d in defs.values() if d.retired]),
        "baseline": rev,
        "coverage": {
            item.id: {"priority": priority_of(item), "sections": coverage.get(item.id, []),
                      "tested": (item.id in tested) if args.tests else None}
            for item in sorted(requirements, key=lambda d: (d.id.split("-")[0], int(d.id.split("-")[1])))
        },
        "suspect": suspect,
    }
    return report, details


def coverage_table(details: dict[str, Any]) -> str:
    rows = ["| Requirement | Priority | Covered by | Status |", "| --- | --- | --- | --- |"]
    for item_id, info in details["coverage"].items():
        sections = "<br>".join(info["sections"]) if info["sections"] else "-"
        status = "covered" if info["sections"] else "missing"
        rows.append(f"| {item_id} | {info['priority'] or '-'} | {sections} | {status} |")
    return "\n".join(rows)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check IDs and citations across vision, PRD, SDD, and ADRs.")
    parser.add_argument("--root", default=".", help="Project root (default: current directory).")
    parser.add_argument("--product-dir", default="docs/product", help="Vision and PRD folder, relative to root.")
    parser.add_argument("--sdd-dir", default="docs/sdd", help="SDD folder, relative to root.")
    parser.add_argument("--adr-dir", default="docs/adr", help="ADR folder, relative to root.")
    parser.add_argument("--since", default=None, help="Git revision: mark SDD sections citing product IDs changed since it.")
    parser.add_argument("--since-baseline", action="store_true",
                        help="Use the SDD index 'Doc Baseline Commit' as --since.")
    parser.add_argument("--tests", action="append", default=[],
                        help="Glob (relative to root) of test files to scan for requirement IDs. Repeatable.")
    parser.add_argument("--coverage-table", action="store_true",
                        help="Print a Markdown coverage table (requirement -> SDD sections) after the findings.")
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
    errors, warnings, infos = report.count("error"), report.count("warning"), report.count("info")
    if args.format == "json":
        payload = {"version": SCRIPT_VERSION, "errors": errors, "warnings": warnings, "info": infos,
                   "findings": [f.as_dict() for f in report.findings], **details}
        print(json.dumps(payload, indent=2))
    else:
        for finding in report.findings:
            print(f"{finding.level.upper():7} {finding.code:22} {finding.location}: {finding.message}")
        docs = details["documents"]
        print(f"trace: {errors} errors, {warnings} warnings, {infos} info "
              f"(vision={'yes' if docs['vision'] else 'no'}, prd={'yes' if docs['prd'] else 'no'}, "
              f"sdd sections={docs['sdd_sections_with_citations']}, adrs={docs['adrs']}, "
              f"ids={details['ids_defined']})")
        if args.coverage_table:
            print()
            print(coverage_table(details))
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
