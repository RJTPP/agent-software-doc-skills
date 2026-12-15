#!/usr/bin/env python3
"""Check that the right skill triggers for realistic requests.

Repository tool only. Installs every skill into a temporary project, sends each query in
evals/<skill>/trigger-evals.json to `claude -p`, and records which skill (if any) the model
invokes first. Nothing is written to this repository or to user settings.

Requires the Claude Code CLI and a logged-in account; uses model calls.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

ALLOWED_TOOLS = "Skill,Read,Glob,Grep"


def load_queries(evals_dir: Path, skills: list[str]) -> list[dict[str, Any]]:
    queries: list[dict[str, Any]] = []
    for skill in skills:
        path = evals_dir / skill / "trigger-evals.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("queries", [])
        for item in items:
            queries.append({"skill": skill, "query": item["query"], "should_trigger": bool(item["should_trigger"])})
    return queries


def build_project(skills_dir: Path, skills: list[str]) -> Path:
    project = Path(tempfile.mkdtemp(prefix="trigger-evals-"))
    for skill in skills:
        shutil.copytree(skills_dir / skill, project / ".claude" / "skills" / skill)
    (project / "README.md").write_text("# Sample project\n\nA small sample project.\n", encoding="utf-8")
    return project


def skill_from_event(event: dict[str, Any], skills: list[str]) -> str | None:
    """Return the skill a tool_use event invokes through the Skill tool.

    Reading a SKILL.md does not count: a model may read it as ordinary repository content.
    """
    message = event.get("message") or {}
    for block in message.get("content") or []:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        name, args = block.get("name"), block.get("input") or {}
        if name == "Skill":
            raw = str(args.get("skill") or args.get("command") or "")
            for skill in skills:
                if raw.split(":")[-1] == skill:
                    return skill
    return None


def count_tool_uses(event: dict[str, Any]) -> int:
    content = (event.get("message") or {}).get("content") or []
    return sum(1 for b in content if isinstance(b, dict) and b.get("type") == "tool_use")


def run_query(item: dict[str, Any], project: Path, skills: list[str], model: str | None,
              timeout: int, max_tools: int) -> dict[str, Any]:
    cmd = ["claude", "-p", item["query"], "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config",
           "--allowedTools", ALLOWED_TOOLS, "--disallowedTools", "Bash,Write,Edit,NotebookEdit,WebFetch,WebSearch"]
    if model:
        cmd += ["--model", model]
    invoked: str | None = None
    tools = 0
    error = ""
    process = subprocess.Popen(cmd, cwd=project, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    timer = threading.Timer(timeout, process.kill)
    timer.start()
    try:
        assert process.stdout is not None
        for line in process.stdout:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "result" and event.get("is_error"):
                error = str(event.get("result"))[:200]
            if event.get("type") != "assistant":
                continue
            invoked = skill_from_event(event, skills)
            tools += count_tool_uses(event)
            if invoked or tools >= max_tools:
                break
    finally:
        timer.cancel()
        process.kill()
        process.wait()
    passed = (invoked == item["skill"]) if item["should_trigger"] else (invoked != item["skill"])
    return {**item, "invoked": invoked, "passed": passed and not error, "error": error}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run trigger evals for every skill with the Claude Code CLI.")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--skill", action="append", default=[], help="Only queries for this skill (repeatable).")
    parser.add_argument("--model", default=None, help="Model alias or ID passed to claude (default: CLI default).")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=120, help="Seconds per query.")
    parser.add_argument("--max-tools", type=int, default=4, help="Stop a query after this many other tool calls.")
    parser.add_argument("--limit", type=int, default=0, help="Only the first N queries (for a quick check).")
    parser.add_argument("--json", default=None, help="Write full results to this file.")
    args = parser.parse_args(argv)

    if shutil.which("claude") is None:
        print("ERROR the Claude Code CLI ('claude') is not installed", file=sys.stderr)
        return 2
    root = Path(args.repo_root).resolve()
    skills = sorted(p.name for p in (root / "skills").iterdir() if (p / "SKILL.md").is_file())
    queries = load_queries(root / "evals", args.skill or skills)
    if args.limit:
        queries = queries[:args.limit]
    project = build_project(root / "skills", skills)
    started = time.time()
    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(
                lambda q: run_query(q, project, skills, args.model, args.timeout, args.max_tools), queries))
    finally:
        shutil.rmtree(project, ignore_errors=True)

    for result in results:
        if result["passed"]:
            continue
        want = result["skill"] if result["should_trigger"] else f"not {result['skill']}"
        extra = f" [{result['error']}]" if result["error"] else ""
        print(f"FAIL want {want:34} got {result['invoked'] or 'none':30} {result['query'][:100]}{extra}")
    for skill in args.skill or skills:
        mine = [r for r in results if r["skill"] == skill]
        if not mine:
            continue
        positives = [r for r in mine if r["should_trigger"]]
        negatives = [r for r in mine if not r["should_trigger"]]
        print(f"{skill}: triggered {sum(r['passed'] for r in positives)}/{len(positives)}, "
              f"held back {sum(r['passed'] for r in negatives)}/{len(negatives)}")
    print(f"trigger evals: {sum(r['passed'] for r in results)}/{len(results)} passed in {time.time() - started:.0f} s")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
