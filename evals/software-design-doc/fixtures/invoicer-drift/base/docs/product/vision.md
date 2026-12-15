# Vision: Invoicer

- Status: Current
- Owner: Sample Maker
- Last Changed: 2026-11-20

## One-Liner

Invoicer lets a solo freelancer send and track invoices from a script, against spreadsheet templates that need manual bookkeeping.

## Why It Exists

The maker kept invoices in a spreadsheet, lost track of which were paid, and chased one client twice for money already received.

## For Whom, And Not For Whom

- For: one freelancer who is comfortable with a terminal and bills a handful of clients a month.
- Not for: agencies with several people sending invoices, or anyone who needs tax filing.

## The Job And The Switch

- Job: When I finish a piece of work, I want to raise an invoice in seconds, so I can get paid without bookkeeping.
- Push: spreadsheets drift. Pull: one command per invoice. Anxiety: losing records. Habit: the old spreadsheet.

## Feel And Mental Model

- Feel: dependable, not clever; plain, not bare.
- Mental model: It is like a numbered receipt book that never loses a page.

## Principles

1. **Records over features.** Losing an invoice is the worst outcome. Decides: never delete invoices.
2. **Plain data over clever formats.** The maker wants to read the data without the tool. Decides: human-readable storage.
3. **One person over teams.** No accounts or roles. Decides: no login.

## Non-Goals And Appetite

- Tax calculation or filing: out of scope for a personal tool.
- Payment collection: the tool records payments; it does not take them.

Appetite: a side project, a few weekends, then maintenance only.

## Outcomes

| ID | Outcome (what users do differently) | Kind |
| --- | --- | --- |
| G-001 | Freelancers raise invoices without opening a spreadsheet. | Table stakes |
| G-002 | Freelancers never chase a payment that already arrived. | Competes on |

## Leaps Of Faith

- A terminal tool is acceptable to the target user — Leap of faith: untested.

Stability: change this vision only when its purpose, audience, or principles change.
