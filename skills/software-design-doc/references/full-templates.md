# Full SDD Templates

Nine files under `docs/sdd/` for larger systems: several deployable units or stores, several teams or user roles, external integrations, or when the user asks. The [Lite template](lite-template.md) writing rules apply to every file: Document Control only in `index.md`, `Covers:` and `Decisions:` lines directly under every `##` section except Document Map and Coverage, backticks around paths and types, rationale in ADRs, Coverage generated.

| File | Holds |
| --- | --- |
| `index.md` | Document Control, overview and scope, document map |
| `01-context-and-concerns.md` | System context, constraints, stakeholders and their concerns, viewpoint-to-view mapping |
| `02-architecture.md` | Architecture overview with diagram, key flows, decision summary |
| `03-components.md` | Design element catalog: one section per component |
| `04-data.md` | Data model, storage and lifecycle |
| `05-interfaces.md` | Interfaces the system provides and consumes |
| `06-runtime-and-deployment.md` | Deployment units and environments, operations |
| `07-quality-and-risks.md` | Quality-attribute scenarios, risks |
| `08-coverage.md` | Generated requirement coverage |

Add a numbered file (for example `09-security.md`) only for a concern that does not fit, and link it from the Document Map. When converting a Lite SDD, move each section's content into the matching file and keep its citation lines.

---

### `index.md`

~~~~markdown
# SDD: <System Name>

- Status: Draft
- Variant: Full
- Doc Baseline Commit: <full SHA from `git rev-parse HEAD`, or "unavailable (no git repository)">
- Last Reviewed On: <YYYY-MM-DD from `date +%F`>
- Derived From: `docs/product/prd.md` @ <short commit, or the PRD's Last Changed date>

## Overview And Scope

Covers: <US-### IDs this design delivers, or none>
Decisions: none

<Two to four sentences: what the system does, for whom, and what this design covers. One line on what it deliberately leaves out.>

## Document Map

1. [Context And Concerns](01-context-and-concerns.md): boundary, constraints, stakeholders, chosen views
2. [Architecture](02-architecture.md): structure, key flows, decisions
3. [Components](03-components.md): design element catalog
4. [Data](04-data.md): data model, storage and lifecycle
5. [Interfaces](05-interfaces.md): provided and consumed contracts
6. [Runtime And Deployment](06-runtime-and-deployment.md): deployment units, operations
7. [Quality And Risks](07-quality-and-risks.md): quality scenarios, risks
8. [Coverage](08-coverage.md): generated requirement coverage
~~~~

### `01-context-and-concerns.md`

~~~~markdown
# Context And Concerns

## System Context

Covers: <FR-### IDs about external actors or systems, or none>
Decisions: <ADR-#### IDs, or none>

<What is inside the system boundary and what is outside it.>

- Actors: <people and systems that use it>
- External systems: <services, stores, devices it depends on, and what flows across each boundary>

## Constraints

Covers: <NFR-### IDs that act as constraints, or none>
Decisions: <ADR-#### IDs, or none>

- <Constraint>: <its source, for example an NFR, the hosting budget, or a team skill>
- Assumption: <anything not confirmed>

## Stakeholders And Concerns

Covers: none
Decisions: none

| Stakeholder | Concern (question the design must answer) | Answered in |
| --- | --- | --- |
| <role> | <concern> | <link to the section or file> |

## Viewpoints And Views

Covers: none
Decisions: none

| Viewpoint | Concerns it answers | View |
| --- | --- | --- |
| Context | <concerns> | [System Context](#system-context) |
| Composition | <concerns> | [Components](03-components.md) |
| Information | <concerns> | [Data](04-data.md) |
| Interface | <concerns> | [Interfaces](05-interfaces.md) |
| Interaction | <concerns> | [Key Flows](02-architecture.md#key-flows) |
| Deployment | <concerns> | [Runtime And Deployment](06-runtime-and-deployment.md) |
| <one row for each of Dependency, State, Algorithm, Resource not used above> | Not applicable: <reason> | none |
~~~~

### `02-architecture.md`

~~~~markdown
# Architecture

## Architecture Overview

Covers: <FR-### and NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

<Architecture style and the main reason for it, in one or two sentences.>

```mermaid
flowchart LR
  actor([Actor]) --> componentA[Component A]
  componentA --> componentB[Component B]
  componentB --> store[(Store)]
```

## Key Flows

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

### <Flow Name>

```mermaid
sequenceDiagram
  Actor->>Component A: request
  Component A->>Store: read or write
  Component A-->>Actor: response
```

<One line on the error path.>

## Decisions

Covers: none
Decisions: <every ADR-#### the design relies on, or none>

- <Decision in one line>: <link to its ADR, or a two-line rationale when the project has no ADRs>
~~~~

### `03-components.md`

~~~~markdown
# Components

## <Component Name>

Covers: <FR-### and NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

- Responsibility: <one sentence>
- Inputs: <requests, events, or data it receives>
- Outputs: <responses, events, or data it produces>
- Dependencies: <components, stores, external systems>
- Interfaces: <operations it exposes, linked to the Interfaces file>
- Code: <paths once built, or "not built yet">
~~~~

### `04-data.md`

~~~~markdown
# Data

## Data Model

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Entity | Key fields | Owner component | Notes |
| --- | --- | --- | --- |
| <Entity> | <fields that matter to the design> | <component> | <invariants, sensitivity> |

## Storage And Lifecycle

Covers: <NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

- Stores: <each store, what it holds, and why it was chosen>
- Lifecycle: <creation, retention, deletion, backups, migrations>
~~~~

### `05-interfaces.md`

~~~~markdown
# Interfaces

## Provided Interfaces

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| <name or route> | <HTTP, CLI, event, library call> | <who calls it> | <inputs, outputs, error cases> |

## Consumed Interfaces

Covers: <FR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Interface | Provider | Used for | Failure handling |
| --- | --- | --- | --- |
| <name> | <external system> | <purpose> | <timeouts, retries, fallbacks> |
~~~~

### `06-runtime-and-deployment.md`

~~~~markdown
# Runtime And Deployment

## Deployment

Covers: <NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Unit | Runs | Environment | Scaling |
| --- | --- | --- | --- |
| <process, container, function, job> | <components it hosts> | <where it runs> | <how it scales> |

## Operations

Covers: <NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

- Configuration: <what is configurable and where it lives>
- Observability: <logs, metrics, alerts>
- Failure handling: <what happens when each dependency is down>
~~~~

### `07-quality-and-risks.md`

~~~~markdown
# Quality And Risks

## Quality Scenarios

Covers: <NFR-### IDs, or none>
Decisions: <ADR-#### IDs, or none>

| Quality | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| <quality attribute> | <event> | <conditions> | <what the system does> | <how to verify it, citing the NFR target> |

## Risks

Covers: none
Decisions: <ADR-#### IDs, or none>

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| <risk> | <low, medium, high> | <low, medium, high> | <what the design does about it> |
~~~~

### `08-coverage.md`

~~~~markdown
# Requirement Coverage

## Coverage

<Paste the table printed by `check_doc_trace.py --coverage-table`. Without a PRD, write: No PRD; requirements are unknown.>
~~~~
