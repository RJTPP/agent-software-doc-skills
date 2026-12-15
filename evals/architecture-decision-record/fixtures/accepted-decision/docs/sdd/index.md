# SDD: Invoice Platform

- Status: Accepted
- Variant: Lite
- Doc Baseline Commit: unavailable (no git repository)
- Last Reviewed On: 2026-01-20

## Overview And Scope

Decisions: none

The invoice platform creates invoices for small businesses and notifies an external accounting system about each new invoice through a webhook. There is no PRD, so requirements are unknown; this design describes the system as planned in January.

## Context And Constraints

Decisions: none

- Actors: office staff who create invoices; the accounting system that receives webhooks.
- External systems: the accounting system's webhook endpoint.
- Constraints: one API service and one PostgreSQL database; no other infrastructure.

## Architecture

Decisions: ADR-0007

One API process writes invoices to PostgreSQL and calls the accounting webhook itself.

```mermaid
flowchart LR
  staff([Office staff]) --> api[Invoice API]
  api --> db[(PostgreSQL)]
  api -->|webhook| accounting[Accounting system]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| Invoice API | Validate, store, and announce invoices | PostgreSQL, accounting system | not listed |

## Key Flows

Decisions: ADR-0007

### Create An Invoice

1. Office staff submit an invoice; the API validates and stores it.
2. The API calls the accounting webhook before replying. If the call fails, the API returns an error and the operator retries by hand.

## Data

Decisions: none

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Invoice | number, customer, lines, created_at | PostgreSQL | Kept for seven years |

## Interfaces

Decisions: ADR-0007

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| `POST /invoices` | HTTP | Office staff's web client | `201` with the invoice; `502` when the webhook fails |
| `invoice.created` | Webhook | Accounting system | Invoice number and total |

## Decisions And Risks

Decisions: ADR-0007

- Deliver webhooks synchronously during invoice creation: [ADR-0007](../adr/0007-deliver-webhooks-synchronously.md)
- Risk: an outage at the accounting system blocks invoice creation. Mitigation: none yet; operators retry by hand.

## Coverage

No PRD; requirements are unknown.
