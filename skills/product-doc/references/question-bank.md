# Question Bank

Prompts for the vision interview and the PRD clarification round. Pick from them; never read the list aloud. Ask only what the repository and the developer's opening message have not already answered.

## Contents

- Interview shape
- Vision prompts by section
- Techniques
- PRD clarification questions
- Plain-text question format
- Sources

## Interview Shape

1. **Mine first.** Read the README, manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, app store metadata), `AGENTS.md` or `CLAUDE.md`, and anything under `docs/`. Note what they answer; do not ask it again.
2. **Open prompt.** One question: "Describe the product in your own words: what it is, who it is for, and why you are building it. Rough notes are fine."
3. **Rounds.** At most three rounds of about four questions, in vision order. Skip any question already answered.
   - Round 1: why it exists, for whom and not for whom (sections 1–3).
   - Round 2: the job and the switch, feel and mental model (sections 4–5).
   - Round 3: principles, non-goals and appetite, outcomes (sections 6–8).
4. **Draft** with every unanswered item marked `Assumption:` or listed as a leap of faith.
5. **Playback** once: show the one-liner, principles, and non-goals and ask where they are wrong.

Stop early when the developer says "enough", "just write it", or equivalent; draft with assumptions marked.

## Vision Prompts By Section

Ask one or two per section. Probe only answers that are vague, generic, or describe features instead of people.

| # | Section | Prompts | Probe when vague |
| --- | --- | --- | --- |
| 1 | One-liner | "In one sentence, what is it, and what is it against?" | "Unlike what?" |
| 2 | Why it exists | "Tell me about the last time the existing options let you or a user down." "If it disappeared tomorrow, what would people go back to?" | "What happened next?" (keep it one concrete story) |
| 3 | For whom, not for whom | "Who is the one person you build for first? Is that you?" "Who will this disappoint, and are you fine with that?" | "Everyone" is not an answer: "Who first?" |
| 4 | Job and switch | "Finish this: when ___, I want to ___, so I can ___." "What do they use today? What would make them switch, and what would make them hesitate?" | "What keeps them on the old way?" |
| 5 | Feel and mental model | "Three words for how it should feel, and for each, the word it must not feel like." "Finish: it's like a ___." "Should people notice it, or should it get out of the way?" "What would be overclaiming?" | "Which product do you admire for its feel, and which do you not want to resemble?" |
| 6 | Principles | "When two good things conflict, which wins?" "Name a decision you already made that someone else would have made differently." | "What does honouring that cost you?" |
| 7 | Non-goals, appetite | "What will people reasonably ask for that you will refuse?" "Is this a side project, a tool, or a business? How much upkeep will you accept?" | "Would anyone actually ask for that?" (reject straw men) |
| 8 | Outcomes | "A year from now, what are users doing differently?" "What must work flawlessly, where must it be best, and what small thing could delight?" "What would count as failure even if the numbers looked fine?" | "What would you see them do?" (behaviour, not metrics) |
| 9 | Leaps of faith | "Which of these answers will still be true in three years, and which are this year's plan?" "How do you know that?" | Record the answer as evidence or as a leap of faith |

## Techniques

- **Contrast and rejection.** Makers state taste more precisely by saying what they reject than by describing an ideal. Prefer "X, not Y", "admired versus avoided", and "what would you never build" over "describe your vision", which tends to produce slogans.
- **Examples, not recommendations (vision).** When a question needs scaffolding, offer two or three contrasting examples from unrelated invented products, labelled as examples: "A journaling app might choose *privacy over sharing*; a team board might choose *visibility over privacy*. Which way does yours lean?" Never suggest the answer for this product; the vision records the developer's intent, not the agent's.
- **Playback.** After drafting, show the one-liner, principles, and non-goals and ask "Where is this wrong or not quite you?" Reacting is easier than generating. Anything the agent worded stays marked `(proposed — confirm)` until the developer accepts it.
- **"How do you know?"** For each load-bearing belief (who the user is, why they would switch), ask how the developer knows. Own use, user conversations, or data go in as evidence. A hunch goes in under Leaps Of Faith; conviction is allowed, it just has to be labelled.
- **Behaviour over metrics.** Outcomes describe what people do or feel. If the developer gives a number, keep the direction in the vision and save the number for the PRD's success criteria.
- **Fast path.** If the opening message already covers most sections, or the developer asks to skip the interview, ask only about the gaps in a single round, then draft. Still get explicit confirmation of the one-liner, principles, and non-goals.

## PRD Clarification Questions

Ask only what blocks a requirement. Rank candidates by **impact × uncertainty**: how much the answer changes stories or requirements, times how unsure the vision and repository leave you. Ask the top four or fewer per round, usually one round. Each question carries a recommended answer and a one-line reason, so the developer can reply "yes" or a letter.

Typical high-impact areas, in rough order:

1. **Scope edge**: which stories are P1 for this release, and what is explicitly deferred.
2. **Roles**: one kind of user or several with different permissions.
3. **Failure behaviour**: what happens offline, on bad input, on partial failure, at limits.
4. **Data lifecycle**: what is kept, for how long, who can delete it, what happens on export or account removal.
5. **Platform and constraints** the agent cannot infer: devices, accessibility, privacy, performance expectations.
6. **Success signal**: which behaviour shows a goal is being met, and whether it can be measured now (Full).

Example:

> **Q2. When the user is offline, what should happen to new entries?**
> Recommended: **A**, because the vision prefers privacy over sync and offline use is the common case.
> A. Save locally and keep working (recommended)
> B. Block entry until online
> C. Something else (describe)

Unanswered questions become `- **Q-###** blocks FR-###: ...` items; do not guess them into requirements. In a Full PRD, log every asked question and answer under Clarifications with the session date.

## Plain-Text Question Format

When no structured question tool is available, send one message per round:

```text
Round 1 of 3 (skip any; "you decide" is fine):
1. Who is the one person you are building this for first? Is that you?
2. Who will this deliberately disappoint?
3. Tell me about the last time existing options let you down.
4. If it vanished tomorrow, what would people go back to?
```

With a structured question tool, use at most four questions per call and two to four options each, plus a free-text choice. Vision options are labelled examples; PRD options include the recommended one first.

## Sources

Ideas are adapted, in this file's own words, from:

- Dieter Rams' principles of good design (Vitsœ): useful, honest, unobtrusive, long-lasting; the honesty and feel prompts.
- Don Norman, *The Design of Everyday Things*: the conceptual model behind "it's like a ___" (via secondary summaries).
- Jobs to be Done (Christensen Institute; Bob Moesta's forces of progress; Alan Klement's job stories): the job and switch section.
- The Kano model: table stakes, the dimension it competes on, and delight in Outcomes.
- 37signals, *Getting Real* and *Shape Up*: the one-sentence big idea, taking sides, the problem as one story, appetite, and no-gos.
- Marty Cagan (SVPG): vision as purpose and a leap of faith; firm on vision, flexible on details (via book notes).
- Roman Pichler's Product Vision Board: target group, needs, and goals as vision slots.
- Geoffrey Moore's positioning statement: the "unlike what?" probe.
- Amazon's Working Backwards: start from the customer's problem; ask how you know.
- Teresa Torres (Product Talk): outcomes as behaviour change; opportunities that are not solutions in disguise.
- Nielsen Norman Group on design principles: principles that take a stand on a tradeoff.
- Common practice in spec-driven development tools: a capped clarification round with a recommended answer per question, ranked by impact and uncertainty.
