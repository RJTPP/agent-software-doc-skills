# SDD: Report Runner

- Status: Accepted
- Variant: Lite
- Doc Baseline Commit: unavailable (no git repository)
- Last Reviewed On: 2026-01-18
- Derived From: `docs/product/prd.md` @ 2026-01-05

## Overview And Scope

Covers: US-001
Decisions: none

Report Runner generates scheduled reports and emails them to their readers. Editing report templates is out of scope.

## Context And Constraints

Covers: none
Decisions: none

- Actors: report readers; the maintainer who registers schedules.
- External systems: an SMTP server that delivers the emails.
- Constraints: one small virtual machine.

## Architecture

Covers: FR-001, FR-002
Decisions: none

A scheduler puts due reports on a job list that one worker process handles.

```mermaid
flowchart LR
  scheduler[Scheduler] --> jobs[(Job list)]
  jobs --> worker[Worker]
  worker --> smtp[SMTP server]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| Scheduler | Add due reports to the job list | Job list | not built yet |
| Worker | Generate and send reports, record attempts | Job list, SMTP server | not built yet |

## Key Flows

Covers: FR-001, FR-002
Decisions: none

### Run A Due Report

1. The scheduler adds the report to the job list.
2. The worker generates it and emails it to the readers.
3. If a step fails, the worker waits one minute and tries again, up to three attempts, and records each attempt.

## Data

Covers: FR-002
Decisions: none

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Job | report, due_at, attempts, last_error | Job list | Attempts are kept for 30 days |

## Interfaces

Covers: none
Decisions: none

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| Report email | SMTP | Readers | One email per report with the file attached |

## Decisions And Risks

Covers: none
Decisions: none

- Risk: the SMTP server rejects a large attachment. Mitigation: the worker records the error and the maintainer is told.

## Coverage

| Requirement | Priority | Covered by | Status |
| --- | --- | --- | --- |
| FR-001 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:44 (Key Flows) | covered |
| FR-002 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:44 (Key Flows)<br>docs/sdd/index.md:55 (Data) | covered |
