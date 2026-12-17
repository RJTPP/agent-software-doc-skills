# Agent Software Doc Skills

**Plan a product, document how it works and show people what they can do with it.** These skills work in Claude Code, OpenAI Codex, and any tool that supports the [Agent Skills](https://agentskills.io/specification) format.

```text
product-doc                  software-design-doc           architecture-decision-record
vision.md ──► prd.md  ──►  SDD (plan) ──► build ──► SDD (as-built)
                                            │              ▲
                                            └──►  ADRs  ───┘
```

| Skill | Writes | Use it to |
| --- | --- | --- |
| [product-doc](skills/product-doc) | `docs/product/vision.md`, `docs/product/prd.md` | Capture what you want to build and why through a short interview, then turn it into a PRD with numbered requirements |
| [software-design-doc](skills/software-design-doc) | `docs/sdd/` | Plan how the PRD will be built, document existing code, check whether the design has drifted, and sync it to as-built† |
| [architecture-decision-record](skills/architecture-decision-record) | `docs/adr/` | Record why each important technical choice was made, and replace old decisions without losing history |
| [readme-creator](skills/readme-creator) | Project README and supporting visuals | Give first-time visitors a clear introduction, a useful demonstration and a way to get started |

† Loosely inspired by IEEE 1016. See [Standards and Copyright Notice](#standards-and-copyright-notice).

## How the Documents Fit Together

**For a README**, start with `readme-creator` on its own. It can use the project's code, examples and existing docs. Ask for a visual comparison before editing, a quick critique or a direct rewrite. A desktop app might open with a screenshot. A command-line tool might show a command and its output.

**For planning and engineering**, the other three skills link documents by ID.

- **Vision**: your intent. One page: why the product exists, who it is and isn't for, how it should feel, your principles, what you refuse to build, and what success looks like (`G-001`). No features, dates, or numbers, so it stays true.
- **PRD**: the contract for a release. Stories (`US-001`), requirements (`FR-001`, `NFR-001`), and success criteria (`SC-001`), each with an ID that never changes meaning.
- **SDD**: how the system is built. Every section says which requirements it covers (`Covers: FR-001`) and which decisions it relies on (`Decisions: ADR-0001`). It starts as the plan and, after the build, is synced to match the code.
- **ADRs**: why one choice was made, and which requirements drove it (`Drivers: FR-001`). Never rewritten: a new decision replaces an old one.

Because the IDs link everything, a bundled checker can tell you which design sections are out of date after a requirement changes, which requirements nothing covers, and which P1 requirements have no test. The full rules are in [shared/doc-tree-conventions.md](shared/doc-tree-conventions.md), and the design behind the set is in [docs/skill-tree-design.md](docs/skill-tree-design.md).

You can start anywhere. For a new idea, start with the vision. For existing code, start with the SDD (it can be written from the code), then record past decisions as ADRs, and write the vision and PRD when you need them.

## Install

**Let your agent do it.** Paste this into Claude Code, Codex, Cursor or any other agent:

```text
Install all the skills from https://github.com/RJTPP/agent-software-doc-skills for all my projects.
```

Or install them yourself:

**Claude Code** (as a plugin, all four skills):

```bash
claude plugin marketplace add RJTPP/agent-software-doc-skills
claude plugin install software-doc-skills@software-doc-skills
```

**Any other tool**, with the [skills](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills add https://github.com/RJTPP/agent-software-doc-skills --skill '*' --global --yes
```

Leave out `--global` to install for the current project only. To install one skill, replace `'*'` with its name, such as `product-doc`.

**OpenAI Codex**, with the `$skill-installer` skill:

```text
$skill-installer install all skills from RJTPP/agent-software-doc-skills
```

## Usage

Ask in your own words. For example, try one of these requests.

| You say | Skill and mode | Result |
| --- | --- | --- |
| "Show me two ways to open our README for a first-time visitor. Leave the repo alone." | `readme-creator` | Two proposals and a recommendation |
| "Rewrite the README around the example in our quick start." | `readme-creator` | An updated README with a worked example |
| "Help me write down what this app is for." | `product-doc` vision | A short interview, then a one-page vision for you to confirm |
| "Write the PRD for the first release." | `product-doc` prd | A Lite PRD from the vision (say "full PRD" for NFRs, metrics, and more) |
| "Does our PRD still match the vision?" | `product-doc` review | A dated report; documents unchanged |
| "Plan how we'll build this PRD." | `software-design-doc` draft | A Lite SDD (say "full" for larger systems) |
| "Document the architecture of this repo." | `software-design-doc` draft | An SDD written from the code |
| "Is our design doc out of date?" | `software-design-doc` drift-check | A dated drift report |
| "Update the SDD to match the code." | `software-design-doc` sync | The SDD brought to as-built |
| "Record why we chose SQLite." | `architecture-decision-record` draft | One ADR and an index row |
| "We changed our mind about ADR 7." | `architecture-decision-record` supersede | A new ADR; the old one stays, marked Superseded |

Reports are kept apart from your documents, in `.agent-doc-skills/<product|sdd|adr>/`.

### Checks

The three planning and engineering skills run their own structure checkers and a shared trace check. `readme-creator` ships no script. The agent previews the README and tries its links and examples as part of the work. To check links between engineering documents, run the script from any of the three linked skills.

```bash
python3 <skill-dir>/scripts/check_doc_trace.py --root .                              # broken or missing links between documents
python3 <skill-dir>/scripts/check_doc_trace.py --root . --since-baseline             # design sections whose requirements changed
python3 <skill-dir>/scripts/check_doc_trace.py --root . --tests "tests/**/*.py"      # P1 requirements no test names
```

They print only problems and one summary line, and need Python 3.9+ with no extra packages. Naming a requirement in a test (`test_fr_004_rejects_empty_upload`) is optional; it lets the checker show test coverage.

## Upgrading From 0.x

Version 1.0.0 redesigns `software-design-doc` and adds `product-doc`. Existing installs update in place.

- **SDDs from 0.4 and earlier** used a longer multi-file layout (`01-introduction.md` to `16-design-decisions-locked.md`). Ask: "Convert our SDD to the new layout." The skill moves the content that is still correct into the new Lite or Full shape and removes the old files. Review the result as a normal change.
- **Drift baselines** are unchanged: the SDD's `Doc Baseline Commit` still works, and drift checks now also watch `docs/product/`.
- **ADRs** stay valid as they are. New and edited ADRs gain a `Drivers:` line; accepted ADRs are now frozen except for their status.
- **Modes**: the SDD skill's modes are now `draft`, `review`, `drift-check`, and `sync` (previously `draft+review`, `draft-only`, `review-only`, `drift-check`). The ADR skill's modes are unchanged.

## Standards and Copyright Notice

- The templates, checklists, and workflows here are independently authored. `software-design-doc` is loosely inspired by concepts from IEEE 1016-2009.
- This repository does not include IEEE standard text, figures, or tables, and is not a substitute for the official standard or evidence of conformance to it.
- IEEE standards are copyrighted by IEEE; use a properly licensed copy when you need normative wording. "IEEE" and related marks are trademarks of IEEE.
- Official page: [IEEE Std 1016-2009](https://standards.ieee.org/ieee/1016/4502/). See [NOTICE](NOTICE) for the third-party notice.

## License

[MIT](LICENSE)
