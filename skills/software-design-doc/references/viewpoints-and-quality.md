# Viewpoints And Quality Scenarios

Independently written guidance loosely inspired by the concepts in IEEE 1016 (stakeholders, concerns, viewpoints, views, design elements, rationale). It is not the standard's text and claims no conformance.

## Concepts In One Line Each

- **Stakeholder**: anyone who builds, runs, uses, or pays for the system and needs the design to answer something.
- **Concern**: a question a stakeholder needs answered ("what happens when the payment provider is down?").
- **Viewpoint**: a kind of description chosen because it answers some concerns (structure, data, interaction).
- **View**: the actual content written from one viewpoint (a diagram, a table, a flow).
- **Design element**: a named part of the design with a responsibility (component, store, interface, job).
- **Rationale**: why an element or structure was chosen; in this tree it lives in ADRs.

## Choosing Views

Start from concerns, not from a list of diagrams. Pick the smallest set of views that answers every high-priority concern; mark the rest "Not applicable" with a reason. In Lite, the fixed sections already cover the common views, so the mapping stays implicit. In Full, record it in the Viewpoints And Views table of `01-context-and-concerns.md`.

| Concern is about | Viewpoint | Where it goes (Lite / Full) | Typical content |
| --- | --- | --- | --- |
| What is inside and outside the system | Context | Context And Constraints / `01` System Context | Actors, external systems, boundary |
| How it is split into parts | Composition | Architecture / `03-components.md` | Components, responsibilities, ownership |
| Which parts depend on which | Dependency | Architecture / `02` Architecture Overview | Dependency diagram, coupling rules |
| What data exists and who owns it | Information | Data / `04-data.md` | Entities, stores, retention, sensitivity |
| Contracts between parts and with others | Interface | Interfaces / `05-interfaces.md` | Routes, commands, events, error cases |
| How parts collaborate over time | Interaction | Key Flows / `02` Key Flows | Sequence steps or diagrams per flow |
| Modes and transitions | State | Key Flows / `02` Key Flows | State diagram, allowed transitions |
| Non-obvious logic | Algorithm | Key Flows / `03` component section | Steps, inputs, edge cases |
| Where it runs and how it scales | Deployment | Context And Constraints / `06-runtime-and-deployment.md` | Units, environments, scaling, configuration |
| Limits, budgets, capacity | Resource | Decisions And Risks / `07-quality-and-risks.md` | Budgets, quotas, scenarios |

## Design Element Fields

Describe each component in the Full catalog (and each row of the Lite component table, more briefly) with:

- **Responsibility**: one sentence; if it needs "and", consider two elements.
- **Inputs** and **Outputs**: requests, events, or data in and out.
- **Dependencies**: other elements, stores, external systems.
- **Interfaces**: operations it exposes, linked to the interface view.
- **Code** (as-built): where it lives, so drift checks can map changed files to sections.

## Quality-Attribute Scenarios

Use one scenario per material quality concern (performance, availability, security, privacy, accessibility, operability). A scenario is testable when every field is concrete:

| Field | Question it answers |
| --- | --- |
| Stimulus | What event arrives? |
| Environment | Under which conditions (load, failure, network)? |
| Response | What does the system do? |
| Measure | How is success verified? Cite the NFR target; do not invent numbers. |

Example (invented note-taking app): Quality: availability. Stimulus: the sync server is unreachable. Environment: the app is open with unsynced edits. Response: edits are kept locally and synced on reconnect. Measure: no edit lost in the offline test suite (NFR-002).

When the PRD gives no target, write `Measure: Assumption: <proposed check>` and raise it as a question for the PRD owner instead of inventing a number.
