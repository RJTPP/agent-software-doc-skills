# ADR Template

One decision per file, `docs/adr/NNNN-kebab-title.md`, plus one row in `docs/adr/index.md`. Aim for one page: link to the PRD and SDD instead of restating them.

## Writing Rules

- **Metadata** is the bullet list under the title; no YAML. `Status` is `Proposed`, `Accepted`, `Rejected`, or `Superseded`. Add `Supersedes` or `Superseded By` only when the replacement is accepted, as links to the other record.
- **Context** states the problem, constraints, and evidence. Mark what is unknown.
- **Decision** names the choice and its scope in active voice ("Use...", "Store..."), then why it fits the context.
- **Alternatives Considered** lists options that were really weighed, each with the reason it lost. If none were documented, say so; label options you suggest during review as suggestions.
- **Consequences** covers benefits, costs and risks, and follow-up work.
- **Confirmation** is optional: how someone can check the decision is followed (a test, a lint rule, a review step). Delete the section unless the user or the context supplies one.
- **Drivers** cites the PRD requirements behind the decision as bare comma-separated IDs, without backticks: `- Drivers: FR-004, NFR-002`. Cite only IDs the PRD defines. Without a PRD, or when no requirement drove it: `- Drivers: none - <reason>`.
- **Design** links the SDD sections the decision shapes, with heading anchors. It is a point-in-time reference; leave it out when there is no SDD, and do not update it later.
- Once the status is `Accepted`, the body is frozen: only `Status`, `Superseded By`, and broken-link repairs may change.

---

## Record Skeleton

~~~~markdown
# ADR NNNN: <Decision Title>

- ID: ADR-NNNN
- Date: <YYYY-MM-DD from `date +%F`>
- Status: Proposed
<!-- After an accepted supersession only, add one of:
- Supersedes: [ADR-0007](0007-old-title.md)
- Superseded By: [ADR-0009](0009-new-title.md)
-->

## Context

<The problem, constraints, and evidence that call for a decision. Mark unknowns.>

## Decision

<The choice, its scope, and why it fits the context.>

## Alternatives Considered

- <Option>: <why it was not chosen>.

## Consequences

- <Benefit the decision brings.>
- <Cost or risk it accepts, and any follow-up work.>

<!-- Optional. Delete unless the user or the context supplies a check. -->
## Confirmation

<How to check the decision is followed: a test, a lint rule, or a review step.>

## Related Links

- Drivers: <FR-### and NFR-### IDs from the PRD, or "none - reason">
- Design: <links to the SDD sections this shapes, for example [Data](../sdd/index.md#data); delete without an SDD>
- <Related ADRs or sources, when they exist>
~~~~

## Index Skeleton

`docs/adr/index.md` holds one row per record, in numeric order. `Links` holds supersession links and other useful pointers, or stays empty.

~~~~markdown
# Architecture Decision Records

| ID | Title | Status | Date | Links |
| --- | --- | --- | --- | --- |
| ADR-0001 | [<Decision Title>](0001-kebab-title.md) | Proposed | <YYYY-MM-DD> | |
~~~~
