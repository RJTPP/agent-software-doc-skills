# ADR 0004: Retry Failed Reports Three Times

- ID: ADR-0004
- Date: 2026-01-16
- Status: Accepted

## Context

Report generation fails now and then when the database is briefly unavailable.
In two weeks of trial runs, every failed report succeeded within three minutes.

## Decision

When generating or sending a report fails, the worker waits one minute and tries
again, for at most three attempts. After the third failure it stops and tells the
maintainer.

## Alternatives Considered

- Retry until the report succeeds: a broken template would keep the worker busy all day.
- No retry: readers would miss reports after a short outage.

## Consequences

- Most short outages no longer need a person.
- A report can arrive up to three minutes late.
- A real fault is only noticed after three attempts.

## Related Links

- Drivers: FR-002
