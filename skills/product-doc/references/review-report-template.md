# Product Review Report - YYYY-MM-DD

<!-- Path: .agent-doc-skills/product/gaps/YYYY-MM-DD.md (real date from `date +%F`).
Append a complete Review entry for each run on this date; preserve earlier entries.
Review mode never edits the vision, PRD, SDD, or ADRs. -->

## Review HH:MM:SS TIMEZONE

### Scope and Inputs

<Documents read (vision and PRD paths with Status and Last Changed; SDD and ADR
paths if present; code areas inspected), the PRD's Derived From value, and the
checker commands run with their summary lines.>

### Findings

<Structural and quality findings: checker failures, anti-pattern checklist hits,
principle-test failures, unconfirmed "(proposed — confirm)" text, unmarked
assumptions. Distinguish facts from inferences. State when no gaps were found.>

### Vision And PRD Conflicts

<Each case where the PRD contradicts its vision: a requirement that serves a
non-goal, violates a principle, or targets the "not for whom" audience; a story
citing a goal that no longer exists or changed since Derived From; vision outcomes
no story serves. Cite both sides by ID and section, e.g. "FR-006 (prd.md:41)
conflicts with the non-goal 'Grocery ordering' (vision.md, Non-Goals And Appetite)".
The user decides which side changes.>

### PRD And Code Or SDD Gaps

<P1 requirements with no evident implementation, or code behaviour the PRD does
not describe; P1 requirements no SDD section covers; trace-check findings
(dangling IDs, stories without goals, retired IDs still cited); requirements with
no test naming their ID when tests were scanned. For each, say whether it looks
like a code bug or a PRD change request; do not decide for the user.>

### Recommended Fixes

<Concrete fixes in priority order. For product documents: the exact edit (file,
section, ID) for the user to approve. For sibling documents (SDD, ADRs): the
recommended edit and the skill that owns it; do not make it.>

### Coverage Summary

<What was checked, what could not be verified (for example, no tests or no SDD),
and confirmation that no canonical document was changed by this review.>
