# PRD: Invoicer — first release

- Status: Accepted
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-11-20
- Last Changed: 2026-12-08

## Goals Served

The first release creates invoices, records payments, and lists what is still open.

| Focus | Goal | Served by |
| --- | --- | --- |
| Raise invoices fast | G-001 | US-001 |
| Know what is paid | G-002 | US-002, US-003 |

## User Stories

### US-001 (P1) Create an invoice

Goal: G-001

When I finish a job, I want to create an invoice for a client with line items, so I can send it right away.

- Given no invoices, when the user submits client "Acme" with one item of 200.00, then invoice 1 is returned with status "open".

### US-002 (P1) Record a payment

Goal: G-002

When a client pays, I want to mark the invoice paid, so I never chase it again.

- Given open invoice 1, when the user marks it paid, then invoice 1 shows status "paid" and today's date.

### US-003 (P2) See invoices

Goal: G-002

When I check my accounts, I want to see my invoices, so I know who still owes me.

- Given invoices 1 and 2, when the user lists invoices, then invoice 2 appears before invoice 1.

## Functional Requirements

- **FR-001** [US-001] When the user submits a client name and at least one line item, the service shall store a new invoice with the next number and status "open" and return it.
- **FR-002** [US-001] If a line item has a missing description or a negative amount, then the service shall reject the request with an error naming the item.
- **FR-003** [US-002] When the user marks an open invoice paid, the service shall set its status to "paid" and record the payment date.
- **FR-004** [US-003] When the user asks for invoices with a status of "open" or "paid", the service shall list only invoices with that status, newest first.
- **FR-005** [US-001] The service shall keep every invoice it has stored, including paid ones.

## Out Of Scope This Release

- PDF rendering and email sending: invoices are returned as data.
- Taxes: see the vision non-goals.

## Assumptions And Open Questions

- Assumption: amounts are in one currency.
- **Q-001** blocks FR-004: should listing page results once there are hundreds of invoices? (Owner: Sample Maker)

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
