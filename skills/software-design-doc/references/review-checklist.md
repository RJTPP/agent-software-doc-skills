# Review Checklist

Used by `review` mode. Run the checkers first, then work through these questions; record each failure as a finding with its file, section, and line. Allow justified simplification for small systems: a short section that is clearly sufficient is not a gap.

## Structure And Control

- Lite or Full shape matches the system's size; a Lite file that has outgrown a screen per section should become Full.
- Document Control: valid `Status`; a real `Doc Baseline Commit` (or an explicit unavailable note); a real `Last Reviewed On` date; `Derived From` names the PRD when one exists.
- `Status` matches reality: `As-built` only after a sync against the code; `Accepted` only when the user accepted it.
- No leftover template placeholders, `TODO`, or invented detail presented as fact.

## Traceability

- Every design section has `Covers:` and `Decisions:` lines when a PRD or ADRs exist; IDs are bare and exist.
- Every P1 requirement is covered by at least one section; uncovered P2 and P3 requirements are listed.
- Coverage matches a fresh `check_doc_trace.py --coverage-table` run (it is never hand-edited).
- No section cites a retired requirement or a superseded ADR.
- Trace the PRD's acceptance examples through the code or design before claiming one passes; cite the exact lines you checked.
- Sections without a PRD say requirements are unknown instead of inventing them.

## Design Content

- Context: boundary, actors, external systems, and constraints are explicit; constraints cite NFRs where they exist.
- Architecture: a diagram plus a component list with one responsibility each; names match across sections.
- Key flows: the main P1 flows, each with its error path.
- Data: entities, where they live, ownership, retention, and sensitive fields.
- Interfaces: every provided and consumed contract with inputs, outputs, and error cases.
- Full only: stakeholders and concerns are listed and every concern maps to a view; omitted viewpoints say why; each component has responsibility, inputs, outputs, dependencies, interfaces; deployment and operations cover failure handling; quality scenarios name stimulus, environment, response, and measure.

## Decisions And Risks

- Each significant decision is one line linking its ADR; full inline rationale appears only when the project has no ADRs.
- Decisions that meet the ADR triggers but have no ADR: list each as a proposed ADR stub.
- Risks name a mitigation; quality targets come from NFRs, not invented numbers.

## Against The Code And PRD

- When code exists, spot-check that components, interfaces, and data stores named in the SDD exist, and that major code areas appear in the SDD.
- Where code and PRD disagree, report "likely bug or PRD change request — user decides"; do not resolve it in the SDD.
