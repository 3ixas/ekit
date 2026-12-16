from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONFIG = REPOSITORY_ROOT / "config"


class CloudSetupTests(unittest.TestCase):
    @unittest.skipIf(os.geteuid() == 0, "as root the script also installs system packages")
    def test_installs_every_skill_and_the_shared_instructions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            environment = {"HOME": str(home), "PATH": os.environ["PATH"], "LANG": "C.UTF-8"}
            for attempt in ("first run", "run again"):
                with self.subTest(attempt):
                    result = subprocess.run(
                        ["bash", str(REPOSITORY_ROOT / "scripts" / "cloud-setup.sh")],
                        capture_output=True, text=True, timeout=120, env=environment, cwd=home,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    expected = {path.parent.name for path in (REPOSITORY_ROOT / "skills").glob("*/*/SKILL.md")}
                    self.assertEqual({path.parent.name for path in (home / ".claude" / "skills").glob("*/SKILL.md")}, expected)
                    installed = (home / ".claude" / "rules" / "ekit-shared-instructions.md").read_text(encoding="utf-8")
                    rules = (CONFIG / "claude-cloud-rules.md").read_text(encoding="utf-8")
                    shared = (CONFIG / "AGENTS.md").read_text(encoding="utf-8")
                    self.assertEqual(installed, f"{rules}\n{shared}")
                    self.assertFalse(os.path.lexists(home / ".claude" / "CLAUDE.md"))

    def test_fails_when_the_skills_cannot_be_installed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            (home / ".agents").write_text("in the way\n", encoding="utf-8")
            result = subprocess.run(
                ["bash", str(REPOSITORY_ROOT / "scripts" / "cloud-setup.sh")],
                capture_output=True, text=True, timeout=120, cwd=home,
                env={"HOME": str(home), "PATH": os.environ["PATH"], "LANG": "C.UTF-8"},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((home / ".claude" / "rules" / "ekit-shared-instructions.md").exists())


class ProjectInstructionsTests(unittest.TestCase):
    def test_coordinator_rules_fit_and_name_real_skills(self) -> None:
        text = (CONFIG / "claude-project-instructions.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text), 16_000, "the documented limit for project instructions")
        skills = {path.parent.name for path in (REPOSITORY_ROOT / "skills").glob("*/*/SKILL.md")}
        named = set(re.findall(r"`((?:implement|grill|to)(?:-[a-z]+)*)`", text))
        self.assertTrue(named)
        self.assertEqual(named - skills, set())


if __name__ == "__main__":
    unittest.main()
