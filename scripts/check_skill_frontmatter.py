#!/usr/bin/env python3
"""Check every skills/*/SKILL.md against the Agent Skills format rules this repo follows.

Repository tool only (not duplicated into skills). Prints failures only, then a summary line.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
MAX_DESCRIPTION = 1024
MAX_BODY_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    """Minimal parser for the flat frontmatter used here (top-level keys plus a metadata block)."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    fields: dict[str, str] = {}
    parent = ""
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        indented = line.startswith((" ", "\t"))
        key, _, value = line.strip().partition(":")
        if not indented:
            parent = key.strip()
            fields[parent] = value.strip()
        else:
            fields[f"{parent}.{key.strip()}"] = value.strip()
    return fields, text[end + 5:]


def check_skill(skill_dir: Path, repo_root: Path) -> list[str]:
    problems: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    rel = skill_md.relative_to(repo_root)
    if not skill_md.is_file():
        return [f"{rel}: missing SKILL.md"]
    parsed = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    if parsed is None:
        return [f"{rel}: missing or unterminated frontmatter"]
    fields, body = parsed
    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != skill_dir.name:
        problems.append(f"{rel}: name '{name}' must match folder '{skill_dir.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        problems.append(f"{rel}: name must be lowercase kebab-case, at most 64 characters")
    if "anthropic" in name or "claude" in name:
        problems.append(f"{rel}: name must not contain 'anthropic' or 'claude'")
    if not description:
        problems.append(f"{rel}: description is required")
    elif len(description) > MAX_DESCRIPTION:
        problems.append(f"{rel}: description is {len(description)} characters (max {MAX_DESCRIPTION})")
    if not fields.get("license"):
        problems.append(f"{rel}: license is required")
    if not fields.get("metadata.version"):
        problems.append(f"{rel}: metadata.version is required")
    body_lines = body.count("\n") + 1
    if body_lines > MAX_BODY_LINES:
        problems.append(f"{rel}: body is {body_lines} lines (max {MAX_BODY_LINES}); move detail to references/")
    for target in LINK_RE.findall(body):
        if "://" in target or target.startswith("mailto:"):
            continue
        if not (skill_dir / target).exists():
            problems.append(f"{rel}: link target not found: {target}")
    openai_yaml = skill_dir / "agents" / "openai.yaml"
    if not openai_yaml.is_file():
        problems.append(f"{skill_dir.relative_to(repo_root)}: missing agents/openai.yaml")
    if (skill_dir / "evals").exists():
        problems.append(f"{skill_dir.relative_to(repo_root)}: evals/ belongs under the repo-level evals/{skill_dir.name}/")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check skill frontmatter, size, links, and layout.")
    parser.add_argument("--repo-root", default=".", help="Repository root (default: current directory).")
    args = parser.parse_args(argv)
    repo_root = Path(args.repo_root).resolve()
    skill_dirs = sorted(p for p in (repo_root / "skills").iterdir() if p.is_dir())
    problems = [problem for skill_dir in skill_dirs for problem in check_skill(skill_dir, repo_root)]
    for problem in problems:
        print(f"ERROR {problem}")
    print(f"frontmatter: {len(problems)} problems in {len(skill_dirs)} skills")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
