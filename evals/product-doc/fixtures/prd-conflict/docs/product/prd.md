# PRD: Loopkeeper — first release

- Status: Accepted
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-12-01
- Last Changed: 2026-12-03

## Goals Served

The first release lets one person add habits, check in from the terminal, and see the share of days kept.

| Focus | Goal | Served by |
| --- | --- | --- |
| Daily check-in | G-001 | US-001, US-002 |
| Keep going | G-002 | US-003, US-004 |

## User Stories

### US-001 (P1) Add a habit

Goal: G-001

When I decide to start a habit, I want to add it with one command, so I can check in from tomorrow.

- Given no habits, when the user runs `add "stretch"`, then "stretch" appears in the habit list.

### US-002 (P1) Check in

Goal: G-001

When I sit down in the morning, I want to mark a habit done, so I can move on with my day.

- Given the habit "stretch", when the user runs `done "stretch"`, then today is recorded as kept for "stretch".

### US-003 (P1) See days kept

Goal: G-002

When I look back, I want to see the share of days I kept each habit, so I can see progress despite a missed day.

- Given 6 of the last 7 days were kept, when the user runs `list`, then "stretch" shows 6/7 kept.

### US-004 (P2) Share progress with friends

Goal: G-002

When I keep a habit for a week, I want my friends to see it, so I can stay motivated.

- Given a habit kept for 7 days, when the user runs `share`, then the habit appears on a leaderboard visible to their friends.

## Functional Requirements

- **FR-001** [US-001] When the user adds a habit, the tool shall store it in the local data file.
- **FR-002** [US-001] If a habit with the same name exists, then the tool shall refuse to add it and say so.
- **FR-003** [US-002] When the user marks a habit done, the tool shall record today's date for that habit.
- **FR-004** [US-003] When the user lists habits, the tool shall show each habit's share of days kept over the last 7 days.
- **FR-005** [US-004] When the user runs the share command, the tool shall publish the user's kept days to a public leaderboard.
- **FR-006** [US-004] When a habit reaches a 7-day streak, the tool shall award the user a badge.

## Out Of Scope This Release

Permanent non-goals live in the vision (Non-Goals And Appetite) and are not repeated here.

- Editing past check-ins: rare, and the data file can be edited by hand.

## Assumptions And Open Questions

- Assumption: one data file per user is enough.
- **Q-001** blocks FR-004: should a habit added mid-week count days before it existed?

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
