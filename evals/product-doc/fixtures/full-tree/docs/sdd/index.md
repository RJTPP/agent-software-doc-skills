# SDD: Loopkeeper

- Status: Accepted
- Variant: Lite
- Doc Baseline Commit: unavailable (no git repository)
- Last Reviewed On: 2026-12-04
- Derived From: `docs/product/prd.md` @ 2026-12-03

## Overview And Scope

Covers: US-001, US-002, US-003
Decisions: none

A single command-line tool that records daily habits for one person on one machine. This design covers adding habits, marking them done, and listing streaks; syncing between devices is out of scope.

## Context And Constraints

Covers: none
Decisions: ADR-0001

- Actors: one person at a terminal.
- External systems: none; all data stays in a file in the user's home directory.
- Constraints: Python standard library only.

## Architecture

Covers: FR-001, FR-002, FR-003, FR-004
Decisions: ADR-0001

A two-module command-line tool: the CLI parses commands and the store owns the data file.

```mermaid
flowchart LR
  user([User]) --> cli[CLI]
  cli --> store[Store]
  store --> file[(habits.json)]
```

| Component | Responsibility | Depends on | Code |
| --- | --- | --- | --- |
| CLI | Parses `add`, `done`, and `list` and prints plain text | Store | `loopkeeper/cli.py` |
| Store | Reads and writes habits and check-in dates | data file | `loopkeeper/store.py` |

## Key Flows

Covers: FR-001, FR-002, FR-003
Decisions: none

### Add A Habit

1. The CLI receives `add <name>` and asks the store to add the habit.
2. The store refuses a name that already exists and the CLI prints why; otherwise it saves the file.

## Data

Covers: FR-001, FR-003
Decisions: ADR-0001

| Entity | Key fields | Stored in | Notes |
| --- | --- | --- | --- |
| Habit | name, check-in dates | `~/.loopkeeper/habits.json` | Private to the user; never leaves the machine |

## Interfaces

Covers: FR-004
Decisions: none

| Interface | Kind | Consumers | Contract and errors |
| --- | --- | --- | --- |
| `loopkeeper list` | CLI | the user | Prints each habit with its share of days kept over the last 7 days |

## Decisions And Risks

Covers: none
Decisions: ADR-0001

- Habits live in one JSON file: [ADR-0001](../adr/0001-store-habits-in-a-json-file.md).
- Risk: a crash during a write could corrupt the file. Mitigation: write to a temporary file, then rename it.

## Coverage

| Requirement | Priority | Covered by | Status |
| --- | --- | --- | --- |
| FR-001 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:44 (Key Flows)<br>docs/sdd/index.md:54 (Data) | covered |
| FR-002 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:44 (Key Flows) | covered |
| FR-003 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:44 (Key Flows)<br>docs/sdd/index.md:54 (Data) | covered |
| FR-004 | P1 | docs/sdd/index.md:25 (Architecture)<br>docs/sdd/index.md:63 (Interfaces) | covered |
