#!/bin/sh
# Usage: setup.sh <target-dir>
# Copies this fixture's repo/ into <target-dir> and commits it as the first commit.
# Run it outside any existing git repository, for example under $TMPDIR.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
target=${1:?usage: setup.sh <target-dir>}
mkdir -p "$target"
cp -R "$here/repo/." "$target/"
cd "$target"
git() { command git -c user.name="Fixture Author" -c user.email="fixture@example.invalid" -c commit.gpgsign=false "$@"; }
git init -q
git add -A
git commit -q -m "Jotter 0.3.0 with PRD and SDD"
