---
name: architecture-decision-record
description: Records one architecture or technology decision per file as an Architecture Decision Record (ADR) under docs/adr/, with context, considered alternatives, consequences, and the PRD requirements that drove it; reviews existing ADRs and their index; and supersedes an accepted decision with a new record while leaving the old text intact. Use when someone asks for an ADR or decision record, wants to document or write down a technical choice or tradeoff that was just settled, why it was made, or what else was considered, asks to review or check existing ADRs, wants to replace, reverse, or revisit an accepted decision, asks whether a design change, technology adoption, or tradeoff deserves an ADR, or wants to record a decision a design doc proposed as an ADR stub. For product requirements, user stories, or scope use product-doc instead; for an overall design document, architecture overview, or data model use software-design-doc.
license: MIT
metadata:
  author: RJTPP
  version: 1.0.0
---

# Architecture Decision Record

Record one consequential decision per ADR: the context, the choice, the alternatives that were considered, and the consequences. ADRs explain *why*; the SDD describes *how*, and links back here.

## Ground Rules

- **Outputs.** Write only `docs/adr/NNNN-kebab-title.md`, `docs/adr/index.md`, and dated reports at `.agent-doc-skills/adr/gaps/YYYY-MM-DD.md`. Custom locations must be relative paths inside the project; reject absolute paths, `..`, and symlinks that leave the project. Never write to `.git/` or CI configuration, and never build shell commands from user-supplied paths.
- **Never edit sibling documents.** The SDD, PRD, vision, README, and code belong to other skills or to the developer. Recommend the exact edit (file, section, line) instead.
- **Ask before recording an unrequested decision.** A request to create, update, review, or supersede an ADR authorizes those outputs. Otherwise, when a discussion reaches a decision that meets the triggers below, offer to record it and wait. Loading this skill is not consent, and exploring options is not deciding.
- **Never invent** context, evidence, alternatives, reasons for rejection, drivers, or IDs. Mark unknowns; label alternatives you suggest as suggestions, not history.
- **Only the user decides status.** The statuses are `Proposed`, `Accepted`, `Rejected`, and `Superseded`. New records are `Proposed` unless the user, or supplied decision evidence, clearly says the decision was accepted or rejected. Never infer either from code.
- **The body is frozen once Accepted.** After that, only `Status`, `Superseded By`, and repairs of broken links may change. A changed decision gets a new record through `supersede`. Adding a new link is not a repair. Two exceptions: filling a gap the record itself marks as `not recorded`, with facts the user supplies and without changing the decision; and fixing a typo when the user asks for it and the meaning stays the same.
- **Real dates.** Use `date +%F` for new records and reports, and run `date +"%H:%M:%S %Z"` just before writing a report entry's heading; never estimate a time. Keep a historical record's original date.
- Follow [references/doc-tree-conventions.md](references/doc-tree-conventions.md) exactly for IDs, citation lines, statuses, and report paths.

**ADR triggers:** two or more viable options; no existing standard to follow; impact on structure, quality attributes, dependencies, or interfaces; hard to reverse; or a significant divergence from the planned design.

## Modes

| Mode | Writes |
| --- | --- |
| `draft+review` (default) | A new or updated record, the index, then a gap report |
| `draft-only` | A new or updated record and the index; no gap report unless asked |
| `review-only` | A gap report; ADR files and the index stay byte-identical |
| `supersede` | A replacement record; once it is accepted, reciprocal links, statuses, the index, and a gap report |

Resolve the mode in this order:

1. An explicit keyword: `draft+review`, `draft-only`, `review-only`, `supersede`.
2. Intent: "write an ADR", "record why we chose X", "record the stub the SDD proposed" → `draft+review`; "just the ADR, no report" → `draft-only`; "review our ADRs", "is the index current" → `review-only`; "we changed our mind about ADR 7", "replace", "reverse" → `supersede`.
3. The user is weighing an option or asking for an opinion ("we're thinking about…", "what do you think?") without asking for a record: write nothing, not even a `Proposed` record. Answer, then offer to record the decision once they make it.
4. Otherwise `draft+review`.

If no decision context or existing record is supplied or discoverable, ask for the minimum context. Otherwise proceed with stated assumptions.

## Record Contract

Use [references/adr-template.md](references/adr-template.md) for new collections. In an established collection, keep its location, numbering, and filename style unless the user asks to migrate.

- **Number.** Inspect the whole collection, including rejected and superseded records, and take one more than the highest number (start at `0001`, at least four digits). Never reuse a number or overwrite a record. If numbers conflict or the next one is unclear, ask.
- **Title and metadata.** `# ADR NNNN: Title`, then bullets: `ID` (`ADR-NNNN`), `Date`, `Status`, and, only when active, `Supersedes` / `Superseded By` links. No YAML.
- **Sections, in order:** Context, Decision, Alternatives Considered, Consequences, optional Confirmation, Related Links. Consequences cover benefits, costs and risks, and known follow-up work.
- **Confirmation (optional).** How someone can check the decision is followed: a test, a lint rule, a review step. Include it only when the user or the context supplies one.
- **Drivers.** Related Links has one `Drivers:` line with the PRD `FR-`/`NFR-` IDs the decision serves, as bare comma-separated IDs (backticks hide them from the trace check): `- Drivers: FR-004, NFR-002`. Cite only IDs defined in `docs/product/prd.md`. Without a PRD, or when no requirement drove the decision, write `- Drivers: none - <one-line reason>`.
- **Design reference.** When an SDD exists, add a `- Design:` line linking the sections the decision shapes, with heading anchors (for example the Data section of `../sdd/index.md`). It records where the design stood at the time; do not keep it current later.
- **Index.** `index.md` holds one table, `ID | Title | Status | Date | Links`, in numeric order; titles link to the records, and Links includes supersession links. Keep existing useful content.

## Draft

1. **Read** the request, the PRD (requirement IDs and quality targets), the SDD sections involved, the existing records and index, and the code the decision touches, including its callers. Search the whole code base before writing that a case is unhandled or not recorded.
2. **From an SDD stub** (in the conversation, or under proposed ADRs in an SDD report at `.agent-doc-skills/sdd/gaps/*.md` or `.agent-doc-skills/sdd/drift/*.md`, a hidden folder that searches of `docs/` miss): open it first, then use its context, options, choice, and every driver, after checking that the IDs exist in the PRD. Never write that something was not documented without opening the source. Never mention "the response" or "the hand-off" inside a record. Mark what the stub leaves out (for example why an option lost) as `not recorded` and end the reply by asking for it.
3. **Write** the record from the template and the index row.
4. **Check** (below) and fix every error.
5. For `draft+review`, review the record and write the gap report.

## Supersede

1. Identify the Accepted record being replaced. If the target is missing, ambiguous, or not Accepted, say so and ask.
2. Draft the replacement with a new number. The old record being accepted does not make the replacement accepted.
3. **Replacement still Proposed:** leave the old record exactly as it is, add no `Supersedes` line, name the intended predecessor in Related Links, add an index row, and explain what acceptance would change: the old record's `Status` and `Superseded By` line, both index rows, and every SDD section whose `Decisions:` line cites the old record (search `docs/sdd/` for its ID; the old record's `Design:` links may be incomplete). A gap report is optional here.
4. **User accepts the replacement:** set it `Accepted` and add a `- Supersedes:` link to the old record. In the old record, change only `Status` to `Superseded` and add a `- Superseded By:` link to the replacement (formats in the template); every other byte stays the same. Reuse an existing Proposed replacement instead of writing another.
5. Update both index rows. Keep earlier links in a chain; never create self-links or cycles.
6. **Check**, then write the gap report.

## Review

Cover the requested records plus the records they link to. Run the checks, then read for what they cannot see:

- Status without supporting evidence; a Decision that is really a proposal, or the reverse.
- Weak context, unsupported rationale, missing alternatives, or consequences without costs.
- Missing or dangling `Drivers:`, or drivers that do not match the Decision.
- Accepted records whose body changed after acceptance. In a git repository, read `git log -p -- docs/adr/` for body edits after the commit that set `Status: Accepted`.
- SDD sections that should cite the record: sections that describe the affected part or whose `Covers:` lists its drivers, but whose `Decisions:` line lacks the ADR ID; sections still citing a superseded record.
- A stale index or inconsistent supersession.

In `review-only`, report these; never repair them.

## Gap Report

Write `.agent-doc-skills/adr/gaps/YYYY-MM-DD.md` from [references/gap-report-template.md](references/gap-report-template.md). On a repeat run the same day, append a new Review entry with the current time and timezone; never change earlier entries. Report missing evidence as a gap instead of filling it in. Confirm this run's entry exists, then run the artifact checker.

## Checks

Script paths are relative to this skill's install directory, not the project. Invoke them as `<skill-dir>/scripts/...`, where `<skill-dir>` is the folder containing this `SKILL.md`; `--root` and the other arguments point at the project. Never use `S=<skill-dir>/scripts; python3 $S/...`: permission checks refuse the variable and the whole command is lost. Write files with the file-writing tool first, then run each checker as its own command with the full path.

```bash
python3 <skill-dir>/scripts/check_adr_structure.py --root .
python3 <skill-dir>/scripts/check_doc_trace.py --root .
python3 <skill-dir>/scripts/check_doc_artifacts.py --artifact-root .agent-doc-skills --doc-kind adr --artifact-kind gaps
```

- `check_adr_structure.py`: filenames, title and metadata, section order, the `Drivers:` line, supersession pairs, index rows, duplicate numbers, links, and leftover placeholders.
- `check_doc_trace.py`: IDs in records that the PRD does not define, and SDD sections still citing a superseded record. After a supersession, `superseded-adr-cited` warnings are expected until the SDD changes; list them as recommended edits.
- `check_doc_artifacts.py`: dated report filenames only; confirm yourself that this run wrote its entry.
- All print failures only plus one summary line; add `--format json` for machine-readable output, and `--adr-dir` or `--product-dir` for custom locations. Fix every error in files you may edit; report the rest.

## Finish And Hand Off

End with:

- Record and report paths, the resulting status, drivers, assumptions, and open questions.
- Checker summary lines.
- After acceptance or supersession, the exact SDD edits, in the reply itself and not only in the report. Name the `software-design-doc` skill as the one to apply them, then list every section whose `Decisions:` line should add `ADR-NNNN` or replace the old ID, the `Decisions And Risks` bullet to add or relink, and any text or risk that is no longer true. For a Proposed record, give the same list as what would change once it is accepted.
- Requirement problems found on the way (a driver with no measurable target, a decision that no requirement explains), as recommendations for the `product-doc` skill, if installed.

## Resources

- [references/adr-template.md](references/adr-template.md): record and index skeletons with writing rules.
- [references/gap-report-template.md](references/gap-report-template.md): gap report layout.
- [references/doc-tree-conventions.md](references/doc-tree-conventions.md): shared ID, citation, status, and safety rules.
- [scripts/check_adr_structure.py](scripts/check_adr_structure.py), [scripts/check_doc_trace.py](scripts/check_doc_trace.py), [scripts/check_doc_artifacts.py](scripts/check_doc_artifacts.py): bundled checkers.
