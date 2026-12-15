"""Tests for scripts/check_doc_artifacts.py output."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_doc_artifacts.py"


class ArtifactOutput(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="artifacts-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def run_check(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--artifact-root", str(self.dir),
                               "--doc-kind", "adr", "--artifact-kind", "gaps"], capture_output=True, text=True)

    def test_clean_history_prints_only_a_summary(self) -> None:
        target = self.dir / "adr" / "gaps"
        target.mkdir(parents=True)
        (target / "2026-12-15.md").write_text("# Report\n", encoding="utf-8")
        result = self.run_check()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(result.stdout.strip().splitlines()), 1)

    def test_failures_are_printed(self) -> None:
        (self.dir / "adr" / "gaps").mkdir(parents=True)
        (self.dir / "adr" / "gaps" / "notes.md").write_text("x", encoding="utf-8")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stdout)


if __name__ == "__main__":
    unittest.main()
