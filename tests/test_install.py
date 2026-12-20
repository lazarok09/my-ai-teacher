import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL_SCRIPT = REPO_ROOT / "install.sh"


class TestMultiHarnessInstaller(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.fake_home = Path(self.tmpdir.name) / "home"
        self.fake_home.mkdir()

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def _run_installer(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HOME"] = str(self.fake_home)
        env.pop("DESIRA_DB", None)
        return subprocess.run(
            ["bash", str(INSTALL_SCRIPT), "--home", str(self.fake_home), *args],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def test_install_all_targets_and_bootstrap_sqlite(self) -> None:
        res = self._run_installer("--target", "all")
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

        cli_bin = self.fake_home / ".local" / "bin" / "desira"
        agy_plugin = self.fake_home / ".gemini" / "config" / "plugins" / "desira"
        agents_skill = self.fake_home / ".agents" / "skills" / "desira"
        claude_skill = self.fake_home / ".claude" / "skills" / "desira"
        cursor_skill = self.fake_home / ".cursor" / "skills" / "desira"
        db_file = self.fake_home / ".local" / "share" / "desira" / "tutor.db"

        for p in (cli_bin, agy_plugin, agents_skill, claude_skill, cursor_skill):
            self.assertTrue(p.is_symlink(), f"Expected symlink at {p}")
            self.assertTrue(p.exists(), f"Broken symlink at {p}")

        self.assertTrue((agy_plugin / "plugin.json").is_file())
        self.assertTrue((agents_skill / "SKILL.md").is_file())
        self.assertTrue((claude_skill / "SKILL.md").is_file())
        self.assertTrue((cursor_skill / "SKILL.md").is_file())
        self.assertTrue(db_file.is_file(), f"SQLite DB not initialized at {db_file}")

        # Verify installed CLI works from outside repo root
        env = os.environ.copy()
        env["HOME"] = str(self.fake_home)
        env.pop("DESIRA_DB", None)
        status_proc = subprocess.run(
            [str(cli_bin), "status"],
            cwd=str(self.fake_home),
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        self.assertEqual(status_proc.returncode, 0, msg=status_proc.stderr)
        payload = json.loads(status_proc.stdout)
        self.assertEqual(payload["db_path"], str(db_file))
        self.assertEqual(payload["due_cards_count"], 0)

    def test_install_single_target_is_scoped(self) -> None:
        res = self._run_installer("--target", "claude")
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

        self.assertTrue((self.fake_home / ".local" / "bin" / "desira").is_symlink())
        self.assertTrue((self.fake_home / ".claude" / "skills" / "desira").is_symlink())
        self.assertFalse((self.fake_home / ".gemini" / "config" / "plugins" / "desira").exists())
        self.assertFalse((self.fake_home / ".cursor" / "skills" / "desira").exists())

    def test_uninstall_removes_symlinks_without_deleting_sqlite_data(self) -> None:
        res = self._run_installer("--target", "all")
        self.assertEqual(res.returncode, 0, msg=res.stderr)

        db_file = self.fake_home / ".local" / "share" / "desira" / "tutor.db"
        self.assertTrue(db_file.is_file())

        unres = self._run_installer("--uninstall")
        self.assertEqual(unres.returncode, 0, msg=unres.stderr + unres.stdout)

        self.assertFalse((self.fake_home / ".local" / "bin" / "desira").exists())
        self.assertFalse((self.fake_home / ".gemini" / "config" / "plugins" / "desira").exists())
        self.assertFalse((self.fake_home / ".agents" / "skills" / "desira").exists())
        self.assertFalse((self.fake_home / ".claude" / "skills" / "desira").exists())
        self.assertFalse((self.fake_home / ".cursor" / "skills" / "desira").exists())
        # Preserves user's study history DB!
        self.assertTrue(db_file.is_file())


if __name__ == "__main__":
    unittest.main()
