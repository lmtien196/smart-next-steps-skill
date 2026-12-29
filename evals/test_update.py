"""Exercise the public updater against a local Git remote and disposable skills."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/smart-next-steps")
URL = "https://github.com/lmtien196/smart-next-steps-skill.git"


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() if p.is_file() else None
            for p in folder.rglob("*")}


class UpdateTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="next update ")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.remote = self.root / "publisher"
        self.remote.mkdir()
        self.source = self.remote / SKILL
        self.account = self.root / "account"
        self.dest = self.account / SKILL
        self.git("init", "-q", "-b", "main")
        shutil.copytree(ROOT / SKILL, self.source)
        for file in self.source.rglob("*"):
            if file.is_file():
                file.write_bytes(file.read_bytes().replace(b"\r\n", b"\n"))
        (self.source / "old.txt").write_text("retired", encoding="utf-8")
        self.publish()
        shutil.copytree(self.source, self.dest)
        (self.source / "old.txt").unlink()
        (self.source / "SKILL.md").write_bytes((self.source / "SKILL.md").read_bytes() + b"\nNew release\n")
        (self.source / "references/new.md").write_bytes(b"new\n")
        self.publish()

    def git(self, *args):
        subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=Test",
                        "-c", "user.email=test@example.org", "-c", "commit.gpgSign=false",
                        *args], cwd=self.remote, check=True)

    def publish(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "test release")

    def update(self, expected, success=True):
        env = {**os.environ, "CODEX_HOME": str(self.account), "GIT_CONFIG_COUNT": "1",
               "GIT_CONFIG_KEY_0": f"url.{self.remote.as_uri()}.insteadOf",
               "GIT_CONFIG_VALUE_0": URL, "GIT_ALLOW_PROTOCOL": "file"}
        result = subprocess.run(
            ["pwsh", "-NoProfile", "-File", str(ROOT / "update.ps1"),
             "-SkillsDir", str(self.dest.parent)], cwd=self.root, env=env,
            encoding="utf-8", errors="replace", capture_output=True, timeout=60)
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, success, log)
        self.assertIn(expected, log)
        self.assertFalse((self.account / ".smart-next-steps-install.lock").exists())

    def test_upgrade_backup_and_repeat(self):
        for file in self.dest.rglob("*"):
            if file.suffix in {".md", ".yaml"}:
                file.write_bytes(file.read_bytes().replace(b"\n", b"\r\n"))
        (self.account / "AGENTS.md").write_bytes(b"My personal instructions")
        (self.account / "config.toml").write_bytes(b"[features]\nhost_skills_read = false\n")
        old = snapshot(self.dest)
        self.update("updated:")
        self.assertEqual(snapshot(self.dest), snapshot(self.source))
        backup, = self.account.glob("smart-next-steps.before-update-*")
        self.assertEqual(snapshot(backup), old)
        before = snapshot(self.account)
        self.update("current:")
        self.assertEqual(before, snapshot(self.account))
        self.assertEqual((self.account / "AGENTS.md").read_bytes(), b"My personal instructions")
        self.assertIn(b"false", (self.account / "config.toml").read_bytes())

    def test_preserve_customizations(self):
        originals = snapshot(self.dest)
        for name, content in [("SKILL.md", b"local"), ("agents/openai.yaml", b"edited"),
                              ("references/design-notes.md", None), (".personal", b"private")]:
            with self.subTest(name=name):
                file = self.dest / name
                if content is None:
                    file.unlink()
                else:
                    file.write_bytes(content)
                before = snapshot(self.account)
                self.update("preserved:")
                self.assertEqual(before, snapshot(self.account))
                if Path(name) in originals:
                    file.write_bytes(originals[Path(name)])
                else:
                    file.unlink()

    def test_missing(self):
        self.dest.rename(self.root / "offline")
        self.update("installed:")
        self.assertEqual(snapshot(self.dest), snapshot(self.source))

    def test_interrupted_update(self):
        self.dest.rename(self.account / ".smart-next-steps-previous")
        self.update("Recovered")
        self.assertEqual(snapshot(self.dest), snapshot(self.source))

    def test_invalid_release(self):
        (self.source / "SKILL.md").write_text("wrong skill", encoding="utf-8")
        self.publish()
        before = snapshot(self.account)
        self.update("Unexpected skill identity", success=False)
        self.assertEqual(before, snapshot(self.account))

    def test_fetch_failure(self):
        self.remote.rename(self.root / "unavailable")
        before = snapshot(self.account)
        self.update("Failed to fetch", success=False)
        self.assertEqual(before, snapshot(self.account))


if __name__ == "__main__":
    unittest.main()
