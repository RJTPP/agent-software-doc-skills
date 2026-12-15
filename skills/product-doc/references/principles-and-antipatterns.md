# Principles And Anti-Patterns

Self-review checklist for the vision and the PRD. Run it on every draft before playback, and in review mode.

## Principle Tests

Apply all five to each principle. A principle that fails one should be rewritten with the developer, not by the agent alone.

| Test | Ask | Fails when |
| --- | --- | --- |
| Reversal | Would any sensible product claim the opposite? | Nobody would argue against it ("easy to use", "fast", "secure"). Rewrite as a tradeoff: "X over Y". |
| Competitor | Would a named alternative choose differently? | Every comparable product would say the same; it does not differentiate. |
| Decision | Which real or likely decision does it settle? | No concrete decision comes to mind. Cut it, or add the example decision. |
| Cost | What does honouring it cost: a feature dropped, a user disappointed? | It costs nothing, so it constrains nothing. |
| Count | Are there three to five principles? | Fewer than three leaves gaps; more than five will not be remembered. |

Good shapes: "X over Y" (*Plain over clever*), "A, not B" (*Guided, not locked*), an imperative with a visible cost (*Ship fewer settings*). Each principle gets one line of why and one "Decides:" example. Two principles that can conflict need a note on which wins where.

Invented examples:

- Weak: "Simple and intuitive." Passes no test.
- Strong: "**Offline over synced.** Most entries happen on the train. Decides: no account is required to start." It costs cross-device sync, and a cloud-first competitor would choose the opposite.

## Vision Stability Rules

The vision stays true because it refuses detail that goes stale.

1. **No features or versions** in the core. A feature may appear only as an example clause inside a principle ("Decides: no account is required").
2. **No dates or numbers.** No delivery dates, quarters, or numeric targets; outcomes are behaviour changes. The `Last Changed` metadata is the only date. Numbers go to the PRD's success criteria.
3. **True in three years.** Read each sentence and ask whether it would still hold. If it is really this year's plan, move it to the PRD.
4. **Change only on intent.** Edit the vision when purpose, audience, or principles change, not when targets, features, or priorities do. Note the change by updating `Last Changed`; keep `G-` IDs append-only.

## Vision Anti-Patterns

- [ ] **Slogan without a point of view**: could describe any product in the category; fails the reversal test.
- [ ] **Feature list posing as vision**: "It will have tags, sync, and search."
- [ ] **Solution disguised as the problem**: "Users need a dashboard." There should be more than one way to solve the stated problem.
- [ ] **Everyone as the audience**: no first user named, nobody disappointed.
- [ ] **Straw-man non-goals**: exclusions nobody would ask for. Real non-goals are things a reasonable person would expect.
- [ ] **Platitude principles**: fail the tests above, conflict silently, or number more than five.
- [ ] **Metrics-only success**: counts with no change in behaviour or feeling; vanity numbers.
- [ ] **Roadmap creep**: quarters, releases, versions, or task lists.
- [ ] **Hype and overclaiming**: "revolutionary", "seamless", promises the product cannot keep.
- [ ] **Borrowed vision**: sounds like a competitor or the maker's last job; ask "unlike what?"
- [ ] **Conviction stated as fact**: beliefs without evidence not marked as leaps of faith.
- [ ] **Too long**: over about one page usually means choices were avoided.
- [ ] **Ghostwritten**: agent wording the developer never confirmed, still unmarked.

## PRD Anti-Patterns

- [ ] **Restated vision**: copies the problem narrative or audience instead of citing `G-` IDs.
- [ ] **Over-specification**: technology, schema, screen layout, or library choices; dozens of stories for a small change; acceptance criteria that test implementation details. Anything that could change without changing visible behaviour belongs in the SDD.
- [ ] **Compound requirements**: more than one trigger or response per requirement; split them so each has one ID and one test.
- [ ] **Happy path only**: no unwanted-behaviour requirements (`If ..., then the ... shall ...`) for errors, empty states, limits, or offline use.
- [ ] **Unobservable Then**: scenarios that assert internal state instead of what the user or caller sees.
- [ ] **Orphans**: stories without a `Goal:` line, requirements without a story or goal, success criteria without a goal.
- [ ] **Guessed answers**: unknowns written as requirements instead of `Q-` items that block them.
- [ ] **Vision conflict**: a requirement that serves a non-goal or contradicts a principle. Raise it; do not quietly edit either document.
- [ ] **Priority without a stop line**: nothing deferred to "Out Of Scope This Release", so the agent does not know where to stop.
- [ ] **Renumbered or reused IDs**: IDs must be append-only; retire with a successor instead.
- [ ] **Numbers without goals** (Full): metrics that do not trace to a `G-` outcome, or that no event could measure.
