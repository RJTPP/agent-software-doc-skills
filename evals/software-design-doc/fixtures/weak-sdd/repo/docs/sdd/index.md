# Jotter Design

- Status: Final
- Doc Baseline Commit: <git-commit-sha>
- Last Reviewed On: 2026-10-02

## Overview And Scope

Jotter is a note-taking app. TODO: describe scope.

## Context And Constraints

Covers: FR-001

Runs locally on the user's machine.

## Architecture

Covers: `FR-001`, `FR-003`
Decisions: none

Jotter has a CLI, a storage layer, and a search engine backed by SQLite full-text search.

## Key Flows

Covers: FR-001, FR-002, FR-003
Decisions: none

Adding a note writes a file. Searching queries the full-text index and returns the best matches.

## Decisions And Risks

Decisions: none

- We chose Markdown files because they are portable, and SQLite full-text search because it is fast.

## Coverage

| Requirement | Covered by | Status |
| --- | --- | --- |
| FR-001 | Architecture | covered |
| FR-002 | Key Flows | covered |
| FR-003 | Architecture | covered |
| FR-004 | Data | covered |
| FR-005 | Data | covered |
