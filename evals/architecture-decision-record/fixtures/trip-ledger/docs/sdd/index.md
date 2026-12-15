# SDD: Trip Ledger

- Status: Accepted
- Variant: Lite
- Doc Baseline Commit: unavailable (no git repository)
- Last Reviewed On: 2026-12-10
- Derived From: `docs/product/prd.md` @ 2026-11-02

## Overview And Scope

Covers: US-001, US-002, US-003
Decisions: none

Trip Ledger is a phone app and a small service. Members record shared expenses, online or offline, and see who owes whom. Receipt photos and several currencies are out of scope.

## Context And Constraints

Covers: none
Decisions: none

- Actors: trip members using the phone app.
- External systems: none.
- Constraints: one small server; phones are often without signal.

## Architecture

Covers: FR-001, FR-002, FR-003
Decisions: ADR-0001

The phone app keeps unsent expenses in local storage and sends them to the service, which stores every expense and computes balances when asked.

```mermaid
flowchart LR
  member([Trip member]) --> app[Phone app]
  app --> queue[(Unsent expenses)]
  app -->|HTTP| service[Ledger service]
  service --> db[(PostgreSQL)]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| Phone app | Record expenses, queue them offline, show balances | Ledger service | not built yet |
| Ledger service | Store expenses and their history, compute balances | PostgreSQL | not built yet |

## Key Flows

Covers: FR-001, FR-002, FR-003, FR-004
Decisions: ADR-0001

### Record An Expense Offline

1. The member enters an expense without a connection; the app stores it as "waiting to send".
2. When the connection returns, the app sends each waiting expense. If a reply is lost, the app sends the same expense again.
3. The service stores the expense once; the app marks it as sent.

### Open Balances

1. The service reads every expense in the trip and adds up each member's share.
2. It returns the payments that bring every balance to zero.

### Edit An Expense

1. The service saves the earlier version and the member who changed it, then stores the new amount.

## Data

Covers: FR-001, FR-004
Decisions: ADR-0001

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Expense | trip, payer, amount, shared_by, recorded_at | PostgreSQL | Balances are computed from expenses, never stored |
| Expense version | expense, amount, changed_by, changed_at | PostgreSQL | One row per edit |

## Interfaces

Covers: FR-001, FR-002, FR-003, FR-004
Decisions: none

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| `POST /trips/{id}/expenses` | HTTP | Phone app | Amount, payer, and sharers; `201` with the expense; `400` on a negative amount |
| `GET /trips/{id}/balances` | HTTP | Phone app | Payments that settle the trip |
| `PUT /expenses/{id}` | HTTP | Phone app | New amount; `200` with the updated expense |

## Decisions And Risks

Covers: none
Decisions: ADR-0001

- Compute balances from all expenses on every read: [ADR-0001](../adr/0001-compute-balances-on-every-read.md)
- Detect resent expenses with a key the phone creates (ADR proposed): a lost reply must not store an expense twice.
- Risk: a large trip makes the balances view slow. Mitigation: ten members and a few hundred expenses add up quickly; measure before launch.

## Coverage

| Requirement | Priority | Covered by | Status |
| --- | --- | --- | --- |
| FR-001 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:45 (Key Flows)<br>docs/sdd/index.md:65 (Data)<br>docs/sdd/index.md:75 (Interfaces) | covered |
| FR-002 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:45 (Key Flows)<br>docs/sdd/index.md:75 (Interfaces) | covered |
| FR-003 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:45 (Key Flows)<br>docs/sdd/index.md:75 (Interfaces) | covered |
| FR-004 | P1 | docs/sdd/index.md:45 (Key Flows)<br>docs/sdd/index.md:65 (Data)<br>docs/sdd/index.md:75 (Interfaces) | covered |
