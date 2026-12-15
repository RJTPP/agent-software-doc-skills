# ADR 0002: Merge Offline Edits Automatically

- ID: ADR-0002
- Date: 2026-11-28
- Status: Rejected

## Context

Two members can edit the same expense while both are offline.

## Decision

Proposed: merge both edits automatically with a conflict-free data type, so no
member has to choose. Rejected: the maintainer prefers that the later edit wins
and the earlier one stays visible in the history.

## Alternatives Considered

- Keep the later edit and show the earlier one in the history: simple, and no
  change is hidden.

## Consequences

- The app keeps one simple rule for conflicts.
- A member may need to repeat an edit that lost.

## Related Links

- Drivers: FR-004
