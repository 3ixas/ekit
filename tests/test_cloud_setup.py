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
    def test_installs_the_instructions_and_leaves_skills_to_the_plugin(self) -> None:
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
                    self.assertEqual(list((home / ".claude" / "skills").glob("*/SKILL.md")), [])
                    self.assertIn("`ekit:verify`", (home / ".claude" / "rules" / "elias-agent-skills.md").read_text(encoding="utf-8"))
                    installed = (home / ".claude" / "rules" / "ekit-shared-instructions.md").read_text(encoding="utf-8")
                    rules = (CONFIG / "claude-cloud-rules.md").read_text(encoding="utf-8")
                    shared = (CONFIG / "AGENTS.md").read_text(encoding="utf-8")
                    self.assertEqual(installed, f"{rules}\n{shared}")
                    self.assertFalse(os.path.lexists(home / ".claude" / "CLAUDE.md"))

    def test_fails_when_the_sync_cannot_run(self) -> None:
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

    def test_installs_the_same_actionlint_as_ci(self) -> None:
        pin = re.compile(r"actionlint/releases/download/\S+\.tar\.gz|\b[0-9a-f]{64}\b")
        setup = pin.findall((REPOSITORY_ROOT / "scripts" / "cloud-setup.sh").read_text(encoding="utf-8"))
        workflow = pin.findall((REPOSITORY_ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8"))
        self.assertEqual(len(setup), 2, setup)
        self.assertEqual(setup, workflow)


if __name__ == "__main__":
    unittest.main()
