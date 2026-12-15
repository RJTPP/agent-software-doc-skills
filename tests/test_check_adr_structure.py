"""Tests for skills/architecture-decision-record/scripts/check_adr_structure.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "architecture-decision-record"


def _load(name: str, path: Path):  # noqa: ANN202 - returns a module
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module  # dataclasses need the module registered
    spec.loader.exec_module(module)
    return module


checker = _load("check_adr_structure", SKILL / "scripts" / "check_adr_structure.py")
trace = _load("check_doc_trace_for_adr", SKILL / "scripts" / "check_doc_trace.py")

PRD = """\
# PRD: Parcel Desk

- Status: Accepted

## User Stories

### US-001 (P1) Register a parcel

Goal: G-001

## Functional Requirements

- **FR-001** [US-001] When a parcel arrives, the app shall store its shelf and recipient.
- **FR-002** [US-001] If the same barcode is scanned twice, then the app shall keep one record.
"""


def record(number: int, title: str, status: str, date: str = "2026-03-02", extra: str = "",
           drivers: str = "- Drivers: FR-001\n", confirmation: str = "") -> str:
    return f"""\
# ADR {number:04d}: {title}

- ID: ADR-{number:04d}
- Date: {date}
- Status: {status}
{extra}
## Context

Parcels arrive faster than one clerk can log them.

## Decision

{title}.

## Alternatives Considered

- Paper log: easy to lose.

## Consequences

- One place to look up a parcel.
{confirmation}
## Related Links

{drivers}"""


ADR_1 = record(1, "Store parcels in a spreadsheet", "Superseded",
               extra="- Superseded By: [ADR-0002](0002-store-parcels-in-sqlite.md)\n")
ADR_2 = record(2, "Store parcels in SQLite", "Accepted", date="2026-04-10",
               extra="- Supersedes: [ADR-0001](0001-store-parcels-in-a-spreadsheet.md)\n")
ADR_3 = record(3, "Print labels from the browser", "Proposed", date="2026-05-01", drivers="- Drivers: FR-001, FR-002\n")
FILES = {
    "0001-store-parcels-in-a-spreadsheet.md": ADR_1,
    "0002-store-parcels-in-sqlite.md": ADR_2,
    "0003-print-labels-from-the-browser.md": ADR_3,
}
INDEX = """\
# Architecture Decision Records

| ID | Title | Status | Date | Links |
| --- | --- | --- | --- | --- |
| ADR-0001 | [Store parcels in a spreadsheet](0001-store-parcels-in-a-spreadsheet.md) | Superseded | 2026-03-02 | Superseded by [ADR-0002](0002-store-parcels-in-sqlite.md) |
| ADR-0002 | [Store parcels in SQLite](0002-store-parcels-in-sqlite.md) | Accepted | 2026-04-10 | Supersedes [ADR-0001](0001-store-parcels-in-a-spreadsheet.md) |
| ADR-0003 | [Print labels from the browser](0003-print-labels-from-the-browser.md) | Proposed | 2026-05-01 | |
"""


class CheckerCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="adr-structure-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, rel: str, text: str) -> None:
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def collection(self, files: dict[str, str] | None = None, index: str | None = INDEX, prd: bool = True) -> None:
        for name, text in (FILES if files is None else files).items():
            self.write(f"docs/adr/{name}", text)
        if index is not None:
            self.write("docs/adr/index.md", index)
        if prd:
            self.write("docs/product/prd.md", PRD)

    def one(self, text: str, number: int = 1, title: str = "Store parcels in SQLite", status: str = "Accepted",
            date: str = "2026-03-02", prd: bool = True) -> None:
        """A single record with a matching index row."""
        name = f"{number:04d}-store-parcels-in-sqlite.md"
        index = INDEX.split("| ADR-0001")[0] + f"| ADR-{number:04d} | [{title}]({name}) | {status} | {date} | |\n"
        self.collection({name: text}, index, prd)

    def run_check(self, *extra: str) -> tuple[int, dict]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = checker.main(["--root", str(self.dir), "--format", "json", *extra])
        return code, json.loads(out.getvalue())

    def found(self, payload: dict) -> list[tuple[str, str]]:
        return [(f["level"], f["code"]) for f in payload["findings"]]


class Clean(CheckerCase):
    def test_collection_passes_both_checkers(self) -> None:
        self.collection()
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual([r["id"] for r in payload["records"]], ["ADR-0001", "ADR-0002", "ADR-0003"])
        self.assertEqual(payload["records"][2]["drivers"], ["FR-001", "FR-002"])
        self.assertEqual(payload["records"][0]["superseded_by"], ["ADR-0002"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace_code = trace.main(["--root", str(self.dir), "--format", "json", "--strict"])
        self.assertEqual(trace_code, 0, json.loads(out.getvalue())["findings"])

    def test_text_output_is_failures_plus_summary(self) -> None:
        self.collection()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = checker.main(["--root", str(self.dir)])
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("adr: 0 errors, 0 warnings, 0 info (records=3, index=yes, prd=yes"), lines[0])

    def test_metadata_heading_and_bare_id_are_accepted(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted").replace("- ID: ADR-0001", "## Metadata\n\n- ID: 0001")
        self.one(text)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])

    def test_confirmation_between_consequences_and_related_links(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted",
                      confirmation="\n## Confirmation\n\nA test fails when the app opens a second database file.\n")
        self.one(text)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])

    def test_headings_in_code_blocks_are_ignored(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted").replace(
            "## Decision\n", "```markdown\n## Not a section\n- Status: Rejected\n```\n\n## Decision\n")
        self.one(text)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])

    def test_supersession_chain_is_valid(self) -> None:
        first, second, third = FILES
        files = {
            first: ADR_1,
            second: ADR_2.replace("- Status: Accepted", "- Status: Superseded").replace(
                "## Context", f"- Superseded By: [ADR-0003]({third})\n\n## Context", 1),
            third: record(3, "Print labels from the browser", "Accepted", date="2026-05-01",
                          extra=f"- Supersedes: [ADR-0002]({second})\n"),
        }
        index = INDEX.replace("| Accepted | 2026-04-10 | Supersedes [ADR-0001](0001-store-parcels-in-a-spreadsheet.md) |",
                              f"| Superseded | 2026-04-10 | Supersedes [ADR-0001]({first}); by [ADR-0003]({third}) |")
        index = index.replace("| Proposed | 2026-05-01 | |", f"| Accepted | 2026-05-01 | Supersedes [ADR-0002]({second}) |")
        self.collection(files, index)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])


class RecordShape(CheckerCase):
    def test_bad_filename(self) -> None:
        self.collection({"0001_Store_Parcels.md": record(1, "Store parcels in SQLite", "Accepted")}, None)
        _, payload = self.run_check()
        self.assertIn(("error", "bad-filename"), self.found(payload))

    def test_title_and_id_must_match_the_filename(self) -> None:
        text = record(2, "Store parcels in SQLite", "Accepted")
        self.one(text)
        _, payload = self.run_check()
        self.assertIn(("error", "title-number-mismatch"), self.found(payload))
        self.assertIn(("error", "id-mismatch"), self.found(payload))

    def test_bad_title(self) -> None:
        self.one(record(1, "Store parcels in SQLite", "Accepted").replace("# ADR 0001: ", "# "))
        _, payload = self.run_check()
        self.assertIn(("error", "bad-title"), self.found(payload))

    def test_bad_date_and_status(self) -> None:
        self.one(record(1, "Store parcels in SQLite", "Approved", date="2026-02-30"), status="Approved", date="2026-02-30")
        _, payload = self.run_check()
        self.assertIn(("error", "bad-date"), self.found(payload))
        self.assertIn(("error", "bad-status"), self.found(payload))

    def test_missing_metadata(self) -> None:
        self.one(re.sub(r"- Date: .*\n", "", record(1, "Store parcels in SQLite", "Accepted")))
        _, payload = self.run_check()
        self.assertIn(("error", "missing-metadata"), self.found(payload))

    def test_sections_required_in_order(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted")
        self.one(text.replace("## Consequences", "## Outcome"))
        _, payload = self.run_check()
        self.assertIn(("error", "missing-section"), self.found(payload))
        swapped = text.replace("## Context", "## TEMP").replace("## Decision", "## Context").replace("## TEMP", "## Decision")
        self.one(swapped)
        _, payload = self.run_check()
        self.assertIn(("error", "section-order"), self.found(payload))

    def test_confirmation_after_related_links(self) -> None:
        self.one(record(1, "Store parcels in SQLite", "Accepted") + "\n## Confirmation\n\nReview the schema each release.\n")
        _, payload = self.run_check()
        self.assertEqual(self.found(payload), [("error", "section-order")])

    def test_placeholders_and_markers(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted").replace("Paper log: easy to lose.", "<Option>: TODO.")
        self.one(text)
        _, payload = self.run_check()
        self.assertEqual([c for _, c in self.found(payload)], ["placeholder", "placeholder"])

    def test_broken_adr_link_is_an_error_but_stale_design_link_is_info(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted",
                      drivers="- Drivers: FR-001\n- Design: [Data](../sdd/index.md#data)\n- See [ADR-0009](0009-gone.md)\n")
        self.one(text)
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn(("info", "stale-link"), self.found(payload))
        self.assertIn(("error", "broken-link"), self.found(payload))


class Drivers(CheckerCase):
    def drivers(self, line: str, prd: bool = True, status: str = "Accepted") -> list[tuple[str, str]]:
        self.one(record(1, "Store parcels in SQLite", status, drivers=line), status=status, prd=prd)
        _, payload = self.run_check()
        return self.found(payload)

    def test_missing_with_prd_is_a_warning(self) -> None:
        self.assertEqual(self.drivers("No related documents.\n"), [("warning", "drivers-missing")])

    def test_missing_without_prd_is_info(self) -> None:
        self.assertEqual(self.drivers("No related documents.\n", prd=False), [("info", "drivers-missing")])

    def test_none_needs_a_reason(self) -> None:
        self.assertEqual(self.drivers("- Drivers: none\n"), [("warning", "drivers-none-without-reason")])
        self.assertEqual(self.drivers("- Drivers: none - no PRD exists yet\n", prd=False), [])
        self.assertEqual(self.drivers("- Drivers: none (an operating constraint, not a requirement)\n"), [])

    def test_malformed_values(self) -> None:
        self.assertEqual(self.drivers("- Drivers: `FR-001`\n"), [("error", "drivers-malformed")])
        self.assertEqual(self.drivers("- Drivers: FR-001 and speed\n"), [("error", "drivers-malformed")])

    def test_ids_without_a_prd(self) -> None:
        self.assertEqual(self.drivers("- Drivers: FR-001\n", prd=False), [("warning", "drivers-without-prd")])

    def test_misplaced(self) -> None:
        text = record(1, "Store parcels in SQLite", "Accepted", drivers="See the PRD.\n")
        self.one(text.replace("## Consequences\n", "## Consequences\n\nDrivers: FR-001\n"))
        _, payload = self.run_check()
        self.assertEqual(self.found(payload), [("warning", "drivers-misplaced")])

    def test_dangling_drivers_are_left_to_the_trace_check(self) -> None:
        self.assertEqual(self.drivers("- Drivers: FR-001, FR-099\n"), [])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace.main(["--root", str(self.dir), "--format", "json"])
        self.assertIn("dangling-id", [f["code"] for f in json.loads(out.getvalue())["findings"]])


class Supersession(CheckerCase):
    def codes(self, files: dict[str, str], index: str = INDEX) -> list[tuple[str, str]]:
        self.collection(files, index)
        _, payload = self.run_check()
        return self.found(payload)

    def test_missing_back_link(self) -> None:
        files = dict(FILES)
        files["0001-store-parcels-in-a-spreadsheet.md"] = re.sub(r"- Superseded By: .*\n", "", ADR_1)
        found = self.codes(files)
        self.assertIn(("error", "superseded-without-link"), found)
        self.assertIn(("error", "supersession-mismatch"), found)

    def test_old_record_still_accepted(self) -> None:
        files = dict(FILES)
        files["0001-store-parcels-in-a-spreadsheet.md"] = ADR_1.replace("- Status: Superseded", "- Status: Accepted")
        self.assertIn(("error", "supersession-status"), self.codes(files, INDEX.replace("| Superseded |", "| Accepted |")))

    def test_proposed_replacement_must_not_supersede(self) -> None:
        files = dict(FILES)
        files["0002-store-parcels-in-sqlite.md"] = ADR_2.replace("- Status: Accepted", "- Status: Proposed")
        self.assertIn(("error", "supersession-status"), self.codes(files, INDEX.replace("| Accepted |", "| Proposed |")))

    def test_dangling_and_self_links(self) -> None:
        files = dict(FILES)
        files["0002-store-parcels-in-sqlite.md"] = ADR_2.replace(
            "[ADR-0001](0001-store-parcels-in-a-spreadsheet.md)", "ADR-0002, ADR-0042")
        found = self.codes(files)
        self.assertIn(("error", "supersession-self"), found)
        self.assertIn(("error", "supersession-dangling"), found)

    def test_supersession_link_to_a_wrong_filename(self) -> None:
        files = dict(FILES)
        files["0001-store-parcels-in-a-spreadsheet.md"] = ADR_1.replace("(0002-store-parcels-in-sqlite.md)", "(0002-old-name.md)")
        self.assertEqual(self.codes(files), [("error", "broken-link")])

    def test_cycle(self) -> None:
        first, second, _ = FILES
        files = dict(FILES)
        files[first] = ADR_1.replace("## Context", f"- Supersedes: [ADR-0002]({second})\n\n## Context", 1)
        files[second] = ADR_2.replace("- Status: Accepted", "- Status: Superseded").replace(
            "## Context", f"- Superseded By: [ADR-0001]({first})\n\n## Context", 1)
        self.assertEqual([c for _, c in self.codes(files)].count("supersession-cycle"), 1)


class Index(CheckerCase):
    def found_with(self, index: str | None) -> list[tuple[str, str]]:
        self.collection(index=index)
        _, payload = self.run_check()
        return self.found(payload)

    def test_index_is_required(self) -> None:
        self.assertEqual(self.found_with(None), [("error", "index-missing")])

    def test_table_header(self) -> None:
        self.assertEqual(self.found_with("# Architecture Decision Records\n"), [("error", "index-table-missing")])
        self.assertIn(("error", "index-columns"), self.found_with(INDEX.replace("| Links |", "| Notes |")))

    def test_rows_match_files(self) -> None:
        last = INDEX.splitlines(keepends=True)[-1]
        self.assertEqual(self.found_with(INDEX.replace(last, "")), [("error", "index-missing-row")])
        extra = INDEX + last.replace("0003", "0004")
        self.assertEqual(self.found_with(extra), [("error", "index-unknown"), ("error", "broken-link")])
        self.assertIn(("error", "index-duplicate"), self.found_with(INDEX + last))

    def test_row_values_match_records(self) -> None:
        self.assertEqual(self.found_with(INDEX.replace("| Proposed | 2026-05-01 |", "| Accepted | 2026-05-02 |")),
                         [("error", "index-status"), ("error", "index-date")])
        self.assertEqual(self.found_with(INDEX.replace("[Print labels from the browser]", "[Print labels]")),
                         [("warning", "index-title-mismatch")])
        self.assertEqual(self.found_with(INDEX.replace("[Print labels from the browser](0003-print-labels-from-the-browser.md)",
                                                       "Print labels from the browser")),
                         [("error", "index-title-link")])

    def test_supersession_links_and_order(self) -> None:
        bare = INDEX.replace("Superseded by [ADR-0002](0002-store-parcels-in-sqlite.md)", "")
        self.assertEqual(self.found_with(bare), [("warning", "index-supersession-links")])
        lines = INDEX.splitlines(keepends=True)
        self.assertEqual(self.found_with("".join(lines[:4] + [lines[5], lines[4], lines[6]])), [("warning", "index-order")])


class CollectionAndArguments(CheckerCase):
    def test_duplicate_numbers(self) -> None:
        files = dict(FILES)
        files["0003-scan-barcodes-with-a-phone.md"] = record(3, "Scan barcodes with a phone", "Accepted")
        self.collection(files)
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn(("error", "adr-duplicate"), self.found(payload))

    def test_empty_folder_and_other_files(self) -> None:
        self.write("docs/adr/README.md", "# How we write ADRs\n")
        self.write("docs/adr/template.md", "# ADR NNNN: <Title>\n")
        code, payload = self.run_check()
        self.assertEqual((code, payload["records"], payload["findings"]), (0, [], []))

    def test_custom_dirs_and_errors(self) -> None:
        self.write("decisions/0001-store-parcels-in-sqlite.md", record(1, "Store parcels in SQLite", "Accepted"))
        code, payload = self.run_check("--adr-dir", "decisions")
        self.assertEqual(code, 1)
        self.assertEqual(self.found(payload), [("warning", "drivers-without-prd"), ("error", "index-missing")])
        for extra in (["--adr-dir", "../decisions"], []):
            with self.subTest(extra=extra), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(checker.main(["--root", str(self.dir), *extra]), 2)


class TemplateMatchesChecker(CheckerCase):
    """The unfilled template must already have every section and line the checker needs."""

    def test_template(self) -> None:
        text = (SKILL / "references" / "adr-template.md").read_text(encoding="utf-8")
        blocks = re.findall(r"~~~~markdown\n(.*?)~~~~", text, re.S)
        self.assertEqual(len(blocks), 2)
        body = blocks[0].replace("NNNN", "0001").replace("<Decision Title>", "Store parcels in SQLite")
        index = blocks[1].replace("<Decision Title>", "Store parcels in SQLite").replace("0001-kebab-title.md",
                                                                                         "0001-store-parcels-in-sqlite.md")
        self.collection({"0001-store-parcels-in-sqlite.md": body}, index)
        _, payload = self.run_check()
        # Everything still reported must come from an unfilled value, not from a missing or misplaced part.
        self.assertEqual({code for _, code in self.found(payload)},
                         {"placeholder", "bad-date", "drivers-malformed", "stale-link", "index-date"}, payload["findings"])


if __name__ == "__main__":
    unittest.main()
