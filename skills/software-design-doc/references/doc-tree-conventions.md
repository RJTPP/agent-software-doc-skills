# Documentation Tree Conventions

Shared rules for the `product-doc`, `software-design-doc`, and `architecture-decision-record` skills. Every skill ships an identical copy of this file; follow it exactly so documents written by different skills link cleanly. When a skill's own instructions are more specific, they win for that skill's documents.

## The Tree

| Document | Skill | Default path | Owns | Kind of truth |
| --- | --- | --- | --- | --- |
| Vision | `product-doc` | `docs/product/vision.md` | Why, for whom, feel, principles, non-goals, outcomes | Intent; stable, rarely changed |
| PRD | `product-doc` | `docs/product/prd.md` | What this release must do and how success is measured | Contract; IDs never change meaning |
| SDD | `software-design-doc` | `docs/sdd/` | How the system is built | Descriptive; follows the code |
| ADRs | `architecture-decision-record` | `docs/adr/NNNN-title.md` | Why one decision was made | Historical; never rewritten |

Lifecycle: vision -> PRD -> SDD (plan) -> build, recording ADRs as decisions happen -> SDD synced to as-built. For existing code without docs the order can run backwards (SDD from code, ADRs for past decisions, then vision and PRD).

One fact lives in one document. Downstream documents cite upstream IDs instead of restating them.

## IDs

| Prefix | Meaning | Defined in |
| --- | --- | --- |
| `G-001` | Goal / outcome | Vision |
| `US-001` | User or job story | PRD |
| `FR-001` | Functional requirement | PRD |
| `NFR-001` | Non-functional requirement | PRD |
| `SC-001` | Success criterion | PRD |
| `Q-001` | Open question | PRD |
| `ADR-0001` | Architecture decision | ADR file `0001-*.md` |

- Format: prefix, hyphen, at least three digits (`FR-007`); ADRs use four (`ADR-0007`).
- Append-only: allocate one higher than the highest ID ever used for that prefix, including retired ones. Never renumber, never reuse.
- To remove or replace an item, move it to the owner document's `Retired IDs` table with its successor and reason. Retired IDs stay resolvable.
- An ID is **defined** only in its owner document, at the start of a heading (`### US-001 (P1) Title`), a list item (`- **FR-001** ...`), or the first cell of a table row (`| G-001 | ... |`). Any other mention is a **citation**.

## Citations Point Upstream

Downstream documents cite upstream ones; upstream documents never list their children. Reverse views (for example "which SDD sections cover FR-007") are generated, not written by hand.

| Where | Line | Example |
| --- | --- | --- |
| PRD story | `Goal:` under the story heading | `Goal: G-001, G-003` |
| PRD requirement | Story or goal IDs in brackets after the ID | `- **FR-004** [US-002] When ..., the app shall ...` |
| PRD success criterion | Goal ID in the second table cell | `\| SC-001 \| G-001 \| ... \|` |
| PRD open question | IDs it blocks | `- **Q-002** blocks FR-006: ...` |
| SDD section | `Covers:` and `Decisions:` lines directly under a heading | `Covers: FR-001, FR-004, NFR-002` / `Decisions: ADR-0003` |
| ADR | `Drivers:` line in Related Links | `Drivers: FR-004, NFR-002` |

Use `Covers: none` or `Decisions: none` when a section deliberately has none. Cite IDs exactly; never invent an ID that is not defined.

## Status And Metadata

Generated documents use no YAML frontmatter. Metadata is a short bullet list near the top (`- Status: Draft`).

| Document | Statuses | Key metadata |
| --- | --- | --- |
| Vision | `Draft`, `Current` | `Owner`, `Last Changed` |
| PRD | `Draft`, `Accepted` | `Derived From` (vision path @ commit or date), `Last Changed` |
| SDD | `Draft`, `Accepted`, `As-built` | `Doc Baseline Commit`, `Last Reviewed On` (in `index.md`) |
| ADR | `Proposed`, `Accepted`, `Rejected`, `Superseded` | `ID`, `Date`, `Supersedes`, `Superseded By` |

- Only the user accepts a document or decision. Do not infer acceptance from implementation.
- An Accepted ADR body is frozen: later changes touch only `Status`, `Superseded By`, and broken links. A changed decision gets a new ADR.
- Use the real current date from the environment (`date +%F`), never a remembered one.

## Sibling Documents

- Each skill writes only its own documents. When another document should change, recommend the exact edit (file, section, line) in the final response or report; edit it only if the user separately asks.
- Refer to sibling skills by name and purpose ("the `software-design-doc` skill, if installed"), not by slash or `$` syntax.
- Hand off at the end: `product-doc` suggests the SDD next; `software-design-doc` proposes ADR stubs for decisions that meet the ADR triggers; `architecture-decision-record` lists SDD sections whose `Decisions:` lines should change.

ADR triggers: two or more viable options, no existing standard to follow, impact on structure, quality attributes, dependencies, or interfaces, hard to reverse, or a significant divergence from the planned design.

## Drift And Trace Checks

- The SDD's `Doc Baseline Commit` is the shared baseline. Drift checks compare `<baseline>..HEAD` for code **and** `docs/product/`; SDD sections citing a requirement whose text changed are **suspect** until reviewed. After a reviewed sync, the baseline moves to the current `HEAD`.
- Drift resolves differently per document: vision and PRD are authoritative (code that disagrees is a bug or a PRD change request, decided by the user); the SDD follows the code; ADRs are superseded, never edited.
- `check_doc_trace.py` (bundled with each skill) runs the deterministic checks: duplicate or misplaced IDs, dangling citations, stories without goals, P1 requirements no SDD section covers, citations of retired IDs or superseded ADRs, suspect sections since a baseline, and optionally P1 requirements with no test naming their ID. It prints failures only.
- Naming the requirement ID in a test name or docstring (for example `test_fr_004_rejects_empty_upload`) is recommended, not required.

## Shared Safety Rules

- Write only inside the project; reject absolute paths and `..`. Never write to `.git/` or CI configuration.
- Never invent users, metrics, competitors, decisions, or alternatives. Mark unknowns as assumptions or open questions.
- Dated review and drift reports go under `.agent-doc-skills/<product|sdd|adr>/<gaps|drift>/YYYY-MM-DD.md`, separate from canonical documents.
- Standards (IEEE and others) are conceptual references only: use original wording and never reproduce protected text.
- Always-on context: `product-doc` may offer, with consent, a 3-5 line pointer in the project's `AGENTS.md`. Never import full documents into always-on files.
