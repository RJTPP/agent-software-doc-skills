# ADR Gap Report - YYYY-MM-DD

<!-- Path: .agent-doc-skills/adr/gaps/YYYY-MM-DD.md, dated with `date +%F`.
On a repeat run the same day, append a new Review entry headed with the current
time and timezone (`date +"%H:%M:%S %Z"`), plus an entry number if that time is
already used; never change earlier entries. -->

## Review HH:MM:SS TIMEZONE

### Scope and Inputs

<ADR folder, reviewed records, mode, PRD and SDD paths if present, decision and
status evidence, and checker commands with their summary lines.>

### Findings

<Each gap with file and line, facts separate from assumptions. Cover, as relevant:
- missing context, unsupported rationale or status, weak alternatives or consequences;
- missing `Drivers:` lines, dangling driver IDs (not defined in the PRD), or drivers
  that do not match the decision;
- accepted records whose body changed after acceptance, with the commit when git
  history shows it;
- SDD sections that should cite the record on their `Decisions:` line, or still cite
  a superseded one;
- checker errors: filenames, titles, metadata, section order, duplicate numbers,
  stale index rows, broken links, inconsistent supersession.
Say so when no gaps were found.>

### Recommended Fixes

<Concrete fixes in priority order: file, section, change. For a frozen record,
recommend a superseding ADR or a link repair, not a body edit. List SDD and PRD
edits as recommendations for their owners.>

### Coverage Summary

<What was checked, what could not be verified (for example no git history or no
PRD), and which canonical files changed. In review-only mode, confirm that ADR
files and the index are byte-identical.>
