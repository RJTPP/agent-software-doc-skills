# PRD Template

The PRD is the behaviour contract for one release: what it must do, how success shows, and what it will not do. It cites the vision by `G-###` and never restates it. Anything the implementation could change without changing externally visible behaviour belongs in the SDD, not here.

## Variants

| Variant | Use when | Sections |
| --- | --- | --- |
| Lite (default) | Small or low-risk scope; a first release | Goals Served, User Stories, Functional Requirements, Out Of Scope This Release, Assumptions And Open Questions, Retired IDs |
| Full | The user asks, or the scope is large or risky (money, privacy, data loss, several user roles, external integrations) | Lite plus Non-Functional Requirements, Key Entities, Success Criteria, Technical Questions For Design, Clarifications, Definition Of Done |

Full sections slot into the order shown in the Full skeleton below. Set `Variant:` to match; `check_product_doc.py` keys on it.

## Writing Rules

- **IDs**: `US-`, `FR-`, `NFR-`, `SC-`, `Q-` plus at least three digits. Allocate one higher than the highest ID ever used for that prefix, including retired ones. Never renumber or reuse. To remove an item, move its ID to Retired IDs with a successor and reason.
- **Definitions vs citations**: a heading, list item, or table row that *starts* with an ID defines it. Never start a row or bullet in another section (scope, technical questions, clarifications) with an ID; put the ID later in the line.
- **Stories**: one format per PRD. Job stories ("When <situation>, I want to <motivation>, so I can <outcome>") suit single-persona products; user stories ("As a <role>, I want <capability>, so that <benefit>") suit products with distinct roles. Each story has a priority (P1 is a demoable slice on its own; P2 and P3 follow), a `Goal:` line directly under the heading, and Given/When/Then scenarios whose Then is observable output.
- **Requirements (EARS-style)**: one sentence, one trigger, one ID, cited story or goal in brackets. Clause order: precondition, trigger, system, response. Patterns:
  - Ubiquitous: `The <system> shall <response>.`
  - Event: `When <trigger>, the <system> shall <response>.`
  - State: `While <state>, the <system> shall <response>.`
  - Optional: `Where <feature is present>, the <system> shall <response>.`
  - Unwanted behaviour: `If <unwanted condition>, then the <system> shall <response>.` Include these for errors, empty input, offline, and limits so error handling is not left to guesswork.
- **Unknowns**: mark as `Assumption:` or open questions. Each question names the IDs it blocks so nobody builds them yet. Never guess an answer into a requirement.
- **Over-specification**: no technology, schema, screen layout, or library choices, except a limit the developer stated (`Constraint: ...`). A small change should yield a few stories, not dozens.

---

## Lite Skeleton

```markdown
# PRD: <Product Name> — <release name>

- Status: Draft
- Variant: Lite
- Derived From: `docs/product/vision.md` @ <commit hash, or the vision's Last Changed date if uncommitted>
- Last Changed: <YYYY-MM-DD from `date +%F`>

## Goals Served

<At most two sentences: what this release is for. Do not restate the vision.>

| Focus | Goal | Served by |
| --- | --- | --- |
| <short name> | G-001 | US-001, US-002 |
| <short name> | G-002 | US-003 |

## User Stories

### US-001 (P1) <Title>

Goal: G-001

When <situation>, I want to <motivation>, so I can <outcome>.

- Given <starting context>, when <action>, then <observable outcome>.
- Given <starting context>, when <action>, then <observable outcome>.

### US-002 (P2) <Title>

Goal: G-001

<Story sentence.>

- Given <context>, when <action>, then <observable outcome>.

## Functional Requirements

- **FR-001** [US-001] When <trigger>, the <system> shall <response>.
- **FR-002** [US-001] If <unwanted condition>, then the <system> shall <response>.
- **FR-003** [US-002] While <state>, the <system> shall <response>.

## Out Of Scope This Release

Permanent non-goals live in the vision (Non-Goals And Appetite) and are not repeated here.

- <Deferred capability>: <why not now; which later release, if known>.

## Assumptions And Open Questions

- Assumption: <a falsifiable default chosen where the vision or user was silent>.
- **Q-001** blocks FR-003: <question> (Owner: <who decides>)

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
```

Leave the Retired IDs table with only its header until an ID retires. When retiring, add a row such as `| FR-004 | FR-007 | Split into upload and retry |` and remove the item from its section.

---

## Full Skeleton

Same metadata with `- Variant: Full`. Sections in order; those not in Lite carry a `<!-- Full only -->` comment.

```markdown
## Goals Served
## User Stories
## Functional Requirements

## Non-Functional Requirements

<!-- Full only -->

- **NFR-001** [G-002] The <system> shall <measurable quality constraint the agent cannot infer: platform, performance, privacy, accessibility>.

## Key Entities

<!-- Full only -->

- **<Entity>**: <what it is and how it relates to other entities; no schema or technology>.

## Success Criteria

<!-- Full only -->

| ID | Goal | Signal | Metric | Baseline | Target |
| --- | --- | --- | --- | --- | --- |
| SC-001 | G-001 | <behaviour that shows the goal> | <ratio or per-user measure> | <today, or unknown> | <target; leading or lagging> |

<!-- A coding agent cannot verify most metrics, but it can build the events that
feed them: add an FR for each instrumentation need. -->

## Out Of Scope This Release
## Assumptions And Open Questions

## Technical Questions For Design

<!-- Full only -->

- <Question for the SDD or an ADR, not answered here> (relates to FR-002).

## Clarifications

<!-- Full only -->

### Session <YYYY-MM-DD>

- Q: <question asked> → A: <developer's answer> (affects FR-002).

<!-- If none were asked: "- No questions asked; answers came from the vision and the request." -->

## Definition Of Done

<!-- Full only -->

- Every P1 requirement is implemented, and (recommended) at least one test names its ID, for example `test_fr_001_<behaviour>`.
- Every P1 story's scenarios pass.
- No open question blocks a P1 requirement.

## Retired IDs
```

Delete the `<!-- Full only -->` comments when filling. If no clarification questions were asked, the session holds one line saying so.
