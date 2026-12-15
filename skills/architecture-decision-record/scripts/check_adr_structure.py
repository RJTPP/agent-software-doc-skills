#!/usr/bin/env python3
# Script: check_adr_structure.py (architecture-decision-record skill only; not duplicated)
# Version: 1.0.0
# Updated-On: 2026-12-15
"""Check the structure of a project's Architecture Decision Records under docs/adr/.

Deterministic checks only: NNNN-kebab-title.md filenames, the '# ADR NNNN: Title'
heading, metadata bullets (ID, Date, Status, Supersedes, Superseded By), required
sections in order, the Drivers: line in Related Links, supersession consistency,
the index table, duplicate IDs, links, and leftover template placeholders.
Cross-document IDs (dangling or retired Drivers, superseded ADRs still cited by
the SDD) are checked by check_doc_trace.py. Prints failures only, then one
summary line.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import datetime as dt
import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPT_VERSION = "1.0.0"

STATUSES = ("Proposed", "Accepted", "Rejected", "Superseded")
# (name, heading pattern) in template order. Confirmation is optional and sits before Related Links.
REQUIRED_SECTIONS: list[tuple[str, str]] = [
    ("Context", r"^context$"),
    ("Decision", r"^decision$"),
    ("Alternatives Considered", r"^alternatives(\s+considered)?$"),
    ("Consequences", r"^consequences$"),
    ("Related Links", r"^related\s+links?$"),
]
CONFIRMATION_RE = re.compile(r"^confirmation$", re.I)
METADATA_SECTION_RE = re.compile(r"^metadata$", re.I)
IGNORED_FILES = {"index.md", "readme.md"}

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TITLE_RE = re.compile(r"^ADR[\s-]?(\d{4,})\s*:\s*(.+?)\s*$", re.I)
META_RE = re.compile(r"^\s*[-*+]\s+(?:\*\*)?([A-Za-z][A-Za-z ]*?)(?:\*\*)?\s*:\s*(.*?)\s*$")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)\s*([\w+-]*)")
DRIVERS_RE = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Drivers(?:\*\*)?\s*:\s*(.*?)\s*$", re.I)
DRIVER_IDS_RE = re.compile(r"^(?:FR|NFR)-\d{3,}(?:\s*,\s*(?:FR|NFR)-\d{3,})*\.?$")
REQ_ID_RE = re.compile(r"\b(?:US|FR|NFR|SC|G|Q)-\d{3,}\b")
ID_VALUE_RE = re.compile(r"^`?(?:ADR-)?(\d{4,})`?$", re.I)
ADR_TEXT_RE = re.compile(r"\bADR[\s-]?(\d{4,})\b", re.I)
ADR_LINK_RE = re.compile(r"\]\((?:\./)?(\d{4,})-[^)\s]*\.md(?:#[^)\s]*)?\)")
FILENAME_RE = re.compile(r"^(\d{4,})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
NUMBERED_RE = re.compile(r"^(\d+)[-_ ]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
TABLE_ROW_RE = re.compile(r"^\|(.*)\|\s*$")
HTML_TAGS = "br|details|summary|kbd|sub|sup|b|i|em|strong|code|a|img|p|div|span|ul|ol|li|table|tr|td|th"
PLACEHOLDER_RE = re.compile(rf"<(?!/?(?:{HTML_TAGS})\b)(?!https?:|mailto:)[A-Za-z][^<>\n]*>")
MARKER_RE = re.compile(r"\b(TODO|TBD|FIXME|YYYY-MM-DD|NNNN)\b|\b(?:ADR-NNNN|(?:US|FR|NFR|G)-NNN)\b")


@dataclass
class Finding:
    level: str  # error | warning | info
    code: str
    location: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {"level": self.level, "code": self.code, "location": self.location, "message": self.message}


class Report:
    def __init__(self) -> None:
        self.findings: list[Finding] = []

    def add(self, level: str, code: str, location: str, message: str) -> None:
        self.findings.append(Finding(level, code, location, message))

    def count(self, level: str) -> int:
        return sum(1 for f in self.findings if f.level == level)


@dataclass
class Line:
    number: int
    text: str  # HTML comments removed
    plain: str  # HTML comments and inline code removed


@dataclass
class Section:
    title: str
    line: int
    lines: list[Line] = field(default_factory=list)


@dataclass
class Record:
    number: int
    digits: str
    rel: str
    path: Path
    title: str | None = None
    title_line: int | None = None
    metadata: dict[str, tuple[str, int]] = field(default_factory=dict)
    sections: list[Section] = field(default_factory=list)
    lines: list[Line] = field(default_factory=list)
    status: str | None = None
    date: str | None = None
    drivers: list[str] = field(default_factory=list)
    supersedes: list[int] = field(default_factory=list)
    superseded_by: list[int] = field(default_factory=list)

    @property
    def adr_id(self) -> str:
        return f"ADR-{self.number:04d}"

    def loc(self, line: int | None = None) -> str:
        return f"{self.rel}:{line}" if line else self.rel

    def find(self, pattern: str) -> Section | None:
        return next((s for s in self.sections if re.search(pattern, s.title, re.I)), None)


def _strip_comments(text: str) -> str:
    """Remove HTML comments, keeping line numbers stable."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def _strip_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def read_lines(path: Path) -> list[Line]:
    """Lines outside fenced blocks, with comments removed."""
    lines: list[Line] = []
    fence: str | None = None
    for number, raw in enumerate(_strip_comments(path.read_text(encoding="utf-8", errors="replace")).splitlines(), 1):
        opener = FENCE_RE.match(raw)
        if fence is not None:
            if opener and opener.group(1)[0] == fence[0] and len(opener.group(1)) >= len(fence) and not opener.group(2):
                fence = None
            continue
        if opener:
            fence = opener.group(1)
            continue
        lines.append(Line(number, raw, _strip_code(raw)))
    return lines


def adr_numbers(text: str) -> list[int]:
    """ADR numbers named in a metadata value: link targets first, else 'ADR 0007' / 'ADR-0007' / bare digits."""
    found = [int(n) for n in ADR_LINK_RE.findall(text)]
    if not found:
        found = [int(n) for n in ADR_TEXT_RE.findall(text)]
    if not found:
        found = [int(n) for n in re.findall(r"\b(\d{4,})\b", text)]
    return list(dict.fromkeys(found))


def parse_record(path: Path, rel: str, number: int, digits: str) -> Record:
    record = Record(number, digits, rel, path)
    record.lines = read_lines(path)
    current: Section | None = None
    for line in record.lines:
        heading = HEADING_RE.match(line.text)
        if heading and len(heading.group(1)) == 1 and record.title_line is None:
            record.title_line = line.number
            record.title = heading.group(2).strip()
            continue
        if heading and len(heading.group(1)) == 2:
            current = Section(heading.group(2).strip(), line.number)
            record.sections.append(current)
            continue
        if current is None or METADATA_SECTION_RE.match(current.title):
            meta = META_RE.match(line.text)
            if meta:
                record.metadata.setdefault(meta.group(1).strip().lower(), (meta.group(2).strip(), line.number))
        if current is not None:
            current.lines.append(line)
    status = record.metadata.get("status")
    if status:
        first = re.match(r"^\**\s*([A-Za-z-]+)", status[0])
        record.status = first.group(1) if first else status[0]
    if "date" in record.metadata:
        record.date = record.metadata["date"][0].strip("`")
    if "supersedes" in record.metadata:
        record.supersedes = adr_numbers(record.metadata["supersedes"][0])
    if "superseded by" in record.metadata:
        record.superseded_by = adr_numbers(record.metadata["superseded by"][0])
    return record


def check_common(record: Record, report: Report) -> None:
    for line in record.lines:
        for match in PLACEHOLDER_RE.finditer(line.plain):
            report.add("error", "placeholder", record.loc(line.number), f"template placeholder left in: {match.group(0)}")
        for match in MARKER_RE.finditer(line.plain):
            report.add("error", "placeholder", record.loc(line.number), f"unfinished marker left in: {match.group(0)}")


def check_title(record: Record, report: Report) -> None:
    if record.title_line is None:
        report.add("error", "missing-title", record.rel, f"no '# ADR {record.digits}: Title' heading")
        return
    match = TITLE_RE.match(record.title or "")
    if match is None:
        report.add("error", "bad-title", record.loc(record.title_line),
                   f"heading must be '# ADR {record.digits}: Title' (found '# {record.title}')")
        return
    if int(match.group(1)) != record.number:
        report.add("error", "title-number-mismatch", record.loc(record.title_line),
                   f"heading number {match.group(1)} does not match the filename number {record.digits}")
    record.title = match.group(2)


def check_metadata(record: Record, report: Report) -> None:
    def get(key: str) -> tuple[str, int] | None:
        entry = record.metadata.get(key.lower())
        if entry is None:
            report.add("error", "missing-metadata", record.rel, f"missing '- {key}: ...' metadata bullet")
        return entry

    adr_id = get("ID")
    if adr_id:
        match = ID_VALUE_RE.match(adr_id[0])
        if match is None or int(match.group(1)) != record.number:
            report.add("error", "id-mismatch", record.loc(adr_id[1]),
                       f"ID must be {record.adr_id} to match the filename (found '{adr_id[0]}')")
    date = get("Date")
    if date:
        valid = bool(DATE_RE.match(record.date or ""))
        if valid:
            try:
                dt.date.fromisoformat(record.date or "")
            except ValueError:
                valid = False
        if not valid:
            report.add("error", "bad-date", record.loc(date[1]), f"Date must be a real YYYY-MM-DD date (found '{date[0]}')")
    status = get("Status")
    if status and record.status not in STATUSES:
        report.add("error", "bad-status", record.loc(status[1]),
                   f"Status must be one of {', '.join(STATUSES)} (found '{status[0]}')")


def check_sections(record: Record, report: Report) -> None:
    positions: list[int] = []
    for name, pattern in REQUIRED_SECTIONS:
        index = next((i for i, s in enumerate(record.sections) if re.search(pattern, s.title, re.I)), None)
        if index is None:
            report.add("error", "missing-section", record.rel, f"missing '## {name}' section")
            continue
        positions.append(index)
        section = record.sections[index]
        if not any(line.text.strip() for line in section.lines):
            report.add("warning", "empty-section", record.loc(section.line), f"'## {section.title}' is empty")
    if positions != sorted(positions):
        report.add("error", "section-order", record.rel,
                   "sections must run Context, Decision, Alternatives Considered, Consequences, Related Links")
    confirmation = next((i for i, s in enumerate(record.sections) if CONFIRMATION_RE.match(s.title)), None)
    if confirmation is not None:
        consequences = next((i for i, s in enumerate(record.sections) if re.match(r"^consequences$", s.title, re.I)), None)
        related = next((i for i, s in enumerate(record.sections) if re.match(r"^related\s+links?$", s.title, re.I)), None)
        if (consequences is not None and confirmation < consequences) or (related is not None and confirmation > related):
            report.add("error", "section-order", record.loc(record.sections[confirmation].line),
                       "the optional '## Confirmation' section goes after Consequences and before Related Links")
    metadata = next((i for i, s in enumerate(record.sections) if METADATA_SECTION_RE.match(s.title)), None)
    if metadata not in (None, 0):
        report.add("warning", "section-order", record.loc(record.sections[metadata].line),
                   "metadata bullets belong directly under the title (or in a first '## Metadata' section)")


def check_drivers(record: Record, have_prd: bool, report: Report) -> None:
    related = record.find(r"^related\s+links?$")
    found: list[tuple[str, int]] = []
    for line in record.lines:
        match = DRIVERS_RE.match(line.text)
        if match is None:
            continue
        inside = related is not None and line in related.lines
        if not inside:
            report.add("warning", "drivers-misplaced", record.loc(line.number), "put the 'Drivers:' line in Related Links")
        found.append((match.group(1), line.number))
    if not found:
        if have_prd:
            report.add("warning", "drivers-missing", record.loc(related.line if related else None),
                       "add 'Drivers: FR-001, NFR-002' (the PRD IDs that drove the decision) or 'Drivers: none - <reason>'"
                       " to Related Links" + (" (body is frozen: report it instead)" if record.status != "Proposed" else ""))
        else:
            report.add("info", "drivers-missing", record.loc(related.line if related else None),
                       "no 'Drivers:' line; without a PRD write 'Drivers: none - <reason>'")
        return
    if len(found) > 1:
        report.add("warning", "drivers-duplicate", record.loc(found[1][1]), "use one 'Drivers:' line per record")
    value, number = found[0]
    if "`" in value:
        report.add("error", "drivers-malformed", record.loc(number),
                   f"Drivers must be bare IDs without backticks, which hide them from the trace check (found '{value}')")
        return
    if re.match(r"^none\b", value, re.I):
        reason = re.sub(r"^none\b[\s.,;:()–—-]*", "", value, flags=re.I)
        if not reason:
            report.add("warning", "drivers-none-without-reason", record.loc(number),
                       "say why there are no drivers, for example 'Drivers: none - no PRD exists yet'")
        return
    if not DRIVER_IDS_RE.match(value):
        report.add("error", "drivers-malformed", record.loc(number),
                   f"Drivers must be 'none - <reason>' or comma-separated FR-/NFR- IDs (found '{value}')")
        return
    record.drivers = REQ_ID_RE.findall(value)
    if not have_prd:
        report.add("warning", "drivers-without-prd", record.loc(number),
                   "cites requirement IDs but no PRD was found; point --product-dir at the PRD or use 'Drivers: none - <reason>'")


def check_links(record: Record, adr_dir: Path, known: set[int], report: Report) -> None:
    """Links to other ADRs must resolve; other links are point-in-time references, so their rot is only info."""
    supersession_lines = {record.metadata[key][1] for key in ("supersedes", "superseded by") if key in record.metadata}
    for line in record.lines:
        for match in LINK_RE.finditer(line.plain):
            target = match.group(2)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if not file_part or (record.path.parent / file_part).exists():
                continue
            if (record.path.parent / file_part).resolve().parent == adr_dir:
                numbered = NUMBERED_RE.match(Path(file_part).name)
                if line.number in supersession_lines and numbered and int(numbered.group(1)) not in known:
                    continue  # no such record: check_supersession reports it
                report.add("error", "broken-link", record.loc(line.number), f"ADR link target not found: {target}")
            else:
                report.add("info", "stale-link", record.loc(line.number),
                           f"link target not found: {target} (a point-in-time reference; repairing the link is allowed)")


def check_supersession(records: dict[int, Record], report: Report) -> None:
    for record in records.values():
        sup = record.metadata.get("supersedes")
        by = record.metadata.get("superseded by")
        if record.status == "Superseded" and not record.superseded_by:
            report.add("error", "superseded-without-link", record.loc(record.metadata["status"][1]),
                       "Status is Superseded but there is no 'Superseded By' link to the replacement")
        if by and record.status in STATUSES and record.status != "Superseded":
            report.add("error", "supersession-status", record.loc(by[1]),
                       f"has 'Superseded By' but Status is {record.status}; it should be Superseded")
        if sup and record.status in ("Proposed", "Rejected"):
            report.add("error", "supersession-status", record.loc(sup[1]),
                       f"a {record.status} record must not carry 'Supersedes'; name the intended predecessor in "
                       "Related Links until the replacement is accepted")
        if sup and not record.supersedes:
            report.add("error", "supersession-unparsed", record.loc(sup[1]), f"cannot read an ADR number from '{sup[0]}'")
        if by and not record.superseded_by:
            report.add("error", "supersession-unparsed", record.loc(by[1]), f"cannot read an ADR number from '{by[0]}'")
        for target in record.supersedes:
            location = record.loc(sup[1] if sup else None)
            other = records.get(target)
            if target == record.number:
                report.add("error", "supersession-self", location, "a record cannot supersede itself")
            elif other is None:
                report.add("error", "supersession-dangling", location, f"Supersedes ADR-{target:04d}, which has no file")
            else:
                if record.number not in other.superseded_by:
                    report.add("error", "supersession-mismatch", location,
                               f"{other.adr_id} does not link back with 'Superseded By: {record.adr_id}'")
                if other.status != "Superseded":
                    report.add("error", "supersession-status", location,
                               f"{other.adr_id} is superseded by this record but its Status is {other.status}")
        for target in record.superseded_by:
            location = record.loc(by[1] if by else None)
            other = records.get(target)
            if target == record.number:
                report.add("error", "supersession-self", location, "a record cannot supersede itself")
            elif other is None:
                report.add("error", "supersession-dangling", location, f"Superseded By ADR-{target:04d}, which has no file")
            else:
                if record.number not in other.supersedes:
                    report.add("error", "supersession-mismatch", location,
                               f"{other.adr_id} does not link back with 'Supersedes: {record.adr_id}'")
                if other.status not in ("Accepted", "Superseded"):
                    report.add("error", "supersession-status", location,
                               f"replacement {other.adr_id} is {other.status}; only an Accepted record supersedes another")
    # Cycles along Superseded By chains.
    reported: set[int] = set()
    for start in records:
        seen: list[int] = []
        current: int | None = start
        while current is not None and current in records and current not in seen:
            seen.append(current)
            nxt = records[current].superseded_by
            current = nxt[0] if nxt else None
        if current is not None and current in seen and current not in reported:
            cycle = seen[seen.index(current):]
            reported.update(cycle)
            report.add("error", "supersession-cycle", records[current].rel,
                       "supersession cycle: " + " -> ".join(f"ADR-{n:04d}" for n in cycle + [current]))


def table_rows(lines: list[Line]) -> list[tuple[Line, list[str]]]:
    rows: list[tuple[Line, list[str]]] = []
    for line in lines:
        match = TABLE_ROW_RE.match(line.text.strip())
        if not match:
            continue
        cells = [cell.strip() for cell in match.group(1).split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
            continue
        rows.append((line, cells))
    return rows


def check_index(index_path: Path, rel: str, records: dict[int, Record], adr_dir: Path, report: Report) -> None:
    lines = read_lines(index_path)
    rows = table_rows(lines)
    header_at = next((i for i, (_, cells) in enumerate(rows) if cells and cells[0].strip("* ").lower() == "id"), None)
    if header_at is None:
        report.add("error", "index-table-missing", rel, "no table with an 'ID | Title | Status | Date | Links' header")
        return
    header = [cell.strip("* ").lower() for cell in rows[header_at][1]]
    columns = {name: header.index(name) for name in ("id", "title", "status", "date", "links") if name in header}
    missing = [name.capitalize() for name in ("id", "title", "status", "date", "links") if name not in columns]
    if missing:
        report.add("error", "index-columns", f"{rel}:{rows[header_at][0].number}",
                   f"index table is missing columns: {', '.join(missing)}")
    seen: dict[int, int] = {}
    order: list[int] = []
    for line, cells in rows[header_at + 1:]:
        location = f"{rel}:{line.number}"

        def cell(name: str) -> str:
            index = columns.get(name)
            return cells[index] if index is not None and index < len(cells) else ""

        id_match = re.search(r"(\d{4,})", cell("id"))
        if id_match is None:
            report.add("error", "index-bad-row", location, f"cannot read an ADR number from '{cell('id')}'")
            continue
        number = int(id_match.group(1))
        order.append(number)
        if number in seen:
            report.add("error", "index-duplicate", location, f"ADR-{number:04d} is listed more than once")
            continue
        seen[number] = line.number
        record = records.get(number)
        if record is None:
            report.add("error", "index-unknown", location, f"ADR-{number:04d} is listed but has no record file")
            continue
        if "title" in columns:
            link = LINK_RE.search(cell("title"))
            if link is None:
                report.add("error", "index-title-link", location, f"link the title to {record.path.name}")
            else:
                if Path(link.group(2).split("#", 1)[0]).name != record.path.name:
                    report.add("error", "index-title-link", location,
                               f"title links to '{link.group(2)}' instead of {record.path.name}")
                if record.title and link.group(1).strip() != record.title:
                    report.add("warning", "index-title-mismatch", location,
                               f"title '{link.group(1).strip()}' differs from the record heading '{record.title}'")
        if "status" in columns:
            status = re.match(r"^\**\s*([A-Za-z-]+)", cell("status"))
            if (status.group(1) if status else cell("status")) != record.status:
                report.add("error", "index-status", location,
                           f"status '{cell('status')}' differs from the record's Status '{record.status}'")
        if "date" in columns and record.date and cell("date").strip("` ") != record.date:
            report.add("error", "index-date", location,
                       f"date '{cell('date')}' differs from the record's Date '{record.date}'")
        if "links" in columns:
            named = set(adr_numbers(cell("links"))) if re.search(r"\d{4,}", cell("links")) else set()
            for target in record.supersedes + record.superseded_by:
                if target not in named:
                    report.add("warning", "index-supersession-links", location,
                               f"Links should include the supersession link to ADR-{target:04d}")
    for line in lines:
        for match in LINK_RE.finditer(line.plain):
            target = match.group(2)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (index_path.parent / file_part).exists():
                inside = (index_path.parent / file_part).resolve().parent == adr_dir
                report.add("error" if inside else "warning", "broken-link" if inside else "stale-link",
                           f"{rel}:{line.number}", f"link target not found: {target}")
    for number, record in sorted(records.items()):
        if number not in seen:
            report.add("error", "index-missing-row", rel, f"{record.adr_id} ({record.path.name}) is not in the index table")
    if order != sorted(order):
        report.add("warning", "index-order", rel, "list records in numeric order")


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
    adr_dir = resolve_dir(root, args.adr_dir, "--adr-dir")
    product_dir = resolve_dir(root, args.product_dir, "--product-dir")
    if not adr_dir.is_dir():
        raise ValueError(f"no ADR folder found: {args.adr_dir} does not exist")
    have_prd = (product_dir / "prd.md").is_file()
    rel = lambda p: str(p.relative_to(root))  # noqa: E731

    report = Report()
    records: dict[int, Record] = {}
    for path in sorted(adr_dir.glob("*.md")):
        if path.name.lower() in IGNORED_FILES:
            continue
        good = FILENAME_RE.match(path.name)
        numbered = good or NUMBERED_RE.match(path.name)
        if numbered is None:
            continue  # not a record (for example a template or notes file)
        if good is None:
            report.add("error", "bad-filename", rel(path),
                       "name records NNNN-kebab-title.md: at least four digits, lowercase words joined by hyphens")
        digits = numbered.group(1)
        number = int(digits)
        if number in records:
            report.add("error", "adr-duplicate", rel(path),
                       f"ADR-{number:04d} is also used by {records[number].rel}; never reuse a number")
            continue
        records[number] = parse_record(path, rel(path), number, digits)

    for record in records.values():
        check_common(record, report)
        check_title(record, report)
        check_metadata(record, report)
        check_sections(record, report)
        check_drivers(record, have_prd, report)
        check_links(record, adr_dir, set(records), report)
    check_supersession(records, report)

    index_path = adr_dir / "index.md"
    have_index = index_path.is_file()
    if have_index:
        check_index(index_path, rel(index_path), records, adr_dir, report)
    elif records:
        report.add("error", "index-missing", rel(adr_dir), "no index.md; add an 'ID | Title | Status | Date | Links' table")

    details = {
        "root": str(root),
        "adr_dir": rel(adr_dir) if adr_dir != root else ".",
        "index": have_index,
        "prd": have_prd,
        "records": [
            {"id": r.adr_id, "file": r.rel, "title": r.title, "status": r.status, "date": r.date,
             "drivers": r.drivers, "supersedes": [f"ADR-{n:04d}" for n in r.supersedes],
             "superseded_by": [f"ADR-{n:04d}" for n in r.superseded_by]}
            for _, r in sorted(records.items())
        ],
    }
    return report, details


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check the structure of the ADRs under docs/adr/.")
    parser.add_argument("--root", default=".", help="Project root (default: current directory).")
    parser.add_argument("--adr-dir", default="docs/adr", help="ADR folder, relative to root.")
    parser.add_argument("--product-dir", default="docs/product",
                        help="Vision and PRD folder, relative to root. With a prd.md, records need a Drivers: line.")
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
            print(f"{finding.level.upper():7} {finding.code:28} {finding.location}: {finding.message}")
        statuses = [r["status"] or "-" for r in details["records"]]
        counts = ", ".join(f"{s}={statuses.count(s)}" for s in dict.fromkeys(statuses)) or "none"
        print(f"adr: {errors} errors, {warnings} warnings, {infos} info "
              f"(records={len(details['records'])}, index={'yes' if details['index'] else 'no'}, "
              f"prd={'yes' if details['prd'] else 'no'}, statuses: {counts})")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
