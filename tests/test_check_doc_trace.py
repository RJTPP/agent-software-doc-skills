"""Tests for scripts/check_doc_trace.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("check_doc_trace", ROOT / "scripts" / "check_doc_trace.py")
trace = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["check_doc_trace"] = trace  # dataclasses need the module registered
SPEC.loader.exec_module(trace)

VISION = """\
# Vision: Notekeep

- Status: Current
- Owner: Sample Maker
- Last Changed: 2026-12-01

## Outcomes

| ID | Outcome |
| --- | --- |
| G-001 | People capture a thought in under a few seconds. |
| G-002 | Notes stay private on the device. |
"""

PRD = """\
# PRD: Notekeep

- Status: Accepted
- Derived From: docs/product/vision.md @ 2026-12-01

## Stories

### US-001 (P1) Quick capture
Goal: G-001

- **FR-001** [US-001] When the user presses the capture shortcut, the app shall open an empty note.
- **FR-002** [US-001] When a note is empty on close, the app shall discard it.

### US-002 (P2) Search
Goal: G-001

- **FR-003** [US-002] When the user types a query, the app shall list matching notes.

## Non-functional

- **NFR-001** [G-002] The app shall store notes only on the local device.

## Success Criteria

| ID | Goal | Signal | Metric |
| --- | --- | --- | --- |
| SC-001 | G-001 | Capture time | Median under 3 s |

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
| FR-004 | FR-003 | Merged into search |
"""

SDD = """\
# SDD: Notekeep

- Status: Accepted
- Doc Baseline Commit: {baseline}

## 1. Capture flow

Covers: FR-001, FR-002
Decisions: ADR-0001

## 2. Storage

Covers: NFR-001
Decisions: none
"""

ADR = """\
# ADR 0001: Store notes as files

- ID: 0001
- Date: 2026-12-02
- Status: Accepted

## Related Links

Drivers: NFR-001
"""


class TraceCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="trace-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, rel: str, text: str) -> Path:
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
        return path

    def full_tree(self, baseline: str = "none") -> None:
        self.write("docs/product/vision.md", VISION)
        self.write("docs/product/prd.md", PRD)
        self.write("docs/sdd/index.md", SDD.format(baseline=baseline))
        self.write("docs/adr/0001-store-notes-as-files.md", ADR)

    def run_check(self, *extra: str) -> tuple[int, dict]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = trace.main(["--root", str(self.dir), "--format", "json", *extra])
        return code, json.loads(out.getvalue())

    def codes(self, payload: dict) -> list[str]:
        return [f["code"] for f in payload["findings"]]


class CleanTree(TraceCase):
    def test_clean_tree_passes(self) -> None:
        self.full_tree()
        code, payload = self.run_check()
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["errors"], 0)
        self.assertEqual(payload["ids_defined"], 9)
        self.assertEqual(payload["ids_retired"], 1)
        self.assertEqual(payload["coverage"]["FR-001"]["priority"], "P1")
        self.assertEqual(payload["coverage"]["FR-003"]["priority"], "P2")
        self.assertTrue(payload["coverage"]["FR-001"]["sections"])

    def test_text_output_is_failures_plus_summary(self) -> None:
        self.full_tree()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace.main(["--root", str(self.dir)])
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("trace: 0 errors"))

    def test_missing_documents_are_fine(self) -> None:
        self.write("docs/product/prd.md", PRD)
        code, payload = self.run_check()
        self.assertEqual(code, 0)
        self.assertEqual(payload["errors"], 0)  # vision absent: goal citations are not dangling


class Errors(TraceCase):
    def test_dangling_citation(self) -> None:
        self.full_tree()
        self.write("docs/sdd/index.md", SDD.format(baseline="none").replace("FR-002", "FR-009"))
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("dangling-id", self.codes(payload))

    def test_duplicate_and_wrong_owner(self) -> None:
        self.full_tree()
        self.write("docs/product/prd.md", PRD + "\n- **FR-001** [US-001] Duplicate.\n- **G-005** wrong place\n")
        code, payload = self.run_check()
        self.assertIn("id-duplicate", self.codes(payload))
        self.assertIn("id-wrong-owner", self.codes(payload))

    def test_story_without_goal(self) -> None:
        self.full_tree()
        self.write("docs/product/prd.md", PRD.replace("Goal: G-001\n\n- **FR-003**", "\n- **FR-003**"))
        code, payload = self.run_check()
        self.assertIn("story-without-goal", self.codes(payload))

    def test_dangling_adr(self) -> None:
        self.full_tree()
        self.write("docs/sdd/index.md", SDD.format(baseline="none").replace("ADR-0001", "ADR-0002"))
        code, payload = self.run_check()
        self.assertIn("dangling-adr", self.codes(payload))

    def test_paths_must_stay_inside_root(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = trace.main(["--root", str(self.dir), "--sdd-dir", "../elsewhere"])
        self.assertEqual(code, 2)


class Warnings(TraceCase):
    def test_p1_uncovered(self) -> None:
        self.full_tree()
        self.write("docs/sdd/index.md", SDD.format(baseline="none").replace("FR-001, FR-002", "FR-002"))
        code, payload = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("p1-uncovered", self.codes(payload))
        code, _ = self.run_check("--strict")
        self.assertEqual(code, 1)

    def test_p2_uncovered_is_not_reported(self) -> None:
        self.full_tree()
        _, payload = self.run_check()
        self.assertNotIn("FR-003", json.dumps([f for f in payload["findings"] if f["code"] == "p1-uncovered"]))

    def test_retired_id_cited(self) -> None:
        self.full_tree()
        self.write("docs/sdd/index.md", SDD.format(baseline="none").replace("Covers: NFR-001", "Covers: NFR-001, FR-004"))
        _, payload = self.run_check()
        self.assertIn("retired-id-cited", self.codes(payload))

    def test_superseded_adr_cited(self) -> None:
        self.full_tree()
        self.write("docs/adr/0001-store-notes-as-files.md", ADR.replace("Accepted", "Superseded"))
        _, payload = self.run_check()
        self.assertIn("superseded-adr-cited", self.codes(payload))
        finding = next(f for f in payload["findings"] if f["code"] == "superseded-adr-cited")
        lines = SDD.format(baseline="none").splitlines()
        self.assertIn(f"index.md:{lines.index('Decisions: ADR-0001') + 1} ", finding["location"])

    def test_ids_in_code_spans_are_ignored(self) -> None:
        self.full_tree()
        self.write("docs/sdd/index.md", SDD.format(baseline="none") + "\nExample: `FR-999` is how IDs look.\n")
        _, payload = self.run_check()
        self.assertNotIn("dangling-id", self.codes(payload))

    def test_tests_naming_ids(self) -> None:
        self.full_tree()
        self.write("tests/test_capture.py", "def test_fr_001_opens_note():\n    pass\n")
        _, payload = self.run_check("--tests", "tests/**/*.py")
        untested = [f["message"] for f in payload["findings"] if f["code"] == "p1-untested"]
        self.assertEqual(len(untested), 1)
        self.assertIn("FR-002", untested[0])
        self.assertTrue(payload["coverage"]["FR-001"]["tested"])

    def test_coverage_table(self) -> None:
        self.full_tree()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace.main(["--root", str(self.dir), "--coverage-table"])
        self.assertIn("| FR-003 | P2 | - | missing |", out.getvalue())


@unittest.skipUnless(shutil.which("git"), "git not installed")
class Suspect(TraceCase):
    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.dir), *args], check=True, capture_output=True, text=True).stdout

    def test_changed_requirement_marks_section_suspect(self) -> None:
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.full_tree()
        self.git("add", ".")
        self.git("commit", "-qm", "docs")
        head = self.git("rev-parse", "HEAD").strip()
        self.write("docs/sdd/index.md", SDD.format(baseline=head))
        prd = self.dir / "docs/product/prd.md"
        prd.write_text(prd.read_text().replace("discard it.", "keep it as a draft."), encoding="utf-8")
        _, payload = self.run_check("--since-baseline")
        self.assertEqual(payload["baseline"], head)
        self.assertEqual(len(payload["suspect"]), 1)
        self.assertEqual(payload["suspect"][0]["changed"], ["FR-002"])
        self.assertIn("1. Capture flow", payload["suspect"][0]["section"])

    def test_missing_baseline_is_a_warning(self) -> None:
        self.full_tree()
        _, payload = self.run_check("--since-baseline")
        self.assertIn("baseline-missing", self.codes(payload))

    def test_bad_revision_is_an_error(self) -> None:
        self.git("init", "-q")
        self.full_tree()
        code, payload = self.run_check("--since", "not-a-rev")
        self.assertEqual(code, 1)
        self.assertIn("baseline-unavailable", self.codes(payload))


if __name__ == "__main__":
    unittest.main()
