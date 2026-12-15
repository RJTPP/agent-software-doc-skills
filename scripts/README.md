# scripts

Operational notes for repository helper scripts.

## `count_text_size.py`

Count `chars`, `words`, and `lines` for one or more files, with optional Markdown heading breakdown.

Examples:

```bash
python3 scripts/count_text_size.py README.md
python3 scripts/count_text_size.py skills/software-design-doc/SKILL.md --by-heading
python3 scripts/count_text_size.py --format json README.md
cat README.md | python3 scripts/count_text_size.py -
python3 scripts/count_text_size.py --glob "**/*.md"
python3 scripts/count_text_size.py --version
```

Repository tool only; no skill bundles a copy.

## `check_doc_artifacts.py`

Check dated Markdown artifact history for a document kind. This checks existence,
filenames, and readability; content and current-run output must be checked separately.

```bash
python3 scripts/check_doc_artifacts.py --artifact-root .agent-doc-skills --doc-kind sdd --artifact-kind gaps
python3 scripts/check_doc_artifacts.py --artifact-root .agent-doc-skills --doc-kind adr --artifact-kind gaps
```

The canonical script is duplicated into the skills listed in `sync-map.json`.

## `check_doc_trace.py`

Check IDs and citations across a project's vision, PRD, SDD, and ADRs, following
`shared/doc-tree-conventions.md`. Prints failures only, then one summary line.

```bash
python3 scripts/check_doc_trace.py --root path/to/project
python3 scripts/check_doc_trace.py --root path/to/project --since-baseline      # suspect SDD sections
python3 scripts/check_doc_trace.py --root path/to/project --tests "tests/**/*.py"  # P1 requirements without a named test
python3 scripts/check_doc_trace.py --root path/to/project --coverage-table       # Markdown coverage table
python3 scripts/check_doc_trace.py --root path/to/project --format json
```

Exit codes: 0 clean (warnings allowed unless `--strict`), 1 errors, 2 bad arguments.

## `check_skill_frontmatter.py`

Repository-only check that every `skills/*/SKILL.md` has valid frontmatter, stays under
500 body lines, links only to files that exist, ships `agents/openai.yaml`, and keeps
evals outside the installed folder.

```bash
python3 scripts/check_skill_frontmatter.py
```

## `run_trigger_evals.py`

Repository-only. Installs all skills into a temporary project and checks, with the Claude
Code CLI, that each query in `evals/<skill>/trigger-evals.json` triggers the right skill or
none. Uses model calls from your account; run it after changing a skill description.

```bash
python3 scripts/run_trigger_evals.py --model sonnet
python3 scripts/run_trigger_evals.py --skill product-doc --model opus
```

## Shared files

Canonical copies live in `scripts/` and `shared/`; `scripts/sync-map.json` lists where each
is duplicated so installed skills stay self-contained. After changing a shared file, update
its `Version`/`Synced-On` header (scripts), then:

```bash
python3 scripts/sync_duplicated_scripts.py --map scripts/sync-map.json
python3 scripts/sync_duplicated_scripts.py --map scripts/sync-map.json --check
```

## `sync_duplicated_scripts.py`

Synchronize duplicated files from canonical source paths.

Examples:

```bash
# One-off explicit source/destination(s)
python3 scripts/sync_duplicated_scripts.py --src scripts/check_doc_trace.py --dst skills/software-design-doc/scripts/check_doc_trace.py

# One-off drift check
python3 scripts/sync_duplicated_scripts.py --src scripts/check_doc_trace.py --dst skills/software-design-doc/scripts/check_doc_trace.py --check --verify-hash
```

JSON map mode:

```bash
python3 scripts/sync_duplicated_scripts.py --map scripts/sync-map.json
python3 scripts/sync_duplicated_scripts.py --map scripts/sync-map.json --check
```

Map format (array or `{ "entries": [...] }`):

```json
[
  {
    "source": "scripts/check_doc_trace.py",
    "destinations": ["skills/software-design-doc/scripts/check_doc_trace.py"]
  }
]
```

Maintenance:

- Keep duplicated copies byte-identical.
- When the duplicated script changes, update `Version` and `Synced-On` headers in both copies.
