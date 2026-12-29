# -*- coding: utf-8 -*-
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "git_merge_ttb.py"
FIXTURES = ROOT / "test_ttbs"


def git(repo, *args):
    subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class GitMergeTtbCliTests(unittest.TestCase):
    def make_repo(self, master_fixture):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        repo = Path(temp.name)
        (repo / "timetables").mkdir()

        git(repo, "init", "-q", "-b", "master")
        git(repo, "config", "user.name", "Test User")
        git(repo, "config", "user.email", "test@example.com")
        shutil.copyfile(FIXTURES / "fork.ttb", repo / "timetables" / "test.ttb")
        git(repo, "add", "timetables/test.ttb")
        git(repo, "commit", "-q", "-m", "Initial version")

        git(repo, "checkout", "-q", "-b", "dev")
        shutil.copyfile(FIXTURES / "dev.ttb", repo / "timetables" / "test.ttb")
        git(repo, "add", "-u")
        git(repo, "commit", "-q", "-m", "Development version")

        git(repo, "checkout", "-q", "master")
        shutil.copyfile(FIXTURES / master_fixture, repo / "timetables" / "test.ttb")
        git(repo, "add", "-u")
        git(repo, "commit", "-q", "-m", "Master modified version")
        git(repo, "checkout", "-q", "dev")
        return repo

    def run_cli(self, repo):
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--soft",
                "--ttb-path",
                "timetables",
                "dev",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def test_compatible_changes_are_merged(self):
        repo = self.make_repo("master_pass.ttb")
        result = self.run_cli(repo)

        self.assertEqual(result.returncode, 0, result.stderr)
        merged = (repo / "timetables" / "merge_test_test.ttb").read_bytes()
        self.assertIn(b"Fontay Depot", merged)
        self.assertNotIn(
            b"1L04;Ligne 1: Chateau de Vincennes to La Defense", merged
        )
        self.assertFalse(merged.endswith(b"\x00,"))
        self.assertNotIn(b"\r", merged)

    def test_conflicting_changes_are_reported(self):
        repo = self.make_repo("master.ttb")
        result = self.run_cli(repo)

        self.assertEqual(result.returncode, 1, result.stderr)
        report = (repo / "mr_check_output" / "mr-result.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("**Merge Conflicts Found**", report)
        self.assertFalse((repo / "timetables" / "merge_test_test.ttb").exists())


if __name__ == "__main__":
    unittest.main()
