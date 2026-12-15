# SDD: Invoicer

- Status: As-built
- Variant: Lite
- Doc Baseline Commit: __BASELINE__
- Last Reviewed On: 2026-11-28
- Derived From: `docs/product/prd.md` @ __PRD_COMMIT__

## Overview And Scope

Covers: US-001, US-002, US-003
Decisions: none

Invoicer is a single local HTTP service that creates invoices, records payments, and lists invoices for one freelancer. This design covers the first release. PDF rendering, email, and taxes are out of scope.

## Context And Constraints

Covers: none
Decisions: ADR-0001

- Actors: one freelancer calling the API with `curl` or a small script on the same machine.
- External systems: none; the service reads and writes one file in the user's home folder.
- Constraints: Python 3.12 standard library only; one process; listens on `127.0.0.1:8040` only.
- Assumption: one currency, as stated in the PRD.

## Architecture

Covers: FR-001, FR-003, FR-005
Decisions: ADR-0001

A single process: an HTTP layer validates requests and delegates to a store that owns the invoice file.

```mermaid
flowchart LR
  user([Freelancer]) -->|HTTP JSON| api[API handler]
  api --> models[Models and validation]
  api --> store[Store]
  store --> file[(invoices.json)]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| API handler | Route HTTP requests and shape JSON replies | Models, Store | `invoicer/api.py`, `invoicer/__main__.py` |
| Models and validation | Define invoices and reject bad line items | none | `invoicer/models.py` |
| Store | Persist and read invoices | the JSON file | `invoicer/store.py` |

## Key Flows

Covers: FR-001, FR-002, FR-003, FR-004
Decisions: none

### Create An Invoice

1. `POST /invoices` arrives with a client and line items.
2. Validation rejects an empty item list, a missing description, or a negative amount with `400` and the item number.
3. The store loads all rows, appends the invoice with the next number and status `open`, and rewrites the file through a temporary file.

### Mark Paid And List

1. `POST /invoices/{number}/paid` sets status `paid` and the payment date.
2. `GET /invoices` returns every invoice, newest first.

## Data

Covers: FR-001, FR-003, FR-005
Decisions: none

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Invoice | number, client, items, status, paid_on, created_on, total | `~/.invoicer/invoices.json` | Never deleted; numbers are sequential |

- Decision: one pretty-printed JSON file, replaced atomically on each write. Reason: the vision prefers plain data the maker can read without the tool; a few hundred invoices fit easily.

## Interfaces

Covers: FR-001, FR-002, FR-003, FR-004
Decisions: ADR-0001

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| `POST /invoices` | HTTP | Freelancer | Body `{client, items}`; `201` with the invoice; `400` naming the bad item |
| `POST /invoices/{number}/paid` | HTTP | Freelancer | `200` with the updated invoice |
| `GET /invoices` | HTTP | Freelancer | `200` with all invoices, newest first |

## Decisions And Risks

Covers: none
Decisions: ADR-0001

- Serve HTTP with the standard library server: [ADR-0001](../adr/0001-use-the-standard-library-http-server.md)
- Risk: concurrent writes could interleave. Mitigation: one local user; writes go through a temporary file and an atomic replace.
- Risk: the JSON file is lost. Mitigation: it is plain text and easy to back up.

## Coverage

| Requirement | Priority | Covered by | Status |
| --- | --- | --- | --- |
| FR-001 | P1 | docs/sdd/index.md:26 (Architecture)<br>docs/sdd/index.md:47 (Key Flows)<br>docs/sdd/index.md:63 (Data)<br>docs/sdd/index.md:74 (Interfaces) | covered |
| FR-002 | P1 | docs/sdd/index.md:47 (Key Flows)<br>docs/sdd/index.md:74 (Interfaces) | covered |
| FR-003 | P1 | docs/sdd/index.md:26 (Architecture)<br>docs/sdd/index.md:47 (Key Flows)<br>docs/sdd/index.md:63 (Data)<br>docs/sdd/index.md:74 (Interfaces) | covered |
| FR-004 | P2 | docs/sdd/index.md:47 (Key Flows)<br>docs/sdd/index.md:74 (Interfaces) | covered |
| FR-005 | P1 | docs/sdd/index.md:26 (Architecture)<br>docs/sdd/index.md:63 (Data) | covered |
