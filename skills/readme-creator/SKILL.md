---
name: readme-creator
description: Creates, rewrites, reviews and visually redesigns a project's README. Use when someone asks to write, improve, shorten, restructure or update a README, asks what to cut or move or how it reads to a newcomer, wants a clearer title, tagline, introduction or quick start, has outdated versions or install commands in it, or wants mockups, a screenshot, image or diagram chosen, cropped or added, or a social preview or social card to match. Use it also when the answer is only advice or a description, such as wording for a GitHub social card, or a change to a single sentence. Not for reading a README to answer a question, fixing a failing install, or writing other documents such as a contributing guide, changelog or docs site.
license: MIT
metadata:
  author: RJTPP
  version: 1.0.0
---

# README Creator

Help a first-time visitor recognise a problem they have, see what this project does about it and take the next useful step. Give the project its own voice. A terminal transcript can do as much work as a beautiful screenshot.

## Start where the user is

Match the size of the intervention to the request. A better opening might be the entire job. Preserve a distinctive voice, working examples, important caveats, attribution and links people already use.

- **Discussion or critique.** Explain what a visitor sees first, where they might hesitate and which change would help most. Illustrate it with a concrete edit. Leave files alone.
- **Mockup or comparison.** Keep drafts and assets outside the checkout. Show the result, explain the tradeoff and recommend a direction. If the user wants to see it first, wait there.
- **Create or edit.** Work directly on the requested README and its necessary assets when authorised. Apply an approved direction faithfully. No need to repeat an exploration the user already completed. Stay inside the part they named. The opening means the title, introduction, first visual and first links. If the sentence that explains the project sits under a later heading such as About, it belongs to the opening, so move it up. Leave the sections below it word for word and suggest other improvements in the reply. If a notice or introduction has to move up, take only that text. Remove a heading only when the move leaves it empty, along with its contents entry, and tell the user because other pages may link to it.
- **Everything else in the project.** Leave code, package metadata, translated READMEs and other documents alone unless asked. Suggest changes to them in the reply. When the README has translations, read them as well and say which need the same change.
- **Unclear request.** "Improve our README" could mean any of these. Propose first. Show the new opening in chat, list the other changes you'd make and ask for one go-ahead. Add another question only if the answer would change the proposal. A request to write, rewrite, fix or add something specific is already a go-ahead.

These are common requests, not required stages. Follow a change of direction mid-conversation. A request for an opinion on a choice doesn't cancel an approved direction.

## Find the story

Read the existing README and look at what people actually use. A release artifact, a working screen, a package entry point, a command's help text or an example can tell you more than a feature list. Use product and design documents if they help explain the audience or purpose. This skill works without them.

Decide who arrives first and what they want to do. For a tool with both operators and end users, make the routes obvious. Ask only when a missing decision would materially change the presentation. If the audience is clear, make a choice and show it.

Distinguish what someone can use today from what exists only on a branch or in a plan. Check promises about platforms, installation, licensing and performance against relevant evidence. If the project is archived or replaced by another, say so at the top and link to the successor. Omit unsupported selling points. Mention consequential uncertainty to the user without littering the README with editorial notes.

## Design the opening

Try reading only the title, first sentence, first visual and first link. Together they should answer “What can I do here?” and “Where do I start?” Cut any element that merely repeats its neighbour.

- Lead with a concrete action or result. If a tagline is evocative, follow it with a plain explanation. If the name and example already explain the project, skip the tagline.
- Pick the strongest evidence. Show a useful state with legible content, a small input and its output, or the result of a reproducible experiment. Inspect the actual crop. A dashboard dominated by charts can make a publishing tool look like an analytics product.
- Put the main action where interest peaks. A download, a short command or an interactive example often earns that place. Give source builds and advanced configuration a clear route further down.
- When readers arrive with different goals, put a short row of links under the introduction. Include the first action, such as a download, install section or demo. A row of community links alone doesn't help someone start.
- Let the existing visual identity guide alignment, colour and tone. A centred icon, badges or a banner must earn their space. Check that live badges load and show a real value. Keep essential words and links usable without images.
- Place sponsors, long language lists and a table of contents after the introduction and first action. Preserve sponsor wording and links, and tell the user if you move them.
- Read the repository description alongside the opening. GitHub's mobile site shows it before the README. If the two disagree, suggest a new description and leave the setting to the user.

For alternative openings, concrete copy edits and examples across project types, see [Presentation choices](references/presentation.md). When comparing options, vary something readers will notice, such as the task shown or the order of the demonstration and installation. Explain what each option makes easier.

## Carry the reader to a first result

Use a small, believable task throughout. Give the prerequisite that matters, the shortest supported path, and a recognisable sign of success. If installation differs between a release and a checkout, label the paths. Keep a limitation beside the action it affects.

Group the rest by questions readers will ask next. Prefer one worked example over several claims about ease of use. Link deeper material where it becomes useful. Collapse reference lists, troubleshooting and alternative platforms in `<details>` when they interrupt the main path. Put a blank line after `</summary>` so the Markdown inside renders. Keep the main path and any safety warning visible. Keep enough context to get started even if someone never opens a second document. Suggest missing guides separately unless the user asked for them.

## See what readers will see

For visual work, use [Rendering and assets](references/visuals.md) to capture, render and inspect the proposed README. That reference also covers where new images go, optional social cards and repository descriptions. Keep publication and repository settings separate from file edits.

Check relevant links, fragments, commands and image paths from the README's actual location. Test examples in a disposable environment where feasible. Inspect unfamiliar scripts before running them. Use fictional data and keep private material out of captures. Keep previews on the user's machine. Ask before uploading one anywhere, including a private hosted page.

Revisit the first screen after rendering. If the text is too small, the key action is buried or an image repeats the next section, change the composition and look again. With no renderer, offer the Markdown and make the visual limitation clear.

Return what the user can evaluate immediately. Lead with the preview, proposed copy or completed edit. Briefly explain the main design choice and any checks you couldn't perform. After writing a README or changing its opening, say whether the repository description still fits. If you can't see it, say so and offer one sentence the user could use. A description in a package file is a different text. No score, trace report or prescribed section list is needed.
