# PRD: Jotter — 0.3 release

- Status: Accepted
- Variant: Lite
- Derived From: `docs/product/vision.md` @ 2026-09-01
- Last Changed: 2026-09-14

## Goals Served

This release captures notes quickly, finds them again, and groups them with tags.

| Focus | Goal | Served by |
| --- | --- | --- |
| Capture without friction | G-001 | US-001, US-002 |
| Keep related notes together | G-002 | US-003 |

## User Stories

### US-001 (P1) Capture a note

Goal: G-001

When a thought comes up, I want to save it from the terminal, so I can get back to work.

- Given no notes, when the user adds "Standup" with body "ask about deploy", then the tool prints ID 1.

### US-002 (P1) Find a note again

Goal: G-001

When I need something I wrote, I want to search my notes, so I can find it in seconds.

- Given notes 1 and 2 both mention "deploy", when the user searches "deploy", then note 2 is listed before note 1.

### US-003 (P2) Tag notes

Goal: G-002

When notes belong together, I want to tag them, so I can list them as a group.

- Given note 1 tagged "work", when the user lists notes tagged "work", then only note 1 appears.

## Functional Requirements

- **FR-001** [US-001] When the user adds a note with a title and body, the tool shall save it as a plain Markdown file and print its ID.
- **FR-002** [US-001] If the title is empty, then the tool shall refuse the note and say why.
- **FR-003** [US-002] When the user searches for text, the tool shall list notes containing it, most recently added first.
- **FR-004** [US-003] When the user adds a note with tags, the tool shall store the tags with the note.
- **FR-005** [US-003] When the user lists notes with a tag, the tool shall show only notes with that tag.
- **FR-006** [US-002] When the user asks to show a note by ID, the tool shall print its title and body.

## Out Of Scope This Release

- Sync between devices.

## Assumptions And Open Questions

- Assumption: one user per machine.

## Retired IDs

| ID | Successor | Reason |
| --- | --- | --- |
