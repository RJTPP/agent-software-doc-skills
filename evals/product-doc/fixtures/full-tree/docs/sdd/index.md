# SDD: Loopkeeper

- Status: Accepted
- Doc Baseline Commit: none
- Last Reviewed On: 2026-12-04

## 1. Overview

A single Python command-line tool with a storage module and a CLI module.

## 2. Storage

Covers: FR-001, FR-002, FR-003
Decisions: ADR-0001

Habits and check-in dates live in one JSON file in the user's home directory.

## 3. Commands

Covers: FR-004
Decisions: none

The CLI parses `add`, `done`, and `list` and prints plain text.
