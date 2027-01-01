"""Tests for install.sh, run against temporary folders only."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = Path("references/sources.local.md")


@unittest.skipUnless(shutil.which("bash"), "bash is required")
class LocalSourcesSurviveUpdates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        # Install from a copy, because symlink mode may write into the clone.
        self.clone = base / "clone"
        shutil.copytree(ROOT, self.clone, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.project = base / "project"
        self.project.mkdir()
        self.installed = self.project / ".claude/skills/canon-scout"

    def install(self, mode: str) -> None:
        subprocess.run(
            ["bash", str(self.clone / "install.sh"), "--claude", "--target", str(self.project), mode, "--force"],
            check=True,
            capture_output=True,
            stdin=subprocess.DEVNULL,
        )

    def test_copy_over_copy_keeps_local_sources(self):
        self.install("--copy")
        (self.installed / OVERLAY).write_text("my source\n")
        (self.installed / "SKILL.md").write_text("old version")
        self.install("--copy")
        self.assertEqual((self.installed / OVERLAY).read_text(), "my source\n")
        current = (self.clone / "skills/canon-scout/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual((self.installed / "SKILL.md").read_text(encoding="utf-8"), current)

    def test_symlink_over_copy_keeps_local_sources(self):
        self.install("--copy")
        (self.installed / OVERLAY).write_text("my source\n")
        self.install("--symlink")
        self.assertTrue(self.installed.is_symlink())
        self.assertEqual((self.installed / OVERLAY).read_text(), "my source\n")

    def test_symlink_over_copy_never_overwrites_sources_in_the_clone(self):
        self.install("--copy")
        (self.installed / OVERLAY).write_text("from the copy\n")
        (self.clone / "skills/canon-scout" / OVERLAY).write_text("from the clone\n")
        self.install("--symlink")
        self.assertEqual((self.installed / OVERLAY).read_text(), "from the clone\n")
        kept = self.installed.parent / "canon-scout.sources.local.md"
        self.assertEqual(kept.read_text(), "from the copy\n")

    def test_a_first_copy_does_not_take_sources_from_the_clone(self):
        (self.clone / "skills/canon-scout" / OVERLAY).write_text("private to the clone\n")
        self.install("--copy")
        self.assertFalse((self.installed / OVERLAY).exists())


if __name__ == "__main__":
    unittest.main()
