# ADR 0001: Use the standard library HTTP server

- ID: ADR-0001
- Date: 2026-11-23
- Status: Accepted

## Context

Invoicer serves one person on one machine. The vision prefers plain, dependable
tools, and the appetite is a few weekends.

## Decision

Serve the API with `http.server.ThreadingHTTPServer` from the Python standard
library, with no web framework.

## Alternatives Considered

- A web framework: more features than one user needs, and a dependency to keep current.

## Consequences

- No third-party dependencies to install or update.
- Routing is hand-written; acceptable for a handful of routes.

## Related Links

- Drivers: FR-001, FR-003
- SDD: `docs/sdd/index.md`
