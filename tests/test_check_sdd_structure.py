"""Tests for skills/software-design-doc/scripts/check_sdd_structure.py."""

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
import textwrap
import unittest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "software-design-doc"


def _load(name: str, path: Path):  # noqa: ANN202 - returns a module
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module  # dataclasses need the module registered
    spec.loader.exec_module(module)
    return module


checker = _load("check_sdd_structure", SKILL / "scripts" / "check_sdd_structure.py")
trace = _load("check_doc_trace_for_sdd", SKILL / "scripts" / "check_doc_trace.py")

VISION = """\
# Vision: Invoicer

- Status: Current
- Owner: Sample Maker
- Last Changed: 2026-12-01

## Outcomes

| ID | Outcome |
| --- | --- |
| G-001 | Freelancers send invoices without a spreadsheet. |
| G-002 | Nobody chases a payment that already arrived. |
"""

PRD = """\
# PRD: Invoicer

- Status: Accepted
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-12-01
- Last Changed: 2026-12-01

## User Stories

### US-001 (P1) Create an invoice

Goal: G-001

### US-002 (P1) Mark an invoice paid

Goal: G-002

## Functional Requirements

- **FR-001** [US-001] When the user submits a client and line items, the service shall store an open invoice.
- **FR-002** [US-001] If a line item amount is negative, then the service shall reject the invoice.
- **FR-003** [US-002] When the user marks an invoice paid, the service shall record the payment date.
"""

ADR = """\
# ADR 0001: Store invoices in SQLite

- ID: ADR-0001
- Date: 2026-12-01
- Status: Accepted

## Context

One process, one user.
"""

LITE = """\
# SDD: Invoicer

- Status: Draft
- Variant: Lite
- Doc Baseline Commit: 3f2a9c1d4b5e6f708192a3b4c5d6e7f8091a2b3c
- Last Reviewed On: 2026-12-15
- Derived From: `docs/product/prd.md` @ 2026-12-01

## Overview And Scope

Covers: US-001, US-002
Decisions: none

Invoicer is a single HTTP service that stores invoices for one freelancer.

## Context And Constraints

Covers: none
Decisions: none

- Actors: one freelancer using `curl` or a small script.

## Architecture

Covers: FR-001, FR-003
Decisions: ADR-0001

One process with an API layer over a store.

```mermaid
flowchart LR
  user([Freelancer]) --> api[API]
  api --> store[(SQLite file)]
```

## Key Flows

Covers: FR-001, FR-002
Decisions: none

### Create an invoice

1. The API validates line items and rejects negative amounts.
2. The store inserts the invoice with status `open`.

## Data

Covers: FR-001, FR-003
Decisions: ADR-0001

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Invoice | number, client, status, paid_on | SQLite | Never deleted |

## Interfaces

Covers: FR-001, FR-003
Decisions: none

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| `POST /invoices` | HTTP | Freelancer | 201 with number; 400 on a negative amount |

## Decisions And Risks

Covers: none
Decisions: ADR-0001

- Store invoices in one SQLite file: [ADR-0001](../adr/0001-store-invoices-in-sqlite.md)
- Risk: the file is lost. Mitigation: nightly copy.

## Coverage

"""

FULL = {
    "index.md": """\
# SDD: Invoicer

- Status: Accepted
- Variant: Full
- Doc Baseline Commit: unavailable (no git repository)
- Last Reviewed On: 2026-12-15
- Derived From: `docs/product/prd.md` @ 2026-12-01

## Overview And Scope

Covers: US-001, US-002
Decisions: none

Invoicer stores invoices for one freelancer.

## Document Map

1. [Context And Concerns](01-context-and-concerns.md)
2. [Architecture](02-architecture.md)
3. [Components](03-components.md)
4. [Data](04-data.md)
5. [Interfaces](05-interfaces.md)
6. [Runtime And Deployment](06-runtime-and-deployment.md)
7. [Quality And Risks](07-quality-and-risks.md)
8. [Coverage](08-coverage.md)
""",
    "01-context-and-concerns.md": """\
# Context And Concerns

## System Context

Covers: none
Decisions: none

The service sits between the freelancer and one SQLite file.

## Constraints

Covers: none
Decisions: ADR-0001

- Runs on one small machine.

## Stakeholders And Concerns

Covers: none
Decisions: none

| Stakeholder | Concern | Answered in |
| --- | --- | --- |
| Freelancer | Can an invoice be lost? | [Data](04-data.md) |

## Viewpoints And Views

Covers: none
Decisions: none

| Viewpoint | Concerns it answers | View |
| --- | --- | --- |
| Information | Loss of invoices | [Data](04-data.md) |
| State | Not applicable: invoices have two states | none |
""",
    "02-architecture.md": """\
# Architecture

## Architecture Overview

Covers: FR-001, FR-003
Decisions: ADR-0001

```mermaid
flowchart LR
  api[API] --> store[(SQLite)]
```

## Key Flows

Covers: FR-001, FR-002
Decisions: none

1. Validate, then insert.

## Decisions

Covers: none
Decisions: ADR-0001

- One SQLite file: [ADR-0001](../adr/0001-store-invoices-in-sqlite.md)
""",
    "03-components.md": """\
# Components

## API

Covers: FR-001, FR-002, FR-003
Decisions: none

- Responsibility: validate requests and call the store.
- Inputs: HTTP requests.
- Outputs: JSON responses.
- Dependencies: Store.
- Interfaces: `POST /invoices`, `POST /invoices/{number}/paid`.

## Store

Covers: FR-001, FR-003
Decisions: ADR-0001

- Responsibility: persist invoices.
- Inputs: invoice records.
- Outputs: stored invoices.
- Dependencies: SQLite.
- Interfaces: `save`, `mark_paid`.
""",
    "04-data.md": """\
# Data

## Data Model

Covers: FR-001
Decisions: none

- Invoice: number, client, items, status, paid_on.

## Storage And Lifecycle

Covers: FR-003
Decisions: ADR-0001

- One SQLite file; invoices are never deleted.
""",
    "05-interfaces.md": """\
# Interfaces

## Provided Interfaces

Covers: FR-001, FR-003
Decisions: none

- `POST /invoices`: create; 400 on a negative amount.

## Consumed Interfaces

Covers: none
Decisions: none

- None.
""",
    "06-runtime-and-deployment.md": """\
# Runtime And Deployment

## Deployment

Covers: none
Decisions: none

- One process on one machine.

## Operations

Covers: none
Decisions: none

- Logs to stdout.
""",
    "07-quality-and-risks.md": """\
# Quality And Risks

## Quality Scenarios

Covers: none
Decisions: ADR-0001

| Quality | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| Durability | Power loss mid-write | Normal use | No partial invoice | Crash test leaves no half rows |

## Risks

Covers: none
Decisions: none

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| File lost | Low | High | Nightly copy |
""",
    "08-coverage.md": """\
# Requirement Coverage

## Coverage

""",
}


class CheckerCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="sdd-structure-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, rel: str, text: str) -> None:
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")

    def product(self, adr: bool = True) -> None:
        self.write("docs/product/vision.md", VISION)
        self.write("docs/product/prd.md", PRD)
        if adr:
            self.write("docs/adr/0001-store-invoices-in-sqlite.md", ADR)

    def lite(self, text: str = LITE, coverage: bool = True) -> None:
        self.write("docs/sdd/index.md", text)
        if coverage:
            self.append_coverage("docs/sdd/index.md")

    def full(self, files: dict[str, str] | None = None, coverage: bool = True) -> None:
        for name, text in (files or FULL).items():
            self.write(f"docs/sdd/{name}", text)
        if coverage:
            self.append_coverage("docs/sdd/08-coverage.md")

    def append_coverage(self, rel: str) -> None:
        """Generate the coverage table the way the skill does: from check_doc_trace.py --coverage-table."""
        _, details = trace.run(trace.parse_args(["--root", str(self.dir)]))
        path = self.dir / rel
        path.write_text(path.read_text(encoding="utf-8") + trace.coverage_table(details) + "\n", encoding="utf-8")

    def run_check(self, *extra: str) -> tuple[int, dict]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = checker.main(["--root", str(self.dir), "--format", "json", *extra])
        return code, json.loads(out.getvalue())

    def codes(self, payload: dict) -> list[str]:
        return [f["code"] for f in payload["findings"]]


class Clean(CheckerCase):
    def test_lite_passes_both_checkers(self) -> None:
        self.product()
        self.lite()
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["variant"], "Lite")
        self.assertEqual(payload["design_sections"], 7)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace_code = trace.main(["--root", str(self.dir), "--format", "json", "--strict"])
        self.assertEqual(trace_code, 0, json.loads(out.getvalue())["findings"])

    def test_full_passes_both_checkers(self) -> None:
        self.product()
        self.full()
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["variant"], "Full")
        self.assertEqual(len(payload["files"]), 9)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace_code = trace.main(["--root", str(self.dir), "--format", "json", "--strict"])
        self.assertEqual(trace_code, 0, json.loads(out.getvalue())["findings"])

    def test_text_output_is_failures_plus_summary(self) -> None:
        self.product()
        self.lite()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            checker.main(["--root", str(self.dir)])
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("sdd: 0 errors, 0 warnings (variant=Lite"))

    def test_no_prd_needs_no_citation_lines(self) -> None:
        text = re.sub(r"^(Covers|Decisions): .*\n", "", LITE, flags=re.M)
        text = text.replace("- Derived From: `docs/product/prd.md` @ 2026-12-01\n", "")
        text = text.replace(" [ADR-0001](../adr/0001-store-invoices-in-sqlite.md)", " one file is enough for one user.")
        self.lite(text + "No PRD; requirements are unknown.\n", coverage=False)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertFalse(payload["prd"])


class DocumentControl(CheckerCase):
    def test_missing_and_bad_metadata(self) -> None:
        self.product()
        text = LITE.replace("Status: Draft", "Status: Done").replace("- Last Reviewed On: 2026-12-15\n", "")
        self.lite(text.replace("3f2a9c1d4b5e6f708192a3b4c5d6e7f8091a2b3c", "<git-sha>"))
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        codes = self.codes(payload)
        self.assertEqual(codes.count("bad-metadata"), 2)
        self.assertIn("missing-metadata", codes)

    def test_unavailable_baseline_is_allowed_but_not_for_as_built(self) -> None:
        self.product()
        text = LITE.replace("3f2a9c1d4b5e6f708192a3b4c5d6e7f8091a2b3c", "unavailable (no git repository)")
        self.lite(text)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.lite(text.replace("Status: Draft", "Status: As-built"))
        code, payload = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("as-built-without-baseline", self.codes(payload))

    def test_derived_from_required_with_prd(self) -> None:
        self.product()
        self.lite(LITE.replace("- Derived From: `docs/product/prd.md` @ 2026-12-01\n", ""))
        _, payload = self.run_check()
        self.assertIn("missing-metadata", self.codes(payload))

    def test_document_control_heading_is_accepted(self) -> None:
        self.product()
        self.lite(LITE.replace("# SDD: Invoicer\n\n", "# SDD: Invoicer\n\n## Document Control\n\n"))
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])


class Lite(CheckerCase):
    def test_missing_section(self) -> None:
        self.product()
        self.lite(LITE.replace("## Data\n", "## Storage\n"))
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("missing-section", self.codes(payload))

    def test_citation_lines_required_with_prd(self) -> None:
        self.product()
        self.lite(LITE.replace("Covers: FR-001, FR-002\nDecisions: none\n", ""))
        _, payload = self.run_check()
        codes = self.codes(payload)
        self.assertIn("covers-missing", codes)
        self.assertIn("decisions-missing", codes)

    def test_decisions_required_when_adrs_exist_without_prd(self) -> None:
        self.write("docs/adr/0001-store-invoices-in-sqlite.md", ADR)
        text = re.sub(r"^Covers: .*\n", "", LITE, flags=re.M)
        text = text.replace("Decisions: none\n\n### Create", "\n### Create")
        self.lite(text.replace("- Derived From: `docs/product/prd.md` @ 2026-12-01\n", ""), coverage=False)
        _, payload = self.run_check()
        self.assertEqual(self.codes(payload), ["decisions-missing"])

    def test_backticked_ids_are_malformed(self) -> None:
        self.product()
        self.lite(LITE.replace("Covers: FR-001, FR-003\nDecisions: ADR-0001\n\nOne process",
                               "Covers: `FR-001`\nDecisions: ADR 1\n\nOne process"))
        _, payload = self.run_check()
        codes = self.codes(payload)
        self.assertIn("covers-malformed", codes)
        self.assertIn("decisions-malformed", codes)

    def test_misplaced_citation_line(self) -> None:
        self.product()
        self.lite(LITE.replace("Covers: none\nDecisions: none\n\n- Actors:", "- Actors: someone.\n\nCovers: none\nDecisions: none\n\n- More:"))
        _, payload = self.run_check()
        self.assertIn("covers-misplaced", self.codes(payload))

    def test_covers_without_prd_warns(self) -> None:
        self.lite(LITE.replace("- Derived From: `docs/product/prd.md` @ 2026-12-01\n", "")
                  .replace(" [ADR-0001](../adr/0001-store-invoices-in-sqlite.md)", " one file."), coverage=False)
        code, payload = self.run_check()
        self.assertEqual(code, 0, payload["findings"])
        self.assertIn("covers-without-prd", self.codes(payload))

    def test_diagram_required_in_architecture(self) -> None:
        self.product()
        self.lite(re.sub(r"```mermaid.*?```\n", "", LITE, flags=re.S))
        _, payload = self.run_check()
        self.assertIn("diagram-missing", self.codes(payload))

    def test_coverage_must_be_generated_and_current(self) -> None:
        self.product()
        self.lite(LITE + "FR-001 is covered.\n", coverage=False)
        _, payload = self.run_check()
        self.assertIn("coverage-not-generated", self.codes(payload))
        self.lite()
        index = self.dir / "docs/sdd/index.md"
        index.write_text(index.read_text(encoding="utf-8").replace("Covers: FR-001, FR-002\n", "Covers: FR-001\n"),
                         encoding="utf-8")
        code, payload = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("coverage-stale", self.codes(payload))

    def test_coverage_section_references_are_compared(self) -> None:
        self.product()
        self.lite()
        index = self.dir / "docs/sdd/index.md"
        _, payload = self.run_check()
        self.assertNotIn("coverage-stale", self.codes(payload))
        text = index.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("| FR-001 |"))
        index.write_text(text.replace(row, row.replace("docs/sdd/index.md:", "docs/sdd/index.md:9", 1)), encoding="utf-8")
        _, payload = self.run_check()
        self.assertIn("coverage-stale", self.codes(payload))

    def test_placeholders_and_markers(self) -> None:
        self.product()
        self.lite(LITE.replace("Invoicer is a single", "<What it does> TODO. Invoicer is a single"))
        _, payload = self.run_check()
        self.assertEqual(self.codes(payload).count("placeholder"), 2)

    def test_code_comments_and_br_are_not_placeholders(self) -> None:
        self.product()
        extra = "\n<!-- <guidance> TODO -->\nRoutes such as `/invoices/<number>` return `List<Invoice>`.<br>\n"
        self.lite(LITE.replace("## Context And Constraints", extra + "\n## Context And Constraints"))
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])

    def test_broken_link(self) -> None:
        self.product(adr=False)
        self.lite(LITE.replace("Decisions: ADR-0001", "Decisions: none"))
        _, payload = self.run_check()
        self.assertIn("broken-link", self.codes(payload))


class Full(CheckerCase):
    def test_numbered_files_select_full(self) -> None:
        self.product()
        files = dict(FULL)
        files["index.md"] = files["index.md"].replace("- Variant: Full\n", "")
        self.full(files)
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["variant"], "Full")

    def test_variant_mismatch(self) -> None:
        self.product()
        files = dict(FULL)
        files["index.md"] = files["index.md"].replace("Variant: Full", "Variant: Lite")
        self.full(files)
        _, payload = self.run_check()
        self.assertIn("variant-mismatch", self.codes(payload))

    def test_missing_file_and_map_link(self) -> None:
        self.product()
        files = {k: v for k, v in FULL.items() if k != "06-runtime-and-deployment.md"}
        files["index.md"] = files["index.md"].replace("5. [Interfaces](05-interfaces.md)\n", "")
        self.full(files)
        _, payload = self.run_check()
        codes = self.codes(payload)
        self.assertIn("missing-file", codes)
        self.assertIn("map-missing-link", codes)
        self.assertIn("broken-link", codes)

    def test_component_and_scenario_fields(self) -> None:
        self.product()
        files = dict(FULL)
        files["03-components.md"] = files["03-components.md"].replace("- Inputs: invoice records.\n", "")
        files["07-quality-and-risks.md"] = files["07-quality-and-risks.md"].replace("| Measure |", "| Check |")
        self.full(files)
        _, payload = self.run_check()
        codes = self.codes(payload)
        self.assertIn("component-fields", codes)
        self.assertIn("scenario-fields", codes)

    def test_diagram_required_in_architecture_overview(self) -> None:
        self.product()
        files = dict(FULL)
        files["02-architecture.md"] = re.sub(r"```mermaid.*?```\n", "", files["02-architecture.md"], flags=re.S)
        self.full(files)
        _, payload = self.run_check()
        self.assertIn("diagram-missing", self.codes(payload))

    def test_forced_variant(self) -> None:
        self.product()
        self.lite()
        _, payload = self.run_check("--variant", "full")
        self.assertEqual(payload["variant"], "Full")
        self.assertIn("missing-file", self.codes(payload))


class Arguments(CheckerCase):
    def test_dirs_must_stay_inside_root(self) -> None:
        self.lite(coverage=False)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = checker.main(["--root", str(self.dir), "--sdd-dir", "../elsewhere"])
        self.assertEqual(code, 2)

    def test_no_sdd_is_a_usage_error(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = checker.main(["--root", str(self.dir)])
        self.assertEqual(code, 2)


class TemplatesMatchChecker(CheckerCase):
    """Filled only with placeholders, the templates must already have every file, heading, and line the checker needs."""

    STRUCTURAL = {"missing-section", "section-order", "missing-file", "missing-metadata", "missing-title",
                  "diagram-missing", "map-missing-link", "broken-link", "components-missing", "component-fields",
                  "scenario-fields", "covers-missing", "decisions-missing", "covers-misplaced", "decisions-misplaced"}

    def blocks(self, name: str) -> list[tuple[str, str]]:
        text = (SKILL / "references" / name).read_text(encoding="utf-8")
        return re.findall(r"(?:^### `([^`]+)`\n\n)?~~~~markdown\n(.*?)~~~~", text, re.S | re.M)

    def structural(self, payload: dict) -> list[dict]:
        return [f for f in payload["findings"] if f["code"] in self.STRUCTURAL]

    def test_lite_template(self) -> None:
        self.product()
        blocks = self.blocks("lite-template.md")
        self.assertEqual(len(blocks), 1)
        self.write("docs/sdd/index.md", blocks[0][1])
        _, payload = self.run_check()
        self.assertEqual(payload["variant"], "Lite")
        self.assertEqual(self.structural(payload), [])
        self.assertIn("placeholder", self.codes(payload))

    def test_full_templates(self) -> None:
        self.product()
        blocks = self.blocks("full-templates.md")
        self.assertEqual([name for name, _ in blocks], [name for name, _ in checker.FULL_FILES])
        for name, body in blocks:
            self.write(f"docs/sdd/{name}", body)
        _, payload = self.run_check()
        self.assertEqual(payload["variant"], "Full")
        self.assertEqual(self.structural(payload), [])


if __name__ == "__main__":
    unittest.main()
