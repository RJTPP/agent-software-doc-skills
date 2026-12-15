---
name: software-design-doc
description: Writes and maintains a Software Design Description (SDD) under docs/sdd/, loosely inspired by IEEE 1016, that is the design plan before the build and describes the system as built afterwards. Drafts it from a PRD or reverse-engineers it from existing code, cites PRD requirement IDs and ADRs in each section, reviews it for gaps, checks whether it has drifted from the code or the PRD since its baseline commit, and syncs it to as-built after changes. Use when someone asks for a design doc, SDD, technical spec, or architecture document, or wants to plan how a PRD will be built, even without naming an SDD; wants the architecture of existing code written down; asks to review a design doc; asks whether the design doc is out of date or what changed since it was written; or wants it updated after the code changed. For product intent, user stories, or requirements use product-doc instead; for recording a single decision and its rationale use architecture-decision-record.
license: MIT
metadata:
  author: RJTPP
  version: 1.0.0
---

# Software Design Doc

Write the SDD that says how the system is built: a plan that cites the PRD before the build, and a description that follows the code after it. Rationale lives in ADRs; the SDD links to them.

## Ground Rules

- **Outputs.** Write only `docs/sdd/` (Lite `index.md`, or the Full set) and dated reports at `.agent-doc-skills/sdd/gaps/YYYY-MM-DD.md` or `.agent-doc-skills/sdd/drift/YYYY-MM-DD.md`. Custom locations must be relative paths inside the project; reject absolute paths and `..`, never write to `.git/` or CI configuration, and never build shell commands from user-supplied paths.
- **Never edit sibling documents.** The vision, PRD, ADRs, README, and code belong to other skills or to the developer. Recommend the exact edit (file, section, line) instead. Never write ADR files and never cite an ADR number that has no file; propose ADR stubs in the response or report.
- **The SDD follows the code; the PRD is the contract.** When code and PRD disagree, describe what the code does and report the mismatch as "likely bug or PRD change request — user decides".
- **Never invent** requirements, components, metrics, decisions, or alternatives. Mark unknowns `Assumption:`.
- **Real values.** Dates from `date +%F`, and report entry times from `date +"%H:%M:%S %Z"` run just before writing them. `Doc Baseline Commit` from `git rev-parse HEAD`; without git, write `unavailable (no git repository)`, never a made-up SHA.
- **Status** runs `Draft` → `Accepted` (only when the user accepts the plan) → `As-built` (set by `sync`, or when the user confirms a from-code draft matches the code). Never infer acceptance.
- **Original wording.** IEEE 1016 is a conceptual inspiration only; follow [references/copyright-safety.md](references/copyright-safety.md).
- Follow [references/doc-tree-conventions.md](references/doc-tree-conventions.md) exactly for IDs, citation lines, statuses, and report paths.

## Modes

| Mode | Input contract | Writes |
| --- | --- | --- |
| `draft` (default) | A PRD, existing code, or a design description from the user | `docs/sdd/`, created or updated in place |
| `review` | An existing SDD | Gap report; canonical documents untouched |
| `drift-check` | An existing SDD whose `Doc Baseline Commit` is a commit reachable from `HEAD` | Drift report; canonical documents untouched |
| `sync` | The `drift-check` contract, and no uncommitted code changes | `docs/sdd/` updated to as-built |

Resolve the mode in this order:

1. An explicit keyword: `draft`, `review`, `drift-check`, `sync`.
2. Intent: write, plan, or document the design → `draft`; review, assess, find gaps → `review`; is it out of date, has it drifted, what changed since → `drift-check`; update it after code changes, bring it to as-built, apply the drift report → `sync`. Planning a change that is not built yet is `draft`; describing code that already changed is `sync`.
3. Otherwise `draft`.

**Interaction.** Proceed with stated assumptions by default: name the mode, the variant, and any assumptions in one or two lines, then do the work. Ask first only when the user asks you to confirm first, or when the chosen mode's input contract is unmet; then ask for the minimum missing input and write nothing.

## Variants

- **Lite** (default for small or single-service systems): one file, `docs/sdd/index.md`. Template: [references/lite-template.md](references/lite-template.md).
- **Full** (when asked, or when the system has several deployable units or stores, several user roles or teams, or external integrations that need their own contracts): `index.md` plus `01-context-and-concerns.md` to `08-coverage.md`. Templates: [references/full-templates.md](references/full-templates.md).

Say which variant you chose and why in one line. Set the `Variant:` bullet to match.

Every design section (every `##` except Document Map and Coverage) starts with a `Covers:` line (bare `US-`, `FR-`, `NFR-` IDs, or `none`) and a `Decisions:` line (`ADR-NNNN` IDs, or `none`) when the project has a PRD or ADRs. Without a PRD, omit `Covers:` lines and say in Overview And Scope that requirements are unknown.

## Draft

1. **Read** the PRD and vision (requirement IDs, priorities, NFR targets, technical questions), existing ADRs, any existing SDD, the README (even when nothing is built yet; its stack and constraints are design input), and the code: manifests, entry points, modules, routes, schemas, configuration, tests. From code, describe what exists, not what should exist.
2. **Find concerns.** List who needs answers from the design and what they need; choose views with [references/viewpoints-and-quality.md](references/viewpoints-and-quality.md). In Full, record them in `01-context-and-concerns.md`.
3. **Write** from the template. `Covers:` lists the requirements a section realizes (planned, or implemented when drafting from code). Every P1 requirement should be covered by some section; list any you cannot place as open questions. Do not decide a PRD open question (`Q-`) in the design: design around it, mark the affected part `Assumption:`, and name the question.
4. **Decisions.** With ADRs, each decision is one line linking its ADR and cited on the `Decisions:` lines. Without ADRs, write the decision, the main alternative, and the reason in two or three lines; when drafting from code, prefix any alternative or reason that the code and README do not state with `Assumption:`. A choice that meets the ADR triggers in the conventions and has no ADR gets a proposed ADR stub in your response.
5. **Document Control.** New SDD: `Status: Draft`, `Doc Baseline Commit` from `HEAD`, `Last Reviewed On` today, `Derived From` naming the PRD and `git log -1 --format=%h -- docs/product/prd.md` (or its `Last Changed` date). Drafted from code: keep `Draft` and ask the user to confirm the description matches; set `As-built` only after they do. An SDD in an older layout (for example numbered section files from a previous version of this skill): move its still-correct content into the Lite or Full shape and delete the old files, rather than keeping both. Updating an existing SDD: keep the baseline (only `sync` moves it), update `Last Reviewed On`, mark design for unbuilt work `Planned:`, and set `Status: Draft` if the user must re-accept the change.
6. **Coverage last.** Run the trace check with `--coverage-table` and paste the table into the Coverage section; never edit it by hand.
7. **Check** (below) and fix every error.

## Review

Never edits canonical documents.

1. Read the SDD, PRD, ADRs, and, when present, the code behind the components and interfaces it names.
2. Run the structure check, the trace check with `--coverage-table`, and compare that table with the SDD's Coverage section.
3. Work through [references/review-checklist.md](references/review-checklist.md).
4. Write the gap report from [references/report-templates.md](references/report-templates.md). On a repeat run the same day, append a new entry; keep earlier ones.
5. Confirm this run's entry exists, then run the artifact checker with `--artifact-kind gaps`.

## Drift-Check

Never edits canonical documents. Scope is what changed since the baseline, not a fresh audit of the whole repository.

1. **Validate the baseline.** Read `Doc Baseline Commit` from `docs/sdd/index.md`, then run `git rev-parse --verify "<sha>^{commit}"` and `git merge-base --is-ancestor <sha> HEAD`. If the value is missing, `unavailable`, unknown, or not an ancestor of `HEAD`, stop, write nothing, and ask the user to choose: a commit they name, the last commit that touched `docs/sdd/` (show it as a candidate; they confirm), or the current `HEAD` as a fresh baseline with no comparison. Never guess from dates or nearby commits.
2. **Collect changes.** `git log --oneline <sha>..HEAD`; `git diff --stat <sha>..HEAD -- . ':(exclude)docs/sdd' ':(exclude).agent-doc-skills'` for code; `git diff <sha>..HEAD -- docs/product/` for product documents; `git status --short` for uncommitted work, reported separately. Read targeted diffs of changed files and only the neighbouring code needed to understand them.
3. **Find suspect sections.** Run the trace check with `--since-baseline`: it marks every section whose `Covers:` cites a requirement whose definition changed since the baseline. It only sees edits to a requirement's own line, so also read the `docs/product/` diff for changed stories, scenarios, or tables, and note requirements added since then that no section covers.
4. **Map and classify.** For each changed code area, name its SDD impact (architecture, component, interface, data, runtime, dependency, quality, risk, or none) and the sections to revisit, using component names and `Code:` paths. Record code and PRD mismatches, each quoting the words of the requirement the code breaks, and list behaviour no requirement mentions separately. Record decisions that meet the ADR triggers.
5. **Write** the drift report from [references/report-templates.md](references/report-templates.md), then run the artifact checker with `--artifact-kind drift`.

## Sync

Runs after the user has reviewed a drift report or asks to bring the SDD up to date; that request is the go-ahead.

1. **Start from the drift report** for the current baseline. If there is none, run drift-check steps 1 to 5 first. If there are uncommitted code changes, ask whether to commit them first.
2. **Edit affected sections to match the code**: components, flows, data, interfaces, diagrams, and their `Covers:` and `Decisions:` lines. Add requirements the code now realizes; remove ones it no longer realizes, or contradicts even in part, so the coverage table shows them missing. Before removing one, quote the words of the requirement that the code breaks; behaviour the requirement does not mention is not a contradiction, so keep the ID and report that behaviour as missing from the PRD. Remove `Planned:` marks for work that is now built.
3. **Do not resolve mismatches in the SDD.** The SDD describes the code; list each code and PRD mismatch in the response as a likely bug or PRD change request for the user, and make sure the drift report has it too. Never mention "the response" or "the hand-off" inside a document; link the report or leave the pointer out. Never edit the PRD, vision, or ADRs.
4. **New decisions.** For a change that meets the ADR triggers, write the one-line decision with `(ADR proposed)` and a short inline reason, keep it off the `Decisions:` lines until the ADR exists, and propose the stub in the response with every field listed under Finish And Hand Off.
5. **Document Control.** `Status: As-built`; `Doc Baseline Commit` set to the current `git rev-parse HEAD`; `Last Reviewed On` today; `Derived From` updated to the PRD's current commit.
6. **Coverage last**, then check. The trace check with `--since-baseline` should now report no suspect sections.

## Checks

Script paths are relative to this skill's install directory, not the project. Invoke them as `<skill-dir>/scripts/...`, where `<skill-dir>` is the folder containing this `SKILL.md`; `--root` and the other arguments point at the project. Never use `S=<skill-dir>/scripts; python3 $S/...`: permission checks refuse the variable and the whole command is lost. Write files with the file-writing tool first, then run each checker as its own command with the full path.

```bash
python3 <skill-dir>/scripts/check_sdd_structure.py --root .
python3 <skill-dir>/scripts/check_doc_trace.py --root .
python3 <skill-dir>/scripts/check_doc_trace.py --root . --coverage-table
python3 <skill-dir>/scripts/check_doc_trace.py --root . --since-baseline
python3 <skill-dir>/scripts/check_doc_artifacts.py --artifact-root .agent-doc-skills --doc-kind sdd --artifact-kind gaps
```

- `check_sdd_structure.py`: Lite or Full shape (from the `Variant:` bullet, numbered files, or `--variant`), required files and headings, Document Control bullets, an architecture diagram, `Covers:` and `Decisions:` lines when a PRD or ADRs exist, a generated and current coverage table, links, and leftover placeholders.
- `check_doc_trace.py`: dangling or retired IDs, uncovered P1 requirements, superseded ADRs still cited; `--coverage-table` prints the Coverage table; `--since-baseline` marks suspect sections.
- `check_doc_artifacts.py`: dated report filenames under the artifact root (`--artifact-kind drift` for drift reports). It does not prove this run wrote a report; confirm that yourself.
- All print failures only plus one summary line; add `--format json` for machine-readable output. Pass `--sdd-dir`, `--product-dir`, or `--adr-dir` for custom locations. Fix every error before finishing `draft` and `sync`; report remaining warnings with a reason.

## Finish And Hand Off

End with:

- Paths written, the mode, variant, `Status`, and baseline, plus the assumptions you made.
- Checker summary lines.
- Proposed ADR stubs, one per decision: title, context in one line, options seen, the choice, drivers (`FR-`/`NFR-` IDs), and the trigger it meets. Suggest recording them with the `architecture-decision-record` skill, if installed.
- PRD issues as recommendations for the `product-doc` skill, if installed: code and PRD mismatches, missing NFR targets, requirements that cannot be designed as written, P1 requirements nothing covers.
- The next step: after `draft`, review the plan and accept it before building, then ask for a sync once the build is done; after `drift-check`, review the report and ask for a sync; after `sync`, commit the SDD so its baseline and content land together.

## Resources

- [references/lite-template.md](references/lite-template.md) and [references/full-templates.md](references/full-templates.md): document skeletons and writing rules.
- [references/viewpoints-and-quality.md](references/viewpoints-and-quality.md): concerns, views, design element fields, quality-attribute scenarios.
- [references/review-checklist.md](references/review-checklist.md): completeness questions for `review`.
- [references/report-templates.md](references/report-templates.md): gap and drift report layouts.
- [references/copyright-safety.md](references/copyright-safety.md): standards wording rules.
- [references/doc-tree-conventions.md](references/doc-tree-conventions.md): shared ID, citation, status, and safety rules.
- [scripts/check_sdd_structure.py](scripts/check_sdd_structure.py), [scripts/check_doc_trace.py](scripts/check_doc_trace.py), [scripts/check_doc_artifacts.py](scripts/check_doc_artifacts.py): bundled checkers.
