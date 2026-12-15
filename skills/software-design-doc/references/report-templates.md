# Report Templates

Reports are advisory and live outside the canonical documents. Use the real date (`date +%F`) in the filename and title. On a repeat run the same day, append a new entry headed with the current time and timezone (`date +"%H:%M:%S %Z"`); keep earlier entries and other dates.

## Gap Report

Path: `.agent-doc-skills/sdd/gaps/YYYY-MM-DD.md`. Written by `review`; never edits canonical documents.

```markdown
# SDD Gap Report - YYYY-MM-DD

## Review HH:MM:SS TIMEZONE

### Scope And Inputs

<SDD path, variant, Status, Doc Baseline Commit, Last Reviewed On; PRD and ADR
paths if present; code areas inspected; checker commands with their summary lines.>

### Findings

<Each gap with file, section, and line: missing or weak content, checker
failures, traceability gaps (uncovered P1 requirements, missing Covers: or
Decisions: lines, hand-edited coverage), inconsistent names, unsupported claims.
Separate facts from inferences. Say so when no gaps were found.>

### Code And PRD Mismatches

<Where the code disagrees with the PRD: "likely bug or PRD change request -
user decides". Write "None found" or "No code to compare" when that is the case.>

### Proposed ADRs

<For each decision that meets the ADR triggers but has no ADR: title, context in
one line, options seen, the choice the code or SDD shows, drivers (FR/NFR IDs),
and which trigger applies. Suggest the architecture-decision-record skill. Write
"None" when there are none.>

### Recommended Fixes

<Concrete fixes in priority order: the file, section, and change. Edits to the
PRD, vision, or ADRs are recommendations for their owners.>

### Coverage Summary

<What was checked, what could not be verified, and confirmation that no
canonical document was changed.>
```

## Drift Report

Path: `.agent-doc-skills/sdd/drift/YYYY-MM-DD.md`. Written by `drift-check`; never edits canonical documents. Only written when the baseline is valid.

```markdown
# SDD Drift Report - YYYY-MM-DD

## Check HH:MM:SS TIMEZONE

### Scope And Baseline

- SDD Root: <docs/sdd/>
- Variant and Status: <Lite or Full>, <Draft, Accepted, or As-built>
- Baseline Commit: <SHA from Doc Baseline Commit>
- Current Commit: <SHA from git rev-parse HEAD>
- Commits Since Baseline: <count from git rev-list --count baseline..HEAD>
- Uncommitted Changes: <none, or the paths from git status --short>
- Checked On: <YYYY-MM-DD>
- Trace Check: <summary line of check_doc_trace.py --since-baseline>

### Changed Code Areas

| Area (paths) | What changed | SDD impact | Sections affected |
| --- | --- | --- | --- |
| <paths> | <one line naming each added, removed, or changed operation, route, or store> | <architecture, component, interface, data, runtime, dependency, quality, risk, or none> | <file and section> |

### Changed PRD IDs And Suspect Sections

| ID | Change (text changed, added, retired, removed) | Suspect sections |
| --- | --- | --- |
| <FR-###> | <one line> | <file and section from the trace check> |

<Requirements added since the baseline that no section covers yet.>

### Code And PRD Mismatches

<Where the code now disagrees with the PRD: "likely bug or PRD change request -
user decides". The SDD will follow the code at sync.>

### Recommended Sections To Revisit

<Ordered list: file, section, what to change so it matches the code, and the
Covers: or Decisions: line changes.>

### Proposed ADRs

<Decisions in the changes that meet the ADR triggers: title, context, options
seen, choice, drivers, trigger. Suggest the architecture-decision-record skill.
Write "None" when there are none.>

### Suggested Next Action

<Usually: review this report, then ask for a sync. Name anything the user must
decide first (mismatches, proposed ADRs).>
```
