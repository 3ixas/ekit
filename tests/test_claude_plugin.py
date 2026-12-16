from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))
import skills  # noqa: E402

PLUGIN = REPOSITORY_ROOT / "plugins" / "ekit"
REQUIRE_CLAUDE = os.environ.get("EKIT_REQUIRE_CLAUDE") == "1"
SKILL_TEXT = "---\nname: {0}\ndescription: Use {0}.\n---\n\n# {0}\n\nBody with a rule.\n\n---\n\nAfter the rule.\n"


def make_plugin_repo(root: Path, selected: list[str]) -> None:
    for skill_id in ("alpha", "beta"):
        bundle = root / "skills" / "software-workflows" / skill_id
        (bundle / "agents").mkdir(parents=True)
        (bundle / "references").mkdir()
        (bundle / "SKILL.md").write_text(SKILL_TEXT.format(skill_id), encoding="utf-8")
        (bundle / "NOTICE.txt").write_text("notice\n", encoding="utf-8")
        (bundle / "agents" / "openai.yaml").write_text("codex: only\n", encoding="utf-8")
        (bundle / "references" / "detail.md").write_text("detail\n", encoding="utf-8")
        (bundle / "metadata.json").write_text(json.dumps({"id": skill_id, "invocation": ["automatic"], "role": "either"}), encoding="utf-8")
    (root / "plugins" / "ekit").mkdir(parents=True)
    (root / "plugins" / "ekit" / "cloud-note.md").write_text("> Cloud rules.\n", encoding="utf-8")
    (root / "config").mkdir()
    (root / "config" / "claude-plugin.json").write_text(json.dumps({"schema": 1, "skills": selected}), encoding="utf-8")


class ClaudePluginProjectionTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.target = self.root / "plugins" / "ekit" / "skills"

    def test_packages_only_selected_skills_with_the_note_after_the_frontmatter(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        files = skills.claude_plugin_projection(self.root)
        self.assertEqual(set(files), {"alpha/SKILL.md", "alpha/NOTICE.txt", "alpha/references/detail.md"})
        self.assertEqual(
            files["alpha/SKILL.md"].decode(),
            "---\nname: alpha\ndescription: Use alpha.\n---\n\n> Cloud rules.\n\n"
            "# alpha\n\nBody with a rule.\n\n---\n\nAfter the rule.\n",
        )

    def test_finds_the_frontmatter_by_whole_lines(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        source = self.root / "skills" / "software-workflows" / "alpha" / "SKILL.md"
        for header in ("---\r\nname: alpha\r\n---\r\n", "---\nname: alpha\ndescription: Ends in ---\n--- \n"):
            with self.subTest(header=header):
                source.write_bytes(f"{header}\n# alpha\n".encode())
                packaged = skills.claude_plugin_projection(self.root)["alpha/SKILL.md"].decode()
                self.assertEqual(packaged, f"{header}\n> Cloud rules.\n\n# alpha\n")
        source.write_text("---\nname: alpha\n", encoding="utf-8")
        with self.assertRaisesRegex(skills.CheckError, "unclosed SKILL.md frontmatter"):
            skills.claude_plugin_projection(self.root)

    def test_apply_swaps_a_folder_and_a_file_of_the_same_name(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        source = self.root / "skills" / "software-workflows" / "alpha" / "references" / "swap"
        packaged = self.root / "plugins" / "ekit" / "skills" / "alpha" / "references" / "swap"
        source.mkdir(parents=True, exist_ok=True)
        (source / "a.md").write_text("folder\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        (source / "a.md").unlink()
        source.rmdir()
        source.write_text("file\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        self.assertEqual(packaged.read_text(encoding="utf-8"), "file\n")
        source.unlink()
        source.mkdir()
        (source / "a.md").write_text("folder\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        self.assertEqual((packaged / "a.md").read_text(encoding="utf-8"), "folder\n")
        self.assertEqual(skills.claude_plugin_plan(self.root), {})

    def test_apply_adds_updates_and_removes_then_settles(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        self.assertEqual(set(skills.claude_plugin_apply(self.root).values()), {"add"})
        (self.target / "alpha" / "NOTICE.txt").write_text("edited by hand\n", encoding="utf-8")
        (self.target / "gone").mkdir()
        (self.target / "gone" / "SKILL.md").write_text("old\n", encoding="utf-8")
        self.assertEqual(skills.claude_plugin_plan(self.root), {"alpha/NOTICE.txt": "change", "gone/SKILL.md": "remove"})
        skills.claude_plugin_apply(self.root)
        self.assertEqual((self.target / "alpha" / "NOTICE.txt").read_text(encoding="utf-8"), "notice\n")
        self.assertFalse((self.target / "gone").exists())
        self.assertEqual(skills.claude_plugin_plan(self.root), {})

    def test_rejects_bad_selections(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        config = self.root / "config" / "claude-plugin.json"
        for value, message in (
            ({"schema": 1, "skills": ["missing"]}, "not an active skill: missing"),
            ({"schema": 1, "skills": ["beta", "alpha"]}, "sorted and unique"),
            ({"schema": 1, "skills": []}, "non-empty skills list"),
            ({"schema": 2, "skills": ["alpha"]}, "schema 1"),
        ):
            with self.subTest(value=value):
                config.write_text(json.dumps(value), encoding="utf-8")
                with self.assertRaisesRegex(skills.CheckError, message):
                    skills.claude_plugin_projection(self.root)

    def test_needed_skills_are_packaged_or_listed_as_mac_only(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        metadata = self.root / "skills" / "software-workflows" / "alpha" / "metadata.json"
        metadata.write_text(json.dumps({**json.loads(metadata.read_text(encoding="utf-8")), "dependencies": {"skills": ["beta"], "tools": []}}), encoding="utf-8")
        config = self.root / "config" / "claude-plugin.json"
        for selected, mac_only, message in (
            (["alpha"], {}, r"list them under mac_only: beta \(needed by alpha\)"),
            (["alpha"], {"beta": " "}, "must map each skill to the reason"),
            (["alpha"], ["beta"], "must map each skill to the reason"),
            (["alpha", "beta"], {"beta": "needs the vault"}, "no packaged skill is missing: beta"),
            (["alpha"], {"beta": "needs the vault"}, None),
            (["alpha", "beta"], {}, None),
        ):
            with self.subTest(selected=selected, mac_only=mac_only):
                config.write_text(json.dumps({"schema": 1, "skills": selected, "mac_only": mac_only}), encoding="utf-8")
                if message is None:
                    self.assertEqual({Path(path).parts[0] for path in skills.claude_plugin_projection(self.root)}, set(selected))
                else:
                    with self.assertRaisesRegex(skills.CheckError, message):
                        skills.claude_plugin_projection(self.root)

    def test_refuses_to_write_through_a_symlink(self) -> None:
        make_plugin_repo(self.root, ["alpha"])
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "keep.txt").write_text("keep\n", encoding="utf-8")
        self.target.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(skills.CheckError, "must not contain symlinks"):
            skills.claude_plugin_apply(self.root)
        self.assertTrue((outside / "keep.txt").exists())


class RepositoryPluginTests(unittest.TestCase):
    def test_check_reports_stale_plugin_skills(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            shutil.copytree(REPOSITORY_ROOT, root, ignore=shutil.ignore_patterns(".git", ".scratch", "__pycache__", "node_modules"))
            self.assertEqual(skills.check_repo(root), [])
            source = root / "skills" / "software-workflows" / "pr" / "SKILL.md"
            source.write_text(source.read_text(encoding="utf-8") + "\nA new line.\n", encoding="utf-8")
            errors = skills.check_repo(root)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("claude-plugin --apply", errors[0])

    def test_marketplace_lists_the_plugin_without_a_pinned_version(self) -> None:
        marketplace = json.loads((REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entry = next(item for item in marketplace["plugins"] if item["name"] == "ekit")
        manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(entry["source"], "./plugins/ekit")
        self.assertEqual(entry["description"], manifest["description"])
        self.assertNotIn("version", manifest)
        self.assertNotIn("version", entry)

    def test_project_instructions_fit_and_name_current_reviewers(self) -> None:
        text = (REPOSITORY_ROOT / "config" / "claude-project-instructions.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text), 32_768, "the Claude app's limit for project instructions")
        shared = (REPOSITORY_ROOT / "config" / "AGENTS.md").read_text(encoding="utf-8")
        models = set(re.findall(r"`((?:gemini|gpt|claude)-\d[\w.-]*)`", text))
        self.assertTrue(models)
        self.assertEqual({model for model in models if f"`{model}`" not in shared}, set())

    def test_claude_lists_every_packaged_skill(self) -> None:
        if not shutil.which("claude"):
            if REQUIRE_CLAUDE:
                self.fail("EKIT_REQUIRE_CLAUDE=1 but the claude CLI is not on PATH")
            self.skipTest("claude CLI unavailable")
        # Not --strict: the missing version is deliberate and strict mode rejects it
        result = subprocess.run(["claude", "plugin", "validate", str(PLUGIN)], capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for path in sorted((PLUGIN / "skills").iterdir()):
            self.assertIn(f"ekit:{path.name}", result.stdout)


if __name__ == "__main__":
    unittest.main()
