# PRD: Trip Ledger — first release

- Status: Accepted
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-10-20
- Last Changed: 2026-11-02

## Goals Served

The first release lets a group record shared expenses, online or offline, and see who owes whom.

| Focus | Goal | Served by |
| --- | --- | --- |
| Settle up | G-001 | US-001, US-002 |
| Record on the spot | G-002 | US-003 |

## User Stories

### US-001 (P1) Record a shared expense

Goal: G-001

When I pay for the group, I want to record the amount and who shared it, so nobody has to ask me later.

- Given a trip with four members, when a member records 40.00 shared by all four, then the trip shows an expense of 40.00 paid by that member.

### US-002 (P1) See who owes whom

Goal: G-001

When the trip ends, I want to see the payments that settle it, so we can finish in one evening.

- Given recorded expenses, when a member opens the balances view, then it lists payments that bring every balance to zero.

### US-003 (P1) Record an expense without signal

Goal: G-002

When I pay somewhere without signal, I want to record the expense anyway, so I do not forget it.

- Given a phone without a connection, when a member records an expense, then the expense shows as "waiting to send" and is sent when the connection returns.

## Functional Requirements

- **FR-001** [US-001] When a member submits an amount, a payer, and the people sharing it, the service shall store the expense in the trip.
- **FR-002** [US-002] When a member opens the balances view, the service shall show the payments that settle the trip.
- **FR-003** [US-003] While the phone is offline, the app shall keep new expenses and send them when the connection returns, and each expense shall appear once.
- **FR-004** [US-001] When a member edits an expense, the service shall keep the earlier version and show who changed it.

## Out Of Scope This Release

- Uploading receipt photos.
- Several currencies in one trip: see the vision non-goals.

## Assumptions And Open Questions

- Assumption: a trip has at most ten members.
- **Q-001** blocks FR-002: should the balances view suggest the fewest payments, or the payments people find easiest to follow? (Owner: Sample Maker)

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
