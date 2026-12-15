# Lite SDD Template

One file, `docs/sdd/index.md`, for small or single-service systems. It is the plan before the build and, after a sync, the description of the system as built. Keep it short enough to review in one sitting; when a section outgrows a screen, switch to the Full set instead of padding this one.

## Writing Rules

- **Document Control** is the bullet list under the title. `Status` is `Draft`, `Accepted` (the user approved the plan), or `As-built` (synced to the code). `Doc Baseline Commit` is the full SHA from `git rev-parse HEAD` when the document was written or last synced; without git, write `unavailable (no git repository)`. `Derived From` names the PRD path and its short commit (`git log -1 --format=%h -- docs/product/prd.md`) or its `Last Changed` date; omit the bullet when there is no PRD.
- **Citation lines** go directly under every section heading except Coverage: `Covers:` lists the `US-`, `FR-`, `NFR-` IDs the section realizes and `Decisions:` lists the `ADR-NNNN` records it relies on, both as bare comma-separated IDs (no backticks, which hide them from the trace check), or `none`. Cite only IDs that exist; never cite an ADR number that has no file yet.
- **No PRD**: omit the `Covers:` lines (or write `Covers: none`) and say in Overview And Scope that requirements are unknown. Keep `Decisions:` lines when the project has ADRs.
- **Architectural level**: components, responsibilities, flows, data, and contracts, not a file-by-file listing. Name code locations only in the component table's Code column (or the Full catalog's Code field), so drift checks can map changed files to sections.
- **Backticks** around paths, routes, and types (`/invoices/{id}`, `List<Invoice>`) so they are not mistaken for template placeholders.
- **Rationale** lives in ADRs. With ADRs, each decision is one bullet linking its record. Without ADRs, give the decision, the main alternative, and the reason in two or three lines; when the document is drafted from code, prefix alternatives and reasons the code and README do not state with `Assumption:`.
- **Coverage** is generated: paste the table printed by `check_doc_trace.py --coverage-table`, as the last edit of a run. Never edit it by hand.
- Mark unknowns `Assumption:` and keep invented detail out.

---

## Skeleton

~~~~markdown
# SDD: <System Name>

- Status: Draft
- Variant: Lite
- Doc Baseline Commit: <full SHA from `git rev-parse HEAD`, or "unavailable (no git repository)">
- Last Reviewed On: <YYYY-MM-DD from `date +%F`>
- Derived From: `docs/product/prd.md` @ <short commit, or the PRD's Last Changed date>

## Overview And Scope

Covers: <US-### IDs this design delivers, or none>
Decisions: none

<Two to four sentences: what the system does, for whom, and what this design covers. One line on what it deliberately leaves out.>

## Context And Constraints

Covers: <NFR-### IDs that act as constraints, or none>
Decisions: <ADR-#### IDs, or none>

- Actors: <people and systems that use it>
- External systems: <services, stores, or devices it depends on>
- Constraints: <platform, runtime, hosting, budget, compliance; cite the NFR when one exists>
- Assumption: <anything not confirmed>

## Architecture

Covers: <FR-### and NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

<Architecture style and the main reason for it, in one or two sentences.>

```mermaid
flowchart LR
  actor([Actor]) --> componentA[Component A]
  componentA --> store[(Store)]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| <Component> | <one sentence> | <components or external systems> | <paths once built, or "not built yet"> |

## Key Flows

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

### <Flow Name>

1. <Trigger and first step.>
2. <What each component does, in order, including the error path.>

## Data

Covers: <FR-### and NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| <Entity> | <fields that matter to the design> | <store> | <retention, sensitivity, ownership> |

## Interfaces

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| <name or route> | <HTTP, CLI, event, library call> | <who calls it> | <inputs, outputs, error cases> |

## Decisions And Risks

Covers: none
Decisions: <every ADR-#### the design relies on, or none>

- <Decision in one line>: <link to its ADR, or a two-line rationale when the project has no ADRs>
- Risk: <what could go wrong>. Mitigation: <what the design does about it>.

## Coverage

<Paste the table printed by `check_doc_trace.py --coverage-table`. Without a PRD, write: No PRD; requirements are unknown.>
~~~~
