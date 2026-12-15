---
name: product-doc
description: Interviews a developer about product intent, then writes a one-page product vision (docs/product/vision.md) and a PRD (docs/product/prd.md) with stable goal, story, and requirement IDs, plus dated reviews that compare vision, PRD, and code. Use when someone asks for a product vision, a PRD or product requirements, a product one-pager, MVP scope, user stories with acceptance criteria for a release, or "what should my app do", who it is for, or what to build first; also use to review a vision or PRD for vagueness, gaps, or missing non-goals, or to check whether the PRD or the code still matches the vision. For technical design (architecture, components, data, how it is built) use software-design-doc instead; for recording a single technical decision use architecture-decision-record.
license: MIT
metadata:
  author: RJTPP
  version: 1.0.0
---

# Product Doc

Capture the developer's product intent in a short, stable vision, derive a testable PRD from it, and review both against the code. The vision records *their* intent, so ask before writing and never ghostwrite.

## Ground Rules

- **Outputs.** Write only `docs/product/vision.md`, `docs/product/prd.md`, dated reports at `.agent-doc-skills/product/gaps/YYYY-MM-DD.md`, and, with the developer's consent, the short pointer block in `AGENTS.md` described below. Custom locations must be relative paths inside the project; reject absolute paths and `..`, and never write to `.git/` or CI configuration.
- **Never edit sibling documents.** SDD files, ADRs, README, and code belong to other skills or to the developer. When one should change, recommend the exact edit (file, section, line) in the final response or report; edit it only if the user separately asks.
- **Ask before writing the vision.** Create or change no vision file until the developer has answered at least one interview round, asked to skip the interview, or given an opening message that already answers most questions (fast path). Loading this skill is not consent. PRD and review work start from the documents and the request; they need no interview.
- **Never invent** users, competitors, metrics, evidence, or decisions. Mark unknowns `Assumption:` or as open questions.
- **Confirm the core.** The one-liner, principles, and non-goals must be confirmed by the developer. Mark any text you proposed `(proposed — confirm)` until they accept it, including the "over Y" half, the reason, or the `Decides:` example you add to something they said. Set vision `Status: Current` and PRD `Status: Accepted` only when the developer says so.
- **Real dates.** Run `date +%F` for `Last Changed`, session dates, and report filenames, and `date +"%H:%M:%S %Z"` just before writing a report entry's heading; never estimate a time.
- Follow [references/doc-tree-conventions.md](references/doc-tree-conventions.md) exactly for IDs, citations, statuses, and metadata.

## Modes

| Mode | Input | Output |
| --- | --- | --- |
| `vision` | Interview plus repository | `docs/product/vision.md` |
| `prd` | Vision plus repository plus a short clarification round | `docs/product/prd.md`, Lite by default; Full on request or for risky or large scope |
| `review` | Vision, PRD, code, SDD and ADRs if present | `.agent-doc-skills/product/gaps/YYYY-MM-DD.md`; canonical documents untouched |

Resolve the mode in this order:

1. An explicit keyword (`vision`, `prd`, `review`).
2. Intent: "why / who is it for / what should it feel like" → `vision`; "requirements / user stories / MVP scope / what to build this release" → `prd`; "does the PRD or code still match / audit / gaps" → `review`.
3. Default: `vision` when `docs/product/vision.md` does not exist, otherwise `prd`.

A PRD cites vision goals, so `prd` mode without a vision first runs the vision fast path (a `Draft` vision is enough) after telling the developer why.

## Interview Loop

Used by `vision` mode. Read [references/question-bank.md](references/question-bank.md) for prompts and techniques.

1. **Mine the repository first.** Read the README, manifests, `AGENTS.md` or `CLAUDE.md`, and existing `docs/`. Never ask what they already answer; mention what you learned in one or two lines so the developer can correct it.
2. **One open prompt.** Ask the developer to describe the product in their own words: what it is, who it is for, why they are building it. It counts as one of round 1's four questions.
3. **At most three rounds of about four questions**, in vision order: (1) why it exists, for whom and not for whom; (2) the job and the switch, feel and mental model; (3) principles, non-goals and appetite, outcomes. Skip anything already answered. Ask "how do you know?" for load-bearing beliefs.
4. **Question format.** Use a structured question tool when one is available (up to four questions per call); otherwise send a numbered plain-text list, one message per round, one question per item. In the vision interview, offer contrasting *examples* that each name an unrelated invented product, never a recommended, sample, or candidate answer for this product.
5. **Stop** after three rounds, or earlier when the developer says "enough" or "just write it". "You decide" skips one question: record it as an assumption, not a decision. Do not chase every gap.
6. **Draft** from [references/vision-template.md](references/vision-template.md). Mark every unanswered item `Assumption:` or list it under Leaps Of Faith. Mark agent-worded text `(proposed — confirm)`. Keep `Status: Draft`.
7. **Self-review** with [references/principles-and-antipatterns.md](references/principles-and-antipatterns.md): five principle tests, stability rules, anti-pattern checklist. Fix what you can without inventing intent; turn the rest into playback questions.
8. **One playback round.** Show the one-liner, principles, non-goals, and the leaps of faith with how each is known (and any principle that failed a test) and ask where they are wrong. Say only what the file really shows. Remove `(proposed — confirm)` only from items the developer explicitly confirmed; after "you decide" or a general "looks good", keep the text but mark it `Assumption:`. Set `Status: Current` only when the developer accepts the document.

**Fast path.** When the opening message already covers most sections, or the developer asks to skip the interview, ask a single round about the remaining gaps (or none), draft, and go straight to playback. The one-liner, principles, and non-goals still need explicit confirmation.

**Updating an existing vision.** Change it only when purpose, audience, or principles change. Re-interview just the affected sections, keep `G-` IDs append-only, and retire a goal with a successor in a `Retired IDs` table rather than deleting it. Tell the developer which PRD stories cite a changed goal.

## Vision Mode

- Nine sections, in order: One-Liner; Why It Exists; For Whom, And Not For Whom; The Job And The Switch; Feel And Mental Model; Principles (3–5, each "X over Y" with why and an example decision); Non-Goals And Appetite; Outcomes (`G-001` table, behaviour changes, Kano kind, no numbers); Leaps Of Faith, ending with the stability line.
- About one page: the checker's default limit is 700 words after the metadata.
- No features, versions, dates, or numeric targets in the body; every sentence should still be true in three years.

**Always-on pointer.** After the vision reaches `Current`, offer (never silently add) a 3–5 line block for the project's `AGENTS.md`, shown in full before asking:

```markdown
## Product context
- What: <one-liner>
- For: <primary user>; not for: <who it deliberately disappoints>
- Never: <top one or two non-goals>
- Before product decisions, read `docs/product/vision.md` and `docs/product/prd.md`.
```

Never import or paste the full vision or PRD into always-on files. If `AGENTS.md` does not exist, ask before creating it.

## PRD Mode

Read [references/prd-template.md](references/prd-template.md) before drafting.

1. **Read** the vision (goals, principles, non-goals), the repository (features that already exist, routes, tests), and any existing PRD. Update an existing PRD in place; IDs are append-only and retired IDs move to `Retired IDs` with a successor.
2. **Choose the variant.** Lite by default. Use Full when asked, or when scope is large or risky (money, personal data, data loss, several user roles, external integrations); say which you chose and why in one line so the developer can override it.
3. **Clarify** only what blocks requirements: at most four questions in one round, ranked by impact × uncertainty, each with a recommended answer and a one-line reason. If an open question would block a P1 requirement, send the questions and end the turn before writing the PRD; a `Q-###` item records a question the developer left unanswered, it does not replace asking. Skip the round only when nothing blocks P1 or the developer asked to skip questions. Unanswered questions become `Q-###` items naming the IDs they block.
4. **Draft.** Stories `### US-001 (P1) Title` with `Goal: G-###` directly under the heading and Given/When/Then scenarios; one story format per PRD; P1 stories are each a demoable slice. Requirements are one EARS-style sentence each, `- **FR-001** [US-001] When <trigger>, the <system> shall <response>.`, one trigger per requirement, including unwanted-behaviour requirements (`If ..., then ...`). List deferred work under Out Of Scope This Release and cite vision non-goals by reference only.
5. **Keep it a behaviour contract.** No technology, schema, layout, or library choices; put open technical points under Technical Questions For Design (Full) or, in Lite, under Assumptions And Open Questions. A platform or runtime limit the developer states is not a choice: record it in the PRD as `Constraint: ...` (an NFR in Full), never only in the reply, because the design is usually written in another session. Prefer a few sharp stories to many vague ones.
6. **Check against the vision.** A requirement that serves a non-goal, contradicts a principle, or targets the "not for" audience is a conflict: raise it with the developer instead of silently editing either document.
7. Set ``Derived From: `docs/product/vision.md` @ <short commit>`` from `git log -1 --format=%h -- docs/product/vision.md`, or the vision's `Last Changed` date when it is uncommitted. Keep `Status: Draft` until the developer accepts it. When changing an Accepted PRD, update `Last Changed`, set `Status: Draft`, and ask the developer to re-accept unless the request already approves the change. In a Full PRD, log each clarification under a `### Session <date>` heading; when none were asked, write one line saying so.

## Review Mode

Never rewrites the vision, PRD, SDD, ADRs, or code.

1. Open the vision, PRD, and, when present, every file in `docs/sdd/` and `docs/adr/`, and the code and tests behind P1 requirements. A search hit is not reading: list under Scope And Inputs only files you opened. Report code that contradicts an Accepted ADR.
2. Run both checkers (below). Add `--tests "<glob>"` to the trace check when the project has tests, and `--coverage-table` when an SDD exists.
3. Look for: structural failures; anti-pattern hits; vision and PRD conflicts (a requirement that violates a principle or non-goal, stories citing changed or missing goals, outcomes no story serves); PRD and code or SDD gaps (P1 behaviour missing in code, code behaviour the PRD lacks, P1 requirements no SDD section covers). Label every code mismatch, including partly built behaviour, `Likely bug` or `Likely PRD change request`; the user decides.
4. Write the report every time, unless the user's own words ask for a chat-only answer or no report file; "don't change the docs" and "read-only" do not, because the report is not one of those documents. Write `.agent-doc-skills/product/gaps/<date>.md` from [references/review-report-template.md](references/review-report-template.md). On a repeat run the same day, append a new Review entry with the current time and timezone; preserve earlier entries and other dates.
5. Confirm the current run's entry exists, then run the artifact checker. It checks filenames and readability only, so an older report alone does not count.

## Checks

Script paths are relative to this skill's install directory, not the project. Invoke them as `<skill-dir>/scripts/...`, where `<skill-dir>` is the folder containing this `SKILL.md`; `--root` and other arguments point at the project. Never use `S=<skill-dir>/scripts; python3 $S/...`: permission checks refuse the variable and the whole command is lost. Write files with the file-writing tool first, then run each checker as its own command with the full path.

```bash
python3 <skill-dir>/scripts/check_product_doc.py --root .
python3 <skill-dir>/scripts/check_doc_trace.py --root .
python3 <skill-dir>/scripts/check_doc_artifacts.py --artifact-root .agent-doc-skills --doc-kind product --artifact-kind gaps
```

- `check_product_doc.py`: required sections and metadata, vision length (`--max-vision-words`, default 700), 3–5 principles, at least one non-goal, `G-###` outcomes, story priority and `Goal:` lines, requirement IDs and bracketed links, ID format, and leftover placeholders. Full sections are required when `Variant: Full` or `--full`. Use `--only vision` while only the vision exists, and still run `check_doc_trace.py`.
- `check_doc_trace.py`: duplicate or misplaced IDs, dangling citations, stories without goals, retired IDs still cited, and, with an SDD or tests present, P1 coverage.
- Both print failures only plus one summary line; add `--format json` for machine-readable output. Run them before finishing `vision`, `prd`, and `review`, and fix every error. Report remaining warnings with a reason.

## Finish And Hand Off

End with:

- Paths written, each document's status, and what still needs the developer's confirmation (`(proposed — confirm)` items, assumptions, open questions).
- Checker summary lines.
- Next step: suggest the `software-design-doc` skill, if installed, passing the PRD's P1 and P2 requirement IDs and the Technical Questions For Design list (or the open technical points). If the PRD is still Draft, say it should be accepted first; after a vision, the next step is the PRD.
- Recommended edits to sibling documents (for example an SDD section whose `Covers:` line should cite a new requirement, or an ADR to propose with the `architecture-decision-record` skill) as recommendations only.

## Resources

- [references/question-bank.md](references/question-bank.md): interview prompts by section, techniques, PRD clarification ranking, plain-text format.
- [references/vision-template.md](references/vision-template.md) and [references/prd-template.md](references/prd-template.md): document skeletons.
- [references/principles-and-antipatterns.md](references/principles-and-antipatterns.md): principle tests, stability rules, anti-pattern checklists.
- [references/review-report-template.md](references/review-report-template.md): dated review report.
- [references/doc-tree-conventions.md](references/doc-tree-conventions.md): shared ID, citation, status, and safety rules.
- [scripts/check_product_doc.py](scripts/check_product_doc.py), [scripts/check_doc_trace.py](scripts/check_doc_trace.py), [scripts/check_doc_artifacts.py](scripts/check_doc_artifacts.py): bundled checkers.
