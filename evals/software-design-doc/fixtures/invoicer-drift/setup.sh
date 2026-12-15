#!/bin/sh
# Usage: setup.sh <target-dir> [--with-report]
# Builds a git history in <target-dir>:
#   1. "Build Invoicer v1": code, vision, PRD, and ADR-0001 from base/ (the SDD baseline).
#   2. "Add SDD": docs/sdd/index.md with Doc Baseline Commit set to commit 1.
#   3. "Store invoices in SQLite, filter by status": files from change/ (code and PRD edits).
# With --with-report, also writes a drift report for today under
# .agent-doc-skills/sdd/drift/ (left uncommitted), as a prior drift-check run would.
# Run it outside any existing git repository, for example under $TMPDIR.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
target=${1:?usage: setup.sh <target-dir> [--with-report]}
report=${2:-}
mkdir -p "$target"
cp -R "$here/base/." "$target/"
cd "$target"
git() { command git -c user.name="Fixture Author" -c user.email="fixture@example.invalid" -c commit.gpgsign=false "$@"; }
git init -q
git add -A
git commit -q -m "Build Invoicer v1"
baseline=$(git rev-parse HEAD)
short=$(git rev-parse --short HEAD)
mkdir -p docs/sdd
sed -e "s/__BASELINE__/$baseline/" -e "s/__PRD_COMMIT__/$short/" "$here/sdd-index.md" > docs/sdd/index.md
git add docs/sdd/index.md
git commit -q -m "Add SDD"
cp -R "$here/change/." "$target/"
git add -A
git commit -q -m "Store invoices in SQLite, filter by status"
if [ "$report" = "--with-report" ]; then
  today=$(date +%F)
  mkdir -p .agent-doc-skills/sdd/drift
  sed -e "s/__BASELINE__/$baseline/g" -e "s/__HEAD__/$(git rev-parse HEAD)/g" -e "s/__DATE__/$today/g" \
    "$here/drift-report.md" > ".agent-doc-skills/sdd/drift/$today.md"
fi
