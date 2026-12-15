# SDD Drift Report - __DATE__

## Check 09:00:00 UTC

### Scope And Baseline

- SDD Root: docs/sdd/
- Variant and Status: Lite, As-built
- Baseline Commit: __BASELINE__
- Current Commit: __HEAD__
- Commits Since Baseline: 2 (one only adds the SDD)
- Uncommitted Changes: none
- Checked On: __DATE__
- Trace Check: trace: 0 errors, 2 warnings, 0 info (suspect-section x2)

### Changed Code Areas

| Area (paths) | What changed | SDD impact | Sections affected |
| --- | --- | --- | --- |
| `invoicer/store.py` | Storage moved from one JSON file to a SQLite database at `~/.invoicer/invoices.db`; added `delete_open` | data, dependency, architecture | Architecture, Data, Key Flows, Decisions And Risks |
| `invoicer/api.py` | `GET /invoices` accepts `?status=`; new `DELETE /invoices/{number}` for open invoices | interface | Interfaces, Key Flows |
| `tests/test_store.py` | Tests follow the SQLite store; new test for the status filter | none | none |

### Changed PRD IDs And Suspect Sections

| ID | Change | Suspect sections |
| --- | --- | --- |
| FR-004 | Text changed: listing now filters by status "open" or "paid" | Key Flows, Interfaces |

No requirements were added since the baseline.

### Code And PRD Mismatches

- `DELETE /invoices/{number}` removes open invoices, but FR-005 says the service shall keep every invoice it has stored. Likely bug or PRD change request - user decides.

### Recommended Sections To Revisit

1. Architecture: diagram and component table show `invoices.json`; the store now uses SQLite.
2. Data: storage location, the JSON-file decision, and "never deleted" no longer match the code.
3. Key Flows: create flow describes rewriting a file; list flow lacks the status filter; no delete flow.
4. Interfaces: add `?status=` and `DELETE /invoices/{number}`.
5. Decisions And Risks: the concurrent-write risk and file-loss mitigation refer to the JSON file.

### Proposed ADRs

- Store invoices in SQLite instead of a JSON file. Context: the store was rewritten to SQLite after the first release. Options seen: one JSON file (the planned design), SQLite. Choice: SQLite. Drivers: FR-004, FR-005. Triggers: hard to reverse, affects data and structure, significant divergence from the planned design. Record it with the architecture-decision-record skill.

### Suggested Next Action

Decide whether `DELETE /invoices/{number}` is a bug or a PRD change, consider recording the SQLite ADR, then ask for a sync.
