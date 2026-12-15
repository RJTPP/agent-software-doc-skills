# PRD: Report Runner — first release

- Status: Accepted
- Variant: Lite
- Derived From: maintainer interview @ 2026-01-05
- Last Changed: 2026-01-05

## Goals Served

Scheduled reports reach their readers every morning without anyone watching the process.

| Focus | Goal | Served by |
| --- | --- | --- |
| Reports on time | G-001 | US-001 |

## User Stories

### US-001 (P1) Receive a scheduled report

Goal: G-001

When my report is due, I want it sent without anyone starting it, so I can read it before my first meeting.

- Given a report scheduled for 07:00, when 07:00 passes, then the reader receives it by 07:10.

## Functional Requirements

- **FR-001** [US-001] When a report is due, the service shall generate it and send it to its readers.
- **FR-002** [US-001] If generating a report fails, then the service shall retry it and record each attempt.

## Out Of Scope This Release

- Editing report templates in the browser.

## Assumptions And Open Questions

- Assumption: at most 200 reports are due at the same time.

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
