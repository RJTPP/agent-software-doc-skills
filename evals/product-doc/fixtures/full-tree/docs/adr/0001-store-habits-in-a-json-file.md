# ADR 0001: Store Habits In A JSON File

## Metadata

- ID: 0001
- Date: 2026-12-04
- Status: Accepted

## Context

The tool needs to keep habits and check-in dates for one user on one machine, with no server and no account.

## Decision

Store all data in a single JSON file in the user's home directory.

## Alternatives Considered

SQLite was considered; it adds little for a few hundred records and makes hand edits harder.

## Consequences

Hand edits stay easy. Concurrent writes from two terminals could lose a check-in.

## Related Links

Drivers: FR-001, FR-003
