# ADR 0001: Compute Balances On Every Read

- ID: ADR-0001
- Date: 2026-11-20
- Status: Accepted

## Context

Members open the balances view a few times a day and once more at the end of a
trip. Expenses can be edited long after they were recorded, so a stored balance
could fall out of step with the expenses it came from.

## Decision

Do not store balances. When a member opens the balances view, the service adds up
every expense in the trip and returns the payments that settle it.

## Alternatives Considered

- Store a running balance per member and update it on every expense change: each
  edit path must adjust the balance correctly, or the totals drift.

## Consequences

- Balances always match the recorded expenses.
- Reading balances costs more as a trip grows; acceptable for trips of up to a few
  hundred expenses.

## Confirmation

A test records, edits, and deletes expenses in random order and checks that the
balances equal a fresh sum.

## Related Links

- Drivers: FR-002, FR-004
- Design: [Key Flows](../sdd/index.md#key-flows), [Data](../sdd/index.md#data)
