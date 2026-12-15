"""Tests for skills/product-doc/scripts/check_product_doc.py."""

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
SKILL = ROOT / "skills" / "product-doc"


def _load(name: str, path: Path):  # noqa: ANN202 - returns a module
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module  # dataclasses need the module registered
    spec.loader.exec_module(module)
    return module


checker = _load("check_product_doc", SKILL / "scripts" / "check_product_doc.py")
trace = _load("check_doc_trace_for_product_doc", SKILL / "scripts" / "check_doc_trace.py")

VISION = """\
# Vision: Weeknight

- Status: Current
- Owner: Sample Maker
- Last Changed: 2026-12-15

## One-Liner

Weeknight plans dinner from what is already in the kitchen, against recipe apps that start from shopping.

## Why It Exists

At six in the evening the maker found only recipes that needed a shop run, ordered takeaway, and threw out spinach.

## For Whom, And Not For Whom

- For: one tired person cooking for a small household on weeknights.
- Not for: enthusiasts planning elaborate weekend meals.

## The Job And The Switch

- Job: When I get home with no plan, I want to know what I can cook with what I have, so I can skip the shop.
- Push: deciding is exhausting. Pull: an answer in seconds. Anxiety: inventories sound like chores. Habit: takeaway.

## Feel And Mental Model

- Feel: calm, not sleepy; plain, not bare.
- Mental model: It is like a friend glancing into your fridge.

## Principles

1. **Use-up over discovery.** Waste is the pain. Decides: rank by ingredients on hand.
2. **Rough over exact.** Nobody weighs leftovers. Decides: quantities are "some" or "plenty".
3. **Fewer choices over more options.** Tired cooks want a nudge. Decides: show three suggestions.

## Non-Goals And Appetite

- Grocery ordering: it exists to avoid the shop run.

Appetite: a side project with weekend maintenance only.

## Outcomes

| ID | Outcome (what users do differently) | Kind |
| --- | --- | --- |
| G-001 | Users decide on dinner from the app instead of ordering in. | Table stakes |
| G-002 | Users cook with food that would have been thrown away. | Competes on |

## Leaps Of Faith

- Users will say roughly what they have — Leap of faith: untested.

Stability: change this vision only when its purpose, audience, or principles change.
"""

PRD = """\
# PRD: Weeknight — first release

- Status: Draft
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-12-15
- Last Changed: 2026-12-15

## Goals Served

The first release records what is on hand and suggests dinners that use it.

| Focus | Goal | Served by |
| --- | --- | --- |
| Decide tonight | G-001 | US-001, US-002 |

## User Stories

### US-001 (P1) Note what is on hand

Goal: G-001

When I open the fridge, I want to note what I have, so I can get suggestions later.

- Given an empty list, when the user adds "spinach", then spinach appears marked "some".

### US-002 (P2) Get suggestions

Goal: G-001, G-002

When I get home with no plan, I want three ideas, so I can start cooking.

- Given spinach is listed, when the user asks for suggestions, then three recipes appear.

## Functional Requirements

- **FR-001** [US-001] When the user adds an ingredient, the app shall list it with the quantity "some".
- **FR-002** [US-002] When the user asks for suggestions, the app shall show three recipes ranked by pantry use.
- **FR-003** [US-002] If the pantry list is empty, then the app shall prompt the user to add ingredients.

## Out Of Scope This Release

- Shared household pantries: single cook first.

## Assumptions And Open Questions

- Assumption: a bundled recipe set is enough for the first release.
- **Q-001** blocks FR-002: should ranking prefer ingredients that spoil soonest? (Owner: Sample Maker)

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
| FR-004 | FR-003 | Merged empty-state handling |
"""

FULL_EXTRA = """\
## Non-Functional Requirements

- **NFR-001** [G-002] The app shall work without a network connection.

## Key Entities

- **Ingredient**: something on hand with a rough quantity.

## Success Criteria

| ID | Goal | Signal | Metric | Baseline | Target |
| --- | --- | --- | --- | --- | --- |
| SC-001 | G-002 | Dinners cooked from suggestions | Cooked per user per week | Unknown | 3 (leading) |

"""

FULL_TAIL = """\
## Technical Questions For Design

- How are recipes updated without a server (relates to NFR-001)?

## Clarifications

### Session 2026-12-15

- Q: Exact quantities? → A: No (affects FR-001).

## Definition Of Done

- Every P1 requirement is implemented and a test names its ID.

"""


def full_prd() -> str:
    text = PRD.replace("- Variant: Lite", "- Variant: Full")
    text = text.replace("## Out Of Scope This Release", FULL_EXTRA + "## Out Of Scope This Release")
    return text.replace("## Retired IDs", FULL_TAIL + "## Retired IDs")


class CheckerCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="product-doc-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, name: str, text: str) -> None:
        path = self.dir / "docs" / "product" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")

    def docs(self, vision: str | None = VISION, prd: str | None = PRD) -> None:
        if vision is not None:
            self.write("vision.md", vision)
        if prd is not None:
            self.write("prd.md", prd)

    def run_check(self, *extra: str) -> tuple[int, dict]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = checker.main(["--root", str(self.dir), "--format", "json", *extra])
        return code, json.loads(out.getvalue())

    def codes(self, payload: dict) -> list[str]:
        return [f["code"] for f in payload["findings"]]


class Clean(CheckerCase):
    def test_lite_documents_pass(self) -> None:
        self.docs()
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["variant"], "Lite")
        self.assertLess(payload["vision_words"], 700)

    def test_full_prd_passes(self) -> None:
        self.docs(prd=full_prd())
        code, payload = self.run_check("--strict")
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["variant"], "Full")

    def test_text_output_is_failures_plus_summary(self) -> None:
        self.docs()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            checker.main(["--root", str(self.dir)])
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("product-doc: 0 errors, 0 warnings"))

    def test_clean_documents_also_pass_trace_check(self) -> None:
        self.docs(prd=full_prd())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = trace.main(["--root", str(self.dir), "--format", "json", "--strict"])
        payload = json.loads(out.getvalue())
        self.assertEqual(code, 0, payload["findings"])
        self.assertEqual(payload["ids_defined"], 10)
        self.assertEqual(payload["ids_retired"], 1)

    def test_only_one_document(self) -> None:
        self.docs(vision=None)
        code, payload = self.run_check()
        self.assertEqual(code, 0, payload["findings"])
        self.assertFalse(payload["documents"]["vision"])


class Vision(CheckerCase):
    def test_missing_section(self) -> None:
        self.docs(vision=VISION.replace("## Feel And Mental Model", "## Look"), prd=None)
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("missing-section", self.codes(payload))

    def test_missing_metadata_and_bad_status(self) -> None:
        self.docs(vision=VISION.replace("- Owner: Sample Maker\n", "").replace("Current", "Final"), prd=None)
        _, payload = self.run_check()
        self.assertIn("missing-metadata", self.codes(payload))
        self.assertIn("bad-metadata", self.codes(payload))

    def test_word_limit(self) -> None:
        self.docs(prd=None)
        code, payload = self.run_check("--max-vision-words", "50")
        self.assertEqual(code, 1)
        self.assertIn("vision-too-long", self.codes(payload))

    def test_principle_count(self) -> None:
        two = re.sub(r"3\. \*\*Fewer.*\n", "", VISION)
        self.docs(vision=two, prd=None)
        _, payload = self.run_check()
        self.assertIn("principles-count", self.codes(payload))

    def test_principle_must_be_tradeoff(self) -> None:
        self.docs(vision=VISION.replace("Rough over exact.", "Keep it simple."), prd=None)
        code, payload = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("principle-not-tradeoff", self.codes(payload))

    def test_non_goals_required(self) -> None:
        self.docs(vision=VISION.replace("- Grocery ordering: it exists to avoid the shop run.\n", ""), prd=None)
        _, payload = self.run_check()
        self.assertIn("non-goals-missing", self.codes(payload))

    def test_outcomes_need_ids_and_no_numbers(self) -> None:
        self.docs(vision=re.sub(r"\| G-00(\d) \|", r"| \1 |", VISION), prd=None)
        _, payload = self.run_check()
        self.assertIn("outcomes-missing", self.codes(payload))
        self.docs(vision=VISION.replace("instead of ordering in", "on 5 nights a week"), prd=None)
        _, payload = self.run_check()
        self.assertIn("outcome-has-number", self.codes(payload))

    def test_proposed_text_blocks_current_status(self) -> None:
        marked = VISION.replace("against recipe apps", "(proposed — confirm) against recipe apps")
        self.docs(vision=marked, prd=None)
        _, payload = self.run_check()
        self.assertIn("unconfirmed-text", self.codes(payload))
        self.docs(vision=marked.replace("Status: Current", "Status: Draft"), prd=None)
        code, payload = self.run_check()
        self.assertEqual(code, 0, payload["findings"])

    def test_placeholders_and_markers(self) -> None:
        self.docs(vision=VISION.replace("Waste is the pain.", "<why> TODO and TBD."), prd=None)
        _, payload = self.run_check()
        self.assertEqual(self.codes(payload).count("placeholder"), 3)

    def test_comments_code_and_assumptions_are_not_placeholders(self) -> None:
        extra = "\n<!-- <guidance> TODO -->\nAssumption: `<code>` and <br> are fine.\n"
        self.docs(vision=VISION.replace("## Leaps Of Faith\n", "## Leaps Of Faith\n" + extra), prd=None)
        code, payload = self.run_check()
        self.assertEqual(code, 0, payload["findings"])

    def test_malformed_id(self) -> None:
        self.docs(vision=VISION.replace("| G-002 |", "| G-2 |"), prd=None)
        _, payload = self.run_check()
        self.assertIn("id-malformed", self.codes(payload))


class Prd(CheckerCase):
    def test_story_needs_priority_goal_and_scenario(self) -> None:
        broken = PRD.replace("### US-002 (P2)", "### US-002").replace("Goal: G-001, G-002\n", "")
        broken = broken.replace("- Given spinach is listed, when the user asks for suggestions, then three recipes appear.\n", "")
        self.docs(vision=None, prd=broken)
        code, payload = self.run_check()
        self.assertEqual(code, 1)
        for expected in ("story-no-priority", "story-without-goal", "story-no-scenario"):
            self.assertIn(expected, self.codes(payload))

    def test_requirement_shape(self) -> None:
        broken = PRD.replace("**FR-001** [US-001] ", "**FR-001** ")
        broken = broken.replace("the app shall show three", "the app shows three")
        broken = broken.replace("## Out Of Scope", "- Also handle leftovers somehow.\n\n## Out Of Scope")
        self.docs(vision=None, prd=broken)
        _, payload = self.run_check()
        codes = self.codes(payload)
        self.assertIn("requirement-unlinked", codes)
        self.assertIn("requirement-not-ears", codes)
        self.assertIn("requirement-no-id", codes)

    def test_retired_rows_are_ignored(self) -> None:
        self.docs(vision=None)
        _, payload = self.run_check()
        self.assertNotIn("FR-004", json.dumps(payload["findings"]))

    def test_full_variant_requires_full_sections(self) -> None:
        self.docs(vision=None, prd=PRD.replace("- Variant: Lite", "- Variant: Full"))
        _, payload = self.run_check()
        self.assertEqual(self.codes(payload).count("missing-section"), 6)
        self.docs(vision=None)
        _, payload = self.run_check("--full")
        self.assertEqual(self.codes(payload).count("missing-section"), 6)

    def test_lite_sections_required(self) -> None:
        self.docs(vision=None, prd=PRD.replace("## Out Of Scope This Release", "## Later"))
        _, payload = self.run_check()
        self.assertIn("missing-section", self.codes(payload))

    def test_success_criterion_needs_goal(self) -> None:
        self.docs(vision=None, prd=full_prd().replace("| SC-001 | G-002 |", "| SC-001 | US-002 |"))
        _, payload = self.run_check()
        self.assertIn("criterion-without-goal", self.codes(payload))

    def test_question_names_what_it_blocks(self) -> None:
        self.docs(vision=None, prd=PRD.replace("**Q-001** blocks FR-002:", "**Q-001**"))
        _, payload = self.run_check()
        self.assertIn("question-blocks-nothing", self.codes(payload))
        self.docs(vision=None, prd=PRD.replace("**Q-001** blocks FR-002:", "**Q-001** blocks nothing yet:"))
        _, payload = self.run_check()
        self.assertIn("question-blocks-nothing", self.codes(payload))

    def test_bad_status_and_variant(self) -> None:
        self.docs(vision=None, prd=PRD.replace("Status: Draft", "Status: Done").replace("Variant: Lite", "Variant: Huge"))
        _, payload = self.run_check()
        self.assertEqual(self.codes(payload).count("bad-metadata"), 2)


class Arguments(CheckerCase):
    def test_product_dir_must_stay_inside_root(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = checker.main(["--root", str(self.dir), "--product-dir", "../elsewhere"])
        self.assertEqual(code, 2)

    def test_no_documents_is_a_usage_error(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = checker.main(["--root", str(self.dir)])
        self.assertEqual(code, 2)

    def test_only_flag_reports_missing_document(self) -> None:
        self.docs(prd=None)
        code, payload = self.run_check("--only", "prd")
        self.assertEqual(code, 1)
        self.assertIn("missing-document", self.codes(payload))
        code, payload = self.run_check("--only", "vision")
        self.assertEqual(code, 0, payload["findings"])


class TemplatesMatchChecker(unittest.TestCase):
    """The skill's templates must use exactly the headings the checker requires, in order."""

    def headings(self, text: str) -> list[str]:
        return [m.group(1).strip() for m in re.finditer(r"^## (.+)$", text, re.M)]

    def test_vision_template_headings(self) -> None:
        text = (SKILL / "references" / "vision-template.md").read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[1]
        self.assertEqual(self.headings(body), [name for name, _ in checker.VISION_SECTIONS])

    def test_prd_template_headings(self) -> None:
        text = (SKILL / "references" / "prd-template.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```markdown\n(.*?)```", text, re.S)
        self.assertEqual(len(blocks), 2)
        lite, full = (self.headings(block) for block in blocks)
        self.assertEqual(lite, [name for name, _, full_only in checker.PRD_SECTIONS if not full_only])
        self.assertEqual(full, [name for name, _, _ in checker.PRD_SECTIONS])


if __name__ == "__main__":
    unittest.main()
