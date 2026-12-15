# Vision Template

Copy everything below the line into `docs/product/vision.md`. Replace every `<...>` placeholder and delete every HTML comment. Keep the nine `##` headings and their order; `check_product_doc.py` looks for them. A filled vision fits on about one page (default limit: 700 words after the metadata).

Rules while filling:

- No feature names, version numbers, delivery dates, or numeric targets outside an example clause. Numbers belong in the PRD.
- Every sentence should still be true in three years. If it is really this year's plan, move it to the PRD.
- Text the agent proposed and the developer has not confirmed keeps the marker `(proposed — confirm)`. The one-liner, principles, and non-goals must be confirmed before `Status: Current`.
- Unknowns are marked `Assumption:` (in place) or listed under Leaps Of Faith. Never invent users, competitors, or evidence.

---

# Vision: <Product Name>

- Status: Draft
- Owner: <name or role of the developer who owns this intent>
- Last Changed: <YYYY-MM-DD from `date +%F`>

## One-Liner

<One sentence with a point of view: what it is and what it is against.>

## Why It Exists

<The problem as one concrete story from the user's side: the moment existing options failed. Two to four sentences. Name what users would go back to if this vanished; mark it `Assumption:` unless the developer said it.>

## For Whom, And Not For Whom

- For: <the one primary user, named precisely; say if the developer is that person>
- Not for: <who this will deliberately disappoint, and why that is acceptable>

## The Job And The Switch

- Job: When <situation>, I want to <motivation>, so I can <expected outcome>.
- Push: <what is painful about the current way>
- Pull: <what draws them to this>
- Anxiety: <what makes them hesitate to switch>
- Habit: <what keeps them where they are>

## Feel And Mental Model

- Feel: <word>, not <opposite>; <word>, not <opposite>; <word>, not <opposite>.
- Mental model: It is like <a familiar thing>, because <how a newcomer should think it works>.
- Honesty line: It never claims <the overclaim this product must avoid>.

## Principles

<!-- 3 to 5 principles. Each is a tradeoff ("X over Y"), one line of why, and one
decision it settles. Run the five platitude tests in principles-and-antipatterns.md. -->

1. **<X> over <Y>.** <Why this matters to the user.> Decides: <a real decision it settles, as an example clause>.
2. **<X> over <Y>.** <Why.> Decides: <example decision>.
3. **<X> over <Y>.** <Why.> Decides: <example decision>.

## Non-Goals And Appetite

<!-- Things a reasonable person would expect that this will never do. No straw men. -->

- <Reasonable expectation it will refuse>: <one-line reason>.
- <Reasonable expectation it will refuse>: <one-line reason>.

Appetite: <side project, tool, or business>; <how much ongoing maintenance the owner will tolerate>.

## Outcomes

<!-- Behaviour changes, not numbers. Kind is the Kano split: Table stakes (must work
flawlessly), Competes on (the one dimension it aims to be best at), Delight (the
small thing it hopes people love; keep it a dimension, not a feature). IDs are
append-only: never renumber or reuse a G- ID. -->

| ID | Outcome (what users do differently) | Kind |
| --- | --- | --- |
| G-001 | <observable change in behaviour or feeling> | Table stakes |
| G-002 | <observable change> | Competes on |
| G-003 | <observable change> | Delight |

Failure even if the numbers look fine: <what would make the owner call it a failure>.

## Leaps Of Faith

<!-- Beliefs the vision rests on. Say how each is known: evidence (own use, users,
data) or conviction. Conviction is fine; it just has to be labelled. -->

- <Belief> — <Evidence: source> | <Leap of faith: not yet tested>.
- <Belief> — <Evidence or leap of faith>.

<!-- Add a "### Retired IDs" table (| ID | Successor | Reason |) here only when a
G- ID is retired. -->

Stability: change this vision only when its purpose, audience, or principles change. Features, priorities, and numbers live in the PRD.
