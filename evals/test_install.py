"""Exercise install.ps1 with real Codex commands in disposable user configs."""
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/smart-next-steps")
RULE = (ROOT / "evals/routing.md").read_text(encoding="utf-8").strip()


class InstallTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="next setup ")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.config = self.root / "config.toml"
        self.instructions = self.root / "AGENTS.md"

    def install(self, success=True):
        result = subprocess.run(
            ["pwsh", "-NoProfile", "-File", str(ROOT / "install.ps1")],
            cwd=self.root, env={**os.environ, "CODEX_HOME": str(self.root)},
            capture_output=True, encoding="utf-8", errors="replace", timeout=90,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertFalse((self.root / ".smart-next-steps-install.lock").exists())

    def test_clean(self):
        self.install()
        for src in (ROOT / SKILL).rglob("*"):
            if src.is_file():
                self.assertEqual(src.read_bytes(), (self.root / src.relative_to(ROOT)).read_bytes())
        self.assertEqual(self.instructions.read_text(encoding="utf-8").strip(), RULE)
        settings = tomllib.loads(self.config.read_text(encoding="utf-8"))
        self.assertIs(settings["features"]["host_skills_read"], True)
        self.assertIs(settings["features"]["pathless_host_skills"], True)

    def test_preserve_and_repeat(self):
        old = "## Quy ước riêng\n\nGiữ dấu tiếng Việt."
        self.instructions.write_text(old, encoding="utf-8")
        config = '[features]\nhost_skills_read = false\n[windows]\nsandbox = "unelevated"\n'
        self.config.write_text(config, encoding="utf-8")
        entry = self.root / SKILL / "SKILL.md"
        entry.parent.mkdir(parents=True)
        custom = "---\nname: smart-next-steps\n---\nPersonal edits"
        entry.write_text(custom, encoding="utf-8")
        self.install()
        snapshot = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        self.install()
        self.assertEqual(snapshot, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()})
        self.assertEqual(entry.read_text(encoding="utf-8"), custom)
        self.assertEqual(self.instructions.read_text(encoding="utf-8").strip(), old + "\n\n" + RULE)
        settings = tomllib.loads(self.config.read_text(encoding="utf-8"))
        self.assertEqual(settings["windows"]["sandbox"], "unelevated")
        self.assertIs(settings["features"]["host_skills_read"], True)
        self.assertIs(settings["features"]["pathless_host_skills"], True)
        for original, previous in [(self.config, config), (self.instructions, old)]:
            backup, = self.root.glob(original.name + ".before-smart-next-*")
            self.assertEqual(backup.read_text(encoding="utf-8"), previous)

    def test_override(self):
        override = self.root / "AGENTS.override.md"
        override.write_text("Custom", encoding="utf-8")
        self.instructions.write_text("Default", encoding="utf-8")
        self.install()
        self.assertEqual(self.instructions.read_text(encoding="utf-8"), "Default")
        self.assertEqual(override.read_text(encoding="utf-8").strip(), "Custom\n\n" + RULE)

    def test_conflict(self):
        target = self.root / SKILL
        target.mkdir(parents=True)
        other = target / "SKILL.md"
        other.write_text("---\nname: something-else\n---", encoding="utf-8")
        self.install(success=False)
        self.assertFalse(self.instructions.exists())
        self.assertFalse(self.config.exists())
        self.assertIn("something-else", other.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
