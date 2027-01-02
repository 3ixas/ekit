from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import skills  # noqa: E402


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def make_repo(root: Path) -> None:
    for lifecycle in skills.LIFECYCLES:
        for group in skills.GROUPS:
            (root / lifecycle / group).mkdir(parents=True)
    (root / "config").mkdir()
    (root / "licenses").mkdir()
    (root / "config" / "AGENTS.md").write_text("# Canonical\n", encoding="utf-8")
    (root / "config" / "claude-cloud-rules.md").write_text("# Cloud\n", encoding="utf-8")
    write_json(root / "config" / "budget.json", {"schema": 1, "always_loaded_characters": 100_000})
    write_json(root / "config" / "tools.json", {"git": {"kind": "executable", "probe": ["git", "--version"]}})
    write_json(
        root / "config" / "agent-capabilities.json",
        json.loads((REPOSITORY_ROOT / "config" / "agent-capabilities.json").read_text(encoding="utf-8")),
    )
    write_json(root / "config" / "runtime.json", {
        "skills": "~/.agents/skills",
        "global_agents": "~/.codex/AGENTS.md",
        "backups": "~/.agents/skill-backups",
        "claude_skills": "~/.claude/skills",
        "claude_runtime": "~/.claude/agent-skills-runtime",
        "claude_rules": "~/.claude/rules/elias-agent-skills.md",
        "claude_backups": "~/.claude/skill-backups/elias-agent-skills",
        "opencode_agents": "~/.config/opencode/AGENTS.md",
        "opencode_backups": "~/.config/opencode/skill-backups/elias-agent-skills",
    })
    (root / "licenses" / "mit-test.txt").write_text("MIT\n", encoding="utf-8")
    write_json(root / "config" / "paths.json", {"schema": 1, "paths": []})
    (root / "README.md").write_text(
        f"# Test Repo\n\n{skills.README_PATHS_START}\n{skills.render_readme_workflow_table([])}\n{skills.README_PATHS_END}\n",
        encoding="utf-8",
    )


def add_skill(
    root: Path,
    skill_id: str,
    *,
    lifecycle: str = "skills",
    group: str = "agent-system",
    invocation: list[str] | None = None,
    dependencies: list[str] | None = None,
    origin: str = "original",
    sources: list[dict[str, str]] | None = None,
    role: str = "either",
    authority_stop: object | None = None,
) -> Path:
    bundle = root / lifecycle / group / skill_id
    bundle.mkdir(parents=True)
    (bundle / "SKILL.md").write_text(
        f"---\nname: {skill_id}\ndescription: Exercise {skill_id} when its exact workflow applies.\n---\n\n# {skill_id}\n",
        encoding="utf-8",
    )
    invocation = invocation or ["automatic"]
    if "explicit" in invocation:
        (bundle / "agents").mkdir()
        (bundle / "agents" / "openai.yaml").write_text("policy:\n  allow_implicit_invocation: true\n", encoding="utf-8")
    metadata: dict[str, object] = {
        "id": skill_id,
        "group": group,
        "origin": origin,
        "invocation": invocation,
        "role": role,
        "sources": sources or [],
        "dependencies": {"skills": dependencies or [], "tools": []},
        "added": "2026-09-10",
        "reviewed": "2026-09-14",
    }
    if authority_stop is not None:
        metadata["authority_stop"] = authority_stop
    write_json(bundle / "metadata.json", metadata)
    return bundle


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return result.stdout.strip()


class RepositoryValidationTests(unittest.TestCase):
    def test_project_claude_entrypoint_imports_agent_instructions(self) -> None:
        self.assertEqual((REPOSITORY_ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@AGENTS.md")

    def test_valid_grouped_repository_and_projection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            active = add_skill(root, "active")
            add_skill(root, "later", lifecycle="candidates")
            (active / "references").mkdir()
            (active / "references" / "guide.md").write_text("guide\n", encoding="utf-8")
            (active / "SKILL.md").write_text((active / "SKILL.md").read_text() + "\nRead [the guide](references/guide.md).\n", encoding="utf-8")
            self.assertEqual(skills.check_repo(root), [])
            self.assertEqual(set(skills.active_projection(root)), {"active/SKILL.md", "active/references/guide.md"})

    def test_duplicate_id_and_inactive_dependency_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "shared", lifecycle="candidates")
            add_skill(root, "shared", lifecycle="paused")
            add_skill(root, "consumer", dependencies=["shared"])
            errors = skills.check_repo(root)
            self.assertTrue(any("duplicate skill id shared" in error for error in errors))
            self.assertTrue(any("active skill depends on inactive shared" in error for error in errors))

    def test_dependency_cycle_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "alpha", dependencies=["beta"])
            add_skill(root, "beta", dependencies=["alpha"])
            self.assertTrue(any("dependency cycle" in error for error in skills.check_repo(root)))

    def test_missing_or_invalid_role_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            for role in ("lead", "engineer", "principal", "either"):
                add_skill(root, f"declared-{role}", role=role)
            self.assertEqual(skills.check_repo(root), [])
            missing = add_skill(root, "undeclared")
            metadata = skills.read_json(missing / "metadata.json"); del metadata["role"]
            write_json(missing / "metadata.json", metadata)
            add_skill(root, "misdeclared", role="opus")
            listed = add_skill(root, "listed")
            metadata = skills.read_json(listed / "metadata.json"); metadata["role"] = ["lead"]
            write_json(listed / "metadata.json", metadata)
            errors = skills.check_repo(root)
            self.assertTrue(any("listed/metadata.json: role must be one of" in error for error in errors))
            self.assertTrue(any("undeclared/metadata.json: role must be one of" in error for error in errors))
            self.assertTrue(any("misdeclared/metadata.json: role must be one of" in error for error in errors))

    def test_authority_stop_is_optional_and_validated(self) -> None:
        schema = json.loads((REPOSITORY_ROOT / "docs" / "skill-metadata.schema.json").read_text(encoding="utf-8"))
        self.assertIn("authority_stop", schema["properties"])
        self.assertNotIn("authority_stop", schema["required"])
        self.assertEqual(schema["properties"]["authority_stop"]["type"], "string")

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "local-only")
            add_skill(root, "side-effecting", authority_stop="Stops before publishing.")
            self.assertEqual(skills.check_repo(root), [])

            invalid_cases = {
                "empty-stop": "",
                "blank-stop": "   \t ",
                "multiline-stop": "First line.\nSecond line.",
                "cr-stop": "First line.\rSecond line.",
                "list-stop": ["Stops before merging."],
                "int-stop": 42,
                "bool-stop": True,
            }
            for skill_id, value in invalid_cases.items():
                add_skill(root, skill_id, authority_stop=value)
            null_bundle = add_skill(root, "null-stop")
            null_meta = skills.read_json(null_bundle / "metadata.json")
            null_meta["authority_stop"] = None
            write_json(null_bundle / "metadata.json", null_meta)
            add_skill(root, "candidate-bad", lifecycle="candidates", authority_stop="")

            errors = skills.check_repo(root)
            for skill_id in (*invalid_cases, "null-stop", "candidate-bad"):
                self.assertTrue(
                    any(f"{skill_id}/metadata.json: authority_stop must be a non-empty single-line string" in error for error in errors),
                    f"Missing authority_stop validation error for {skill_id}; errors={errors}",
                )

    def test_plugin_copies_carry_declared_roles(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "grill", role="lead")
            add_skill(root, "build", role="engineer")
            add_skill(root, "frame", role="principal")
            add_skill(root, "both")
            add_skill(root, "later", lifecycle="candidates", role="lead")
            files = skills.claude_plugin_projection(root)
            self.assertIn(b"call for the Lead.", files["grill/SKILL.md"])
            self.assertIn(b"call for the Engineer.", files["build/SKILL.md"])
            self.assertIn(b"call for the Principal.", files["frame/SKILL.md"])
            self.assertNotIn(b"Role:", files["both/SKILL.md"])
            self.assertNotIn("later/SKILL.md", files)

    def test_budget_limits_what_every_thread_loads(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "one"); add_skill(root, "two")
            self.assertEqual(skills.check_repo(root), [])
            size = sum(skills.always_loaded(root).values())
            budget = root / "config" / "budget.json"
            write_json(budget, {"schema": 1, "always_loaded_characters": size})
            self.assertEqual(skills.check_repo(root), [])
            write_json(budget, {"schema": 1, "always_loaded_characters": size - 1})
            self.assertTrue(any("always" in error and "budget" in error for error in skills.check_repo(root)))
            budget.unlink()
            self.assertTrue(any("budget.json" in error for error in skills.check_repo(root)))

    def test_on_request_skills_say_so_in_their_description(self) -> None:
        for item in skills.discover(REPOSITORY_ROOT):
            if item["lifecycle"] != "skills":
                continue
            metadata = json.loads((item["path"] / "metadata.json").read_text(encoding="utf-8"))
            text = (item["path"] / "SKILL.md").read_text(encoding="utf-8")
            description = next(line for line in text.splitlines() if line.startswith("description:"))
            with self.subTest(skill=item["id"]):
                self.assertEqual("On request" in description, "explicit" in metadata["invocation"])

    def test_shared_runtime_carries_declared_roles(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            for skill_id, role in (("grill", "lead"), ("build", "engineer"), ("frame", "principal"), ("both", "either")):
                add_skill(root, skill_id, role=role)
            for opencode_v2 in (False, True):
                files = skills.runtime_projection(root, opencode_v2=opencode_v2)
                self.assertIn(b"call for the Lead.", files["grill/SKILL.md"])
                self.assertIn(b"call for the Engineer.", files["build/SKILL.md"])
                self.assertIn(b"call for the Principal.", files["frame/SKILL.md"])
                self.assertNotIn(b"Role:", files["both/SKILL.md"])

    def test_repository_antigravity_rule_fits_the_byte_cap(self) -> None:
        body, _ = skills.antigravity_instructions(REPOSITORY_ROOT)
        self.assertLessEqual(len(skills._antigravity_managed_content(body)), skills.ANTIGRAVITY_RULE_BYTES)

    def test_antigravity_rule_omits_only_the_claude_section(self) -> None:
        canonical = (REPOSITORY_ROOT / "config" / "AGENTS.md").read_text(encoding="utf-8")
        start = canonical.index("## Claude Code\n")
        end = canonical.index("\n## ", start) + 1
        antigravity = skills.antigravity_instructions(REPOSITORY_ROOT)[0].decode()
        self.assertTrue(antigravity.startswith(canonical[:start] + canonical[end:]))
        self.assertTrue(skills.opencode_instructions(REPOSITORY_ROOT)[0].decode().startswith(canonical))

    def test_omitted_section_at_the_end_or_absent(self) -> None:
        text = "# Rules\n\n## Keep\n\nA\n\n### Claude Code\n\nB\n\n## Claude Code\n\nC\n"
        self.assertEqual(skills._without_sections(text, ("Claude Code",)), text[:text.index("## Claude Code\n\nC")])
        self.assertEqual(skills._without_sections(text, ("Absent",)), text)

    def test_explicit_skill_requires_policy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "explicit-one", invocation=["explicit"])
            (bundle / "agents" / "openai.yaml").unlink()
            self.assertTrue(any("user-requested skill requires" in error for error in skills.check_repo(root)))

    def test_requested_skill_rejects_manual_only_controls(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "requested", invocation=["explicit"])
            policy = bundle / "agents" / "openai.yaml"
            policy.write_text("policy:\n  allow_implicit_invocation: false\n")
            self.assertTrue(any("model-loadable" in error for error in skills.check_repo(root)))
            policy.write_text("policy:\n  allow_implicit_invocation: true\n")
            skill = bundle / "SKILL.md"
            skill.write_text(skill.read_text().replace("description:", "disable-model-invocation: true\ndescription:"))
            self.assertTrue(any("must remain model-loadable" in error for error in skills.check_repo(root)))

    def test_inactive_manual_only_source_remains_unmodified_and_unprojected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "active")
            bundle = add_skill(root, "candidate", lifecycle="candidates", invocation=["explicit"])
            policy = bundle / "agents" / "openai.yaml"
            policy.write_text("policy:\n  allow_implicit_invocation: false\n")
            self.assertEqual(skills.check_repo(root), [])
            self.assertNotIn("candidate/SKILL.md", skills.runtime_projection(root))
            self.assertIn("false", policy.read_text())

    def test_unlinked_reference_is_reported_until_linked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "referenced")
            (bundle / "references" / "deep").mkdir(parents=True)
            (bundle / "references" / "guide.md").write_text("# Guide\n\nSee [detail](deep/detail.md).\n", encoding="utf-8")
            (bundle / "references" / "deep" / "detail.md").write_text("# Detail\n", encoding="utf-8")
            (bundle / "references" / "notes.md").write_text("# Notes\n", encoding="utf-8")
            unlinked = [error for error in skills.check_repo(root) if "is not linked" in error]
            self.assertEqual(len(unlinked), 3)
            skill = bundle / "SKILL.md"
            skill.write_text(skill.read_text() + "\nRead [the guide](references/guide.md) and `references/notes.md`.\n", encoding="utf-8")
            self.assertEqual([error for error in skills.check_repo(root) if "is not linked" in error], [])

    def test_named_bundle_paths_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "named")
            snapshots = bundle / "references" / "source-methods"
            snapshots.mkdir(parents=True)
            (snapshots / "upstream.md").write_text("# Upstream\n\nRead `references/upstream-only.md`.\n", encoding="utf-8")
            skill = bundle / "SKILL.md"
            skill.write_text(skill.read_text() + (
                "\nRead `references/missing.md` and run scripts/setup.sh.\n"
                "Use the installed `other` skill's `references/contract.md` as the handoff contract.\n"
                "See [snapshot](references/source-methods/upstream.md).\n"
                "```md\nExample: `references/fenced.md`\n```\n"
            ), encoding="utf-8")
            named = sorted(error.rsplit(": ", 1)[1] for error in skills.check_repo(root) if "names missing bundle file" in error)
            self.assertEqual(named, ["references/missing.md", "scripts/setup.sh"])
            (bundle / "references" / "missing.md").write_text("# Missing\n", encoding="utf-8")
            (bundle / "scripts").mkdir()
            (bundle / "scripts" / "setup.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            self.assertFalse(any("names missing bundle file" in error for error in skills.check_repo(root)))

    def test_handoff_runtime_paths(self) -> None:
        config = skills.claude_runtime_config(REPOSITORY_ROOT)
        self.assertEqual(config["handoff_repo"], Path.home() / "_LifeOS/03_ENGINEERING/repos/personal/ekit-plans")
        self.assertEqual(config["legacy_handoffs"], Path.home() / ".agents/handoffs")

    def test_handoff_permission_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            handoffs = home / ".agents" / "handoffs"
            codex = home / "config.toml"
            repo = home / "personal" / "ekit-plans"
            for root in (handoffs, repo / "handoffs", repo, repo.parent):
                with self.subTest(root=root):
                    codex.write_text(f'sandbox_mode = "workspace-write"\napproval_policy = "on-request"\n[sandbox_workspace_write]\nwritable_roots = ["{root}"]\n')
                    warnings = skills.codex_handoff_warnings(codex, repo)
                    if root in (handoffs, repo / "handoffs"):
                        self.assertEqual(len(warnings), 1)
                        self.assertIn(str(repo.resolve()), warnings[0])
                    else:
                        self.assertEqual(warnings, [])
            codex.write_text(f'sandbox_mode = "workspace-write"\napproval_policy = "never"\n[sandbox_workspace_write]\nwritable_roots = ["{repo}"]\n')
            warning, = skills.codex_handoff_warnings(codex, repo)
            self.assertIn(".git", warning)
            self.assertIn("push", warning)
            codex.write_text(codex.read_text() + "network_access = true\n")
            self.assertNotIn("network", skills.codex_handoff_warnings(codex, repo)[0])
            codex.write_text('sandbox_mode = "read-only"\napproval_policy = "on-request"\n')
            self.assertEqual(skills.codex_handoff_warnings(codex, repo), [])
            for mode, count in (("read-only", 1), ("danger-full-access", 0)):
                codex.write_text(f'sandbox_mode = "{mode}"\napproval_policy = "never"\n')
                self.assertEqual(len(skills.codex_handoff_warnings(codex, repo)), count)
            settings = home / "settings.json"
            settings.write_text(json.dumps({"permissions": {"allow": [f"Read({handoffs}/**)"]}}), encoding="utf-8")
            self.assertEqual(skills.claude_permission_warnings(settings, "Read", [handoffs], "x"), [])
            self.assertEqual(len(skills.claude_permission_warnings(settings, "Edit", [handoffs], "x")), 1)

    def test_claude_doctor_only_requires_read_for_legacy_handoffs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            config = skills.claude_runtime_config(REPOSITORY_ROOT)
            config["claude_settings"] = Path(temporary) / "settings.json"
            output = io.StringIO()
            with (
                mock.patch.object(skills, "claude_runtime_config", return_value=config),
                mock.patch.object(skills, "claude_doctor", return_value=[]),
                mock.patch.object(skills, "claude_sync_status", return_value=None),
                mock.patch.object(skills, "claude_plugin_settings_errors", return_value=[]),
                contextlib.redirect_stdout(output),
            ):
                self.assertEqual(skills.command_claude_doctor(skills.argparse.Namespace()), 0)
            warnings = output.getvalue()
            for tool in ("Read", "Edit"):
                self.assertIn(f"{tool} on {config['handoff_repo'] / 'handoffs'}", warnings)
            self.assertIn(f"Read on {config['legacy_handoffs']}", warnings)
            self.assertNotIn(f"Edit on {config['legacy_handoffs']}", warnings)

    def test_source_schema_and_license_are_validated(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "derived", origin="adapted", sources=[{
                "repository": "https://example.com/repo", "ref": "a" * 40,
                "path": "../escape", "digest": "wrong", "license": "missing",
                "use": "adapted", "changes": "Rewritten.",
            }])
            errors = skills.check_repo(root)
            self.assertTrue(any("safe repository-relative path" in error for error in errors))
            self.assertTrue(any("supported exact digest" in error for error in errors))
            self.assertTrue(any("missing licence file" in error for error in errors))

    def test_markdown_link_checks_ignore_fenced_examples(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "linked")
            skill_file = bundle / "SKILL.md"
            skill_file.write_text(skill_file.read_text() + "\n```md\n[example](./missing.md)\n```\n[bad](../../outside.md)\n")
            errors = skills.check_repo(root)
            self.assertEqual(sum("link escapes" in error for error in errors), 1)
            self.assertFalse(any("missing.md" in error for error in errors))

    def test_nested_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "linked")
            (bundle / "references").mkdir()
            (bundle / "references" / "outside").symlink_to(root / "config" / "AGENTS.md")
            self.assertTrue(any("symlinks are not allowed" in error for error in skills.check_repo(root)))


class SyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        base = Path(self.temporary.name)
        self.root, self.target = base / "repo", base / "runtime"
        self.global_target, self.backups = base / "home" / "AGENTS.md", base / "backups"
        make_repo(self.root)
        self.bundle = add_skill(self.root, "example")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_doctor_skips_tools_used_only_by_inactive_skills(self) -> None:
        tools_path = self.root / "config" / "tools.json"
        tools = skills.read_json(tools_path)
        tools["missing"] = {"kind": "executable", "probe": ["missing-test-executable"]}
        write_json(tools_path, tools)
        paused = add_skill(self.root, "paused-example", lifecycle="paused")
        metadata_path = paused / "metadata.json"
        metadata = skills.read_json(metadata_path)
        metadata["dependencies"]["tools"] = ["missing"]
        write_json(metadata_path, metadata)
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertFalse(any("missing-test-executable" in error for error in skills.doctor(self.root, self.target, self.global_target)))
        active_metadata = self.bundle / "metadata.json"
        metadata = skills.read_json(active_metadata)
        metadata["dependencies"]["tools"] = ["missing"]
        write_json(active_metadata, metadata)
        self.assertTrue(any("missing-test-executable" in error for error in skills.doctor(self.root, self.target, self.global_target)))

    def test_preview_reports_exact_add_change_remove_sets(self) -> None:
        self.target.mkdir()
        (self.target / "example").mkdir()
        (self.target / "example" / "SKILL.md").write_text("old\n")
        (self.target / "obsolete.txt").write_text("old\n")
        status = skills.sync_status(self.root, self.target, self.global_target)
        self.assertEqual(status.adds, [])
        self.assertEqual(status.changes, ["example/SKILL.md"])
        self.assertEqual(status.removes, ["obsolete.txt"])
        self.assertEqual(status.drift, ["runtime is unmarked"])

    def test_apply_creates_exact_projection_marker_global_and_backup(self) -> None:
        self.target.mkdir(parents=True)
        self.global_target.parent.mkdir(parents=True)
        self.global_target.write_text("old global\n")
        backup = skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertEqual(skills.doctor(self.root, self.target, self.global_target, probe_tools=False), [])
        self.assertEqual((backup / "AGENTS.md").read_text(), "old global\n")
        snapshot = skills.read_json(backup / "snapshot.json")
        self.assertEqual(snapshot["runtime_existed"], True)
        self.assertEqual(snapshot["runtime_files"], {})
        self.assertEqual(snapshot["global_agents"], skills.file_hash(backup / "AGENTS.md"))
        marker = skills.read_json(self.target / skills.MARKER)
        self.assertEqual(marker["schema"], skills.MARKER_SCHEMA)
        self.assertEqual(marker["files"], skills.desired_hashes(self.root))

    def test_apply_replaces_managed_runtime_and_keeps_snapshot(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        old = (self.target / "example" / "SKILL.md").read_text()
        (self.bundle / "SKILL.md").write_text(old + "\nChanged canonically.\n")
        backup = skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertIn("Changed canonically", (self.target / "example" / "SKILL.md").read_text())
        self.assertEqual((backup / "skills" / "example" / "SKILL.md").read_text(), old)

    def test_apply_refuses_hand_edited_runtime(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        (self.target / "example" / "SKILL.md").write_text("hand edit\n")
        with self.assertRaisesRegex(skills.CheckError, "runtime drift"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)

    def test_adopt_unmanaged_is_explicit_and_preserves_old_runtime(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "legacy.txt").write_text("legacy\n")
        with self.assertRaisesRegex(skills.CheckError, "unmarked"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        backup = skills.sync_apply(
            self.root, self.target, self.global_target, self.backups, adopt_unmanaged=True
        )
        self.assertEqual((backup / "skills" / "legacy.txt").read_text(), "legacy\n")
        self.assertFalse((self.target / "legacy.txt").exists())
        self.assertEqual(skills.doctor(self.root, self.target, self.global_target, probe_tools=False), [])

    def test_apply_refuses_hand_edited_global_agents(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.global_target.write_text("hand edit\n")
        with self.assertRaisesRegex(skills.CheckError, "global AGENTS.md was edited"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)

    def test_apply_refuses_deleted_global_agents_after_managed_sync(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.global_target.unlink()
        with self.assertRaisesRegex(skills.CheckError, "global AGENTS.md was edited"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)

    def test_registered_external_skill_survives_sync_and_vendor_updates(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        external = self.target / "vendor-browser"
        external.mkdir()
        (external / "SKILL.md").write_text("vendor version 1")
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        config["external_skills"] = ["vendor-browser"]
        write_json(config_path, config)
        # Earlier syncs may have recorded it in the managed manifest.
        marker_path = self.target / skills.MARKER
        marker = skills.read_json(marker_path)
        marker["files"]["vendor-browser/SKILL.md"] = skills.file_hash(external / "SKILL.md")
        write_json(marker_path, marker)
        (external / "SKILL.md").write_text("vendor version 2")
        self.assertEqual(skills.sync_status(self.root, self.target, self.global_target).drift, [])
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertEqual((external / "SKILL.md").read_text(), "vendor version 2")
        self.assertNotIn("vendor-browser/SKILL.md", skills.read_json(marker_path)["files"])
        self.assertEqual(skills.doctor(self.root, self.target, self.global_target, probe_tools=False), [])
        (external / "SKILL.md").write_text("vendor version 3")
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertEqual((external / "SKILL.md").read_text(), "vendor version 3")

    def _private_skill(self, skill_id: str = "secret-notes") -> Path:
        folder = self.root.parent / f"{self.root.name}-private"
        folder.mkdir(exist_ok=True)
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        bundle = add_skill(folder, skill_id)
        bundle.rename(folder / skill_id)
        shutil.rmtree(folder / "skills")
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        config["private_skills"] = str(folder)
        write_json(config_path, config)
        return folder / skill_id

    def test_private_skills_reach_the_shared_runtime_only(self) -> None:
        bundle = self._private_skill()
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertTrue((self.target / "secret-notes" / "SKILL.md").is_file())
        self.assertFalse((self.target / "secret-notes" / "metadata.json").exists())
        self.assertEqual(skills.doctor(self.root, self.target, self.global_target, probe_tools=False), [])
        self.assertNotIn("secret-notes/SKILL.md", skills.claude_plugin_projection(self.root))
        self.assertNotIn("secret-notes", json.dumps(skills._skill_routing(self.root)))
        # Without the private folder, the next sync takes them out again.
        shutil.rmtree(bundle.parent)
        self.assertIn("secret-notes/SKILL.md", skills.sync_status(self.root, self.target, self.global_target).removes)

    def test_private_skill_collision_and_incomplete_bundle_are_rejected(self) -> None:
        bundle = self._private_skill("example")
        with self.assertRaisesRegex(skills.CheckError, "same id"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        bundle.rename(bundle.parent / "renamed")
        with self.assertRaisesRegex(skills.CheckError, "must match its folder"):
            skills.sync_status(self.root, self.target, self.global_target)
        (bundle.parent / "renamed" / "SKILL.md").unlink()
        with self.assertRaisesRegex(skills.CheckError, "needs a valid id"):
            skills.sync_status(self.root, self.target, self.global_target)
        self.assertFalse(self.target.exists())

    def test_private_skill_symlinks_metadata_and_external_ids_are_checked(self) -> None:
        bundle = self._private_skill()
        status = lambda: skills.sync_status(self.root, self.target, self.global_target)
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        write_json(config_path, {**config, "external_skills": ["secret-notes"]})
        with self.assertRaisesRegex(skills.CheckError, "same id"):
            status()
        write_json(config_path, config)
        metadata = skills.read_json(bundle / "metadata.json")
        for broken in ([], {**metadata, "role": "boss"}, {**metadata, "invocation": []}):
            write_json(bundle / "metadata.json", broken)
            with self.assertRaisesRegex(skills.CheckError, "valid invocation and role"):
                status()
        write_json(bundle / "metadata.json", metadata)
        link = bundle.parent / "linked"
        link.symlink_to(bundle, target_is_directory=True)
        with self.assertRaisesRegex(skills.CheckError, "real directory"):
            status()
        link.unlink()
        for path in (bundle / "SKILL.md", self.root.parent / f"{self.root.name}-link"):
            if not path.exists():
                path.symlink_to(bundle.parent, target_is_directory=True)
            write_json(config_path, {**config, "private_skills": str(path)})
            with self.assertRaisesRegex(skills.CheckError, "real directory"):
                status()
        self.assertNotIn("secret-notes/SKILL.md", skills.runtime_projection(self.root, include_private=False))

    def test_external_owned_collision_and_unsafe_ids_are_rejected(self) -> None:
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        config["external_skills"] = ["example"]
        write_json(config_path, config)
        with self.assertRaisesRegex(skills.CheckError, "conflicts with EKit ownership"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        config["external_skills"] = ["../escape"]
        write_json(config_path, config)
        with self.assertRaisesRegex(skills.CheckError, "safe skill IDs"):
            skills.sync_status(self.root, self.target, self.global_target)
        self.assertFalse(self.target.exists())

    def test_external_concurrent_edit_aborts_without_losing_vendor_change(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        config["external_skills"] = ["vendor"]
        write_json(config_path, config)
        external = self.target / "vendor"
        external.mkdir()
        skill = external / "SKILL.md"
        skill.write_text("before")
        original_copytree = skills.shutil.copytree
        def race(source, destination, *args, **kwargs):
            result = original_copytree(source, destination, *args, **kwargs)
            if Path(source) == external:
                skill.write_text("vendor updated")
            return result
        with mock.patch.object(skills.shutil, "copytree", side_effect=race):
            with self.assertRaisesRegex(skills.CheckError, "external skills changed"):
                skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertEqual(skill.read_text(), "vendor updated")

    def test_external_symlink_is_not_followed(self) -> None:
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        config_path = self.root / "config" / "runtime.json"
        config = skills.read_json(config_path)
        config["external_skills"] = ["vendor"]
        write_json(config_path, config)
        (self.target / "vendor").symlink_to(self.root / "config", target_is_directory=True)
        with self.assertRaisesRegex(skills.CheckError, "real directory"):
            skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertTrue((self.target / "vendor").is_symlink())

    def test_failed_verification_rolls_back_both_targets(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "legacy.txt").write_text("legacy runtime\n")
        self.global_target.parent.mkdir(parents=True)
        self.global_target.write_text("legacy global\n")
        # An unmarked non-empty target is intentionally refused, so establish a managed baseline first.
        self.target.unlink() if self.target.is_file() else None
        for child in list(self.target.iterdir()): child.unlink()
        skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        baseline_runtime = (self.target / "example" / "SKILL.md").read_text()
        baseline_global = self.global_target.read_text()
        (self.bundle / "SKILL.md").write_text(baseline_runtime + "changed\n")
        with mock.patch.object(skills, "_verify_runtime", side_effect=skills.CheckError("injected")):
            with self.assertRaisesRegex(skills.CheckError, "injected"):
                skills.sync_apply(self.root, self.target, self.global_target, self.backups)
        self.assertEqual((self.target / "example" / "SKILL.md").read_text(), baseline_runtime)
        self.assertEqual(self.global_target.read_text(), baseline_global)


class ClaudeSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root, self.home = self.base / "repo", self.base / "home"
        make_repo(self.root)
        self.auto = add_skill(self.root, "automatic")
        self.support = add_skill(self.root, "supporting-only", invocation=["supporting"])
        self.explicit = add_skill(self.root, "explicit-only", invocation=["explicit"])
        self.mixed = add_skill(self.root, "automatic-supporting", invocation=["automatic", "supporting"])
        (self.auto / "SKILL.md").write_text(
            (self.auto / "SKILL.md").read_text().replace("description: Exercise", "disable-model-invocation: true\ndescription: Exercise"),
            encoding="utf-8",
        )
        (self.explicit / "SKILL.md").write_text(
            (self.explicit / "SKILL.md").read_text().replace("description: Exercise", "disable-model-invocation: false\ndescription: Exercise"),
            encoding="utf-8",
        )
        self.skills_target = self.home / ".claude" / "skills"
        self.runtime_target = self.home / ".claude" / "agent-skills-runtime"
        self.rules_target = self.home / ".claude" / "rules" / "elias-agent-skills.md"
        self.backups = self.home / ".claude" / "skill-backups" / "elias-agent-skills"
        self.global_target = self.home / ".codex" / "AGENTS.md"
        self.global_target.parent.mkdir(parents=True)
        self.global_target.write_text((self.root / "config" / "AGENTS.md").read_text())
        self.skills_target.mkdir(parents=True)
        (self.skills_target / "private-user-skill").mkdir()
        (self.skills_target / "private-user-skill" / "SKILL.md").write_text("owned elsewhere\n")
        (self.skills_target / "old-dangling-link").symlink_to(self.home / "missing" / "old-skill")
        self.codex_runtime = self.home / ".agents" / "skills"
        legacy = self.codex_runtime / "automatic"
        legacy.mkdir(parents=True)
        (legacy / "SKILL.md").write_text("legacy copy\n")
        write_json(self.codex_runtime / skills.MARKER, {
            "schema": skills.MARKER_SCHEMA,
            "repository": "elias-agent-skills",
            "files": {"automatic/SKILL.md": skills.file_hash(legacy / "SKILL.md")},
        })
        (self.skills_target / "automatic").symlink_to(legacy)
        self.environ = mock.patch.dict("os.environ", {"HOME": str(self.home)})
        self.environ.start()

    def tearDown(self) -> None:
        self.environ.stop()
        self.temporary.cleanup()

    def sync(self) -> skills.ClaudeSyncStatus:
        return skills.claude_sync_status(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, backup_root=self.backups,
        )

    def apply(self) -> Path | None:
        return skills.claude_sync_apply(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, self.backups,
        )

    def test_preview_installs_no_skills_and_leaves_unmanaged_entries(self) -> None:
        status = self.sync()
        self.assertEqual(status.adds, [])
        self.assertEqual((status.skill_links_adds, status.skill_links_changes, status.skill_links_removes), ([], [], []))
        self.assertEqual(status.unsupported, ["supporting-only"])
        self.assertEqual(status.rule_changed, True)
        self.assertEqual(status.conflicts, [])

    def test_apply_writes_the_rules_and_leaves_skills_to_the_plugin(self) -> None:
        backup = self.apply()
        self.assertIsNotNone(backup)
        self.assertEqual(list(skills.files_under(self.runtime_target)), [self.runtime_target / skills.MARKER])
        self.assertEqual((self.skills_target / "automatic").readlink(), self.codex_runtime / "automatic")
        self.assertTrue((self.skills_target / "private-user-skill" / "SKILL.md").is_file())
        self.assertEqual((self.skills_target / "old-dangling-link").readlink(), self.home / "missing" / "old-skill")
        rule = self.rules_target.read_text()
        self.assertFalse(rule.startswith("@"), "the rules file must not import AGENTS.md; CLAUDE.md links to it")
        self.assertIn("# EKit skill routing", rule)
        self.assertIn("`ekit:verify`", rule)
        self.assertIn("supporting-only", rule)
        self.assertIn("never own one: `supporting-only`", rule)
        self.assertIn("Follow each project's `AGENTS.md`; read it", rule)
        self.assertFalse(skills.read_json(backup / "snapshot.json")["runtime_existed"])
        doctor = lambda: skills.claude_doctor(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, backup_root=self.backups,
        )
        self.assertEqual(len(doctor()), 1)
        self.assertIn("load twice beside the ekit plugin: automatic", doctor()[0])
        (self.skills_target / "automatic").unlink()
        self.assertEqual(doctor(), [])

    def test_apply_removes_the_skill_links_an_earlier_sync_made(self) -> None:
        with mock.patch.object(skills, "claude_installed_projection", side_effect=skills.claude_projection):
            self.apply()
        self.assertEqual((self.skills_target / "supporting-only").resolve(), (self.runtime_target / "supporting-only").resolve())
        status = self.sync()
        self.assertEqual(status.skill_links_removes, ["automatic", "automatic-supporting", "explicit-only", "supporting-only"])
        self.assertIn("supporting-only/SKILL.md", status.removes)
        self.assertTrue(any("settings path" in item for item in status.prerequisites))
        settings = self.home / ".claude" / "settings.json"
        write_json(settings, {"enabledPlugins": {"ekit@elias-agent-skills": True, "ekit@synced": False}})
        skills.claude_sync_apply(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, self.backups, None, settings,
        )
        for skill_id in ("automatic", "automatic-supporting", "explicit-only", "supporting-only"):
            self.assertFalse((self.skills_target / skill_id).exists() or (self.skills_target / skill_id).is_symlink(), skill_id)
        self.assertEqual(list(skills.files_under(self.runtime_target)), [self.runtime_target / skills.MARKER])
        self.assertTrue((self.skills_target / "private-user-skill" / "SKILL.md").is_file())
        self.assertIsNone(self.apply())

    def test_apply_is_idempotent(self) -> None:
        self.apply()
        self.assertIsNone(self.apply())
        self.assertEqual(self.sync().adds, [])
        self.assertEqual(self.sync().changes, [])
        self.assertEqual(self.sync().skill_links_adds, [])
        self.assertFalse(self.sync().rule_changed)

    def test_relative_target_paths_write_absolute_rules(self) -> None:
        previous = Path.cwd()
        os.chdir(self.base)
        try:
            skills.claude_sync_apply(
                self.root,
                Path("home/.claude/skills"),
                Path("home/.claude/agent-skills-runtime"),
                Path("home/.claude/rules/elias-agent-skills.md"),
                Path("home/.codex/AGENTS.md"),
                Path("home/.agents/skills"),
                Path("home/.claude/skill-backups/elias-agent-skills"),
            )
        finally:
            os.chdir(previous)
        self.assertEqual(Path(skills.read_json(self.runtime_target / skills.MARKER)["rules_target"]).resolve(), self.rules_target.resolve())
        self.assertTrue(Path(skills.read_json(self.runtime_target / skills.MARKER)["rules_target"]).is_absolute())

    def test_a_skill_folder_with_an_ekit_name_is_left_alone(self) -> None:
        (self.skills_target / "supporting-only").mkdir()
        self.assertEqual(self.sync().conflicts, [])
        self.apply()
        self.assertTrue((self.skills_target / "supporting-only").is_dir())

    def test_apply_links_claude_global_instructions_to_agents(self) -> None:
        link = self.home / ".claude" / "CLAUDE.md"
        self.assertTrue(self.sync_with_link(link).global_link_changed)
        skills.claude_sync_apply(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, self.backups, link,
        )
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), self.global_target.resolve())
        self.assertFalse(self.sync_with_link(link).global_link_changed)
        (self.skills_target / "automatic").unlink()  # the Codex-era link would load the skill twice
        self.assertEqual(skills.claude_doctor(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, backup_root=self.backups, global_link=link,
        ), [])

    def test_apply_refuses_to_replace_a_real_claude_global_file(self) -> None:
        link = self.home / ".claude" / "CLAUDE.md"
        link.write_text("hand-written Claude instructions\n")
        self.assertTrue(any("CLAUDE.md" in item for item in self.sync_with_link(link).conflicts))
        with self.assertRaisesRegex(skills.CheckError, "Claude sync conflict"):
            skills.claude_sync_apply(
                self.root, self.skills_target, self.runtime_target, self.rules_target,
                self.global_target, self.codex_runtime, self.backups, link,
            )
        self.assertEqual(link.read_text(), "hand-written Claude instructions\n")

    def test_read_permission_warnings_name_uncovered_skill_paths(self) -> None:
        settings = self.home / ".claude" / "settings.json"
        targets = [self.skills_target, self.runtime_target]
        self.assertEqual(len(skills.claude_read_permission_warnings(settings, targets)), 2)
        write_json(settings, {"permissions": {"allow": ["Read(~/.claude/skills/**)"]}})
        warnings = skills.claude_read_permission_warnings(settings, targets)
        self.assertEqual(len(warnings), 1)
        self.assertIn("Read(~/.claude/agent-skills-runtime/**)", warnings[0])
        write_json(settings, {"permissions": {"allow": ["Read(~/.claude/skills/**)", "Read(~/.claude/agent-skills-runtime/**)"]}})
        self.assertEqual(skills.claude_read_permission_warnings(settings, targets), [])
        write_json(settings, {"permissions": {"allow": ["Read(~/.claude/**)"]}})
        self.assertEqual(skills.claude_read_permission_warnings(settings, targets), [])

    def sync_with_link(self, link: Path) -> skills.ClaudeSyncStatus:
        return skills.claude_sync_status(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, backup_root=self.backups, global_link=link,
        )

    def test_apply_refuses_unmanaged_rules_file_without_replacing_it(self) -> None:
        self.rules_target.parent.mkdir(parents=True)
        self.rules_target.write_text("user-owned Claude rules\n")
        with self.assertRaisesRegex(skills.CheckError, "Claude sync conflict"):
            self.apply()
        self.assertEqual(self.rules_target.read_text(), "user-owned Claude rules\n")

    def test_apply_refuses_overlapping_managed_and_backup_targets(self) -> None:
        status = skills.claude_sync_status(
            self.root, self.skills_target, self.skills_target / "runtime",
            self.rules_target, self.global_target, self.codex_runtime,
            backup_root=self.backups,
        )
        self.assertTrue(any("must be separate" in conflict for conflict in status.conflicts))
        with self.assertRaisesRegex(skills.CheckError, "Claude sync conflict"):
            skills.claude_sync_apply(
                self.root, self.skills_target, self.skills_target / "runtime",
                self.rules_target, self.global_target, self.codex_runtime, self.backups,
            )
        with self.assertRaisesRegex(skills.CheckError, "Claude sync conflict"):
            skills.claude_sync_apply(
                self.root, self.skills_target, self.runtime_target, self.rules_target,
                self.global_target, self.codex_runtime, self.runtime_target / "backups",
            )
        self.assertFalse(self.runtime_target.exists())

    def test_apply_refuses_a_symlinked_backup_root(self) -> None:
        actual = self.home / "actual-backups"
        actual.mkdir()
        linked = self.home / "linked-backups"
        linked.symlink_to(actual)
        status = skills.claude_sync_status(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, backup_root=linked,
        )
        self.assertTrue(any("backup path must be a real directory" in item for item in status.conflicts))
        with self.assertRaisesRegex(skills.CheckError, "Claude sync conflict"):
            skills.claude_sync_apply(
                self.root, self.skills_target, self.runtime_target, self.rules_target,
                self.global_target, self.codex_runtime, linked,
            )
        self.assertEqual(list(actual.iterdir()), [])

    def test_apply_refuses_a_hand_edited_rule(self) -> None:
        self.apply()
        self.rules_target.write_text("manual rule edit\n")
        with self.assertRaisesRegex(skills.CheckError, "Claude rule file drift"):
            self.apply()

    def test_apply_refuses_unexpected_empty_runtime_directory(self) -> None:
        self.apply()
        extra = self.runtime_target / "untracked-empty"
        extra.mkdir()
        status = self.sync()
        self.assertTrue(any("untracked-empty" in error for error in status.drift))
        with self.assertRaisesRegex(skills.CheckError, "unexpected directory untracked-empty"):
            self.apply()
        self.assertTrue(extra.is_dir())

    def test_removing_earlier_links_waits_for_the_plugin(self) -> None:
        with mock.patch.object(skills, "claude_installed_projection", side_effect=skills.claude_projection):
            self.apply()
        settings = self.home / ".claude" / "settings.json"
        with self.assertRaisesRegex(skills.CheckError, "the ekit plugin is not enabled"):
            skills.claude_sync_apply(
                self.root, self.skills_target, self.runtime_target, self.rules_target,
                self.global_target, self.codex_runtime, self.backups, None, settings,
            )
        self.assertTrue((self.skills_target / "supporting-only").is_symlink())
        self.assertTrue((self.runtime_target / "supporting-only" / "SKILL.md").is_file())
        write_json(settings, {"enabledPlugins": {"ekit@elias-agent-skills": True, "ekit@synced": False}})
        skills.claude_sync_apply(
            self.root, self.skills_target, self.runtime_target, self.rules_target,
            self.global_target, self.codex_runtime, self.backups, None, settings,
        )
        self.assertFalse((self.skills_target / "supporting-only").is_symlink())

    def test_failed_verification_restores_runtime_rules_and_links(self) -> None:
        with mock.patch.object(skills, "claude_installed_projection", side_effect=skills.claude_projection):
            self.apply()
        previous_runtime = (self.runtime_target / "automatic" / "SKILL.md").read_text()
        previous_rules = self.rules_target.read_text()
        previous_link = (self.skills_target / "automatic").readlink()
        settings = self.home / ".claude" / "settings.json"
        write_json(settings, {"enabledPlugins": {"ekit@elias-agent-skills": True, "ekit@synced": False}})
        with mock.patch.object(skills, "_verify_claude_runtime", side_effect=skills.CheckError("injected")):
            with self.assertRaisesRegex(skills.CheckError, "injected"):
                skills.claude_sync_apply(
                    self.root, self.skills_target, self.runtime_target, self.rules_target,
                    self.global_target, self.codex_runtime, self.backups, None, settings,
                )
        self.assertEqual((self.runtime_target / "automatic" / "SKILL.md").read_text(), previous_runtime)
        self.assertEqual(self.rules_target.read_text(), previous_rules)
        self.assertEqual((self.skills_target / "automatic").readlink(), previous_link)
        self.assertTrue((self.skills_target / "private-user-skill" / "SKILL.md").is_file())

    def test_requires_synced_canonical_global_instructions_before_apply(self) -> None:
        self.global_target.write_text("stale instructions\n")
        status = self.sync()
        self.assertTrue(any("global AGENTS.md" in error for error in status.prerequisites))
        with self.assertRaisesRegex(skills.CheckError, "global AGENTS.md must be synced"):
            self.apply()


class ClaudePluginTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        make_repo(self.root)
        self.auto = add_skill(self.root, "automatic")
        self.explicit = add_skill(self.root, "explicit-only", invocation=["explicit"])
        add_skill(self.root, "paused-skill", lifecycle="paused")
        (self.explicit / "SKILL.md").write_text(
            (self.explicit / "SKILL.md").read_text().replace("description: Exercise", "disable-model-invocation: false\ndescription: Exercise"),
            encoding="utf-8",
        )
        (self.auto / "agents").mkdir()
        (self.auto / "agents" / "openai.yaml").write_text("codex only\n", encoding="utf-8")
        script = self.auto / "scripts" / "run.sh"
        script.parent.mkdir()
        script.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        script.chmod(0o755)
        manifest = self.root / skills.CLAUDE_PLUGIN_DIR / ".claude-plugin" / "plugin.json"
        manifest.parent.mkdir(parents=True)
        write_json(manifest, {"name": "ekit"})

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_packages_every_active_skill_as_claude_reads_it(self) -> None:
        self.assertTrue(any("plugin skills are stale" in error for error in skills.check_repo(self.root)))
        skills.claude_plugin_apply(self.root)
        target = self.root / skills.CLAUDE_PLUGIN_DIR / "skills"
        self.assertEqual(sorted(path.name for path in target.iterdir()), ["automatic", "explicit-only"])
        self.assertNotIn("disable-model-invocation", (target / "explicit-only" / "SKILL.md").read_text())
        self.assertIn("load `ekit:verify`", (target / "explicit-only" / "SKILL.md").read_text())
        self.assertTrue((target / "explicit-only" / "SKILL.md").read_text().startswith("---\n"))
        self.assertFalse((target / "automatic" / "agents").exists())
        self.assertTrue((target / "automatic" / "scripts" / "run.sh").stat().st_mode & 0o111)
        self.assertEqual(skills.claude_plugin_plan(self.root), {})
        self.assertFalse(any("plugin skills are stale" in error for error in skills.check_repo(self.root)))

    def test_removes_the_copy_of_a_skill_that_is_no_longer_active(self) -> None:
        skills.claude_plugin_apply(self.root)
        self.explicit.rename(self.root / "paused" / "agent-system" / "explicit-only")
        self.assertEqual(set(skills.claude_plugin_plan(self.root).values()), {"remove"})
        skills.claude_plugin_apply(self.root)
        self.assertFalse((self.root / skills.CLAUDE_PLUGIN_DIR / "skills" / "explicit-only").exists())

    def test_refuses_a_symlinked_plugin_folder_and_writes_nothing_outside(self) -> None:
        outside = self.root.parent / f"{self.root.name}-outside"
        (outside / "ekit" / "skills" / "keep").mkdir(parents=True)
        (outside / "ekit" / "skills" / "keep" / "file.md").write_text("not ours\n", encoding="utf-8")
        shutil.rmtree(self.root / "plugins")
        (self.root / "plugins").symlink_to(outside)
        self.addCleanup(shutil.rmtree, outside)
        with self.assertRaisesRegex(skills.CheckError, "must not contain symlinks"):
            skills.claude_plugin_apply(self.root)
        self.assertEqual((outside / "ekit" / "skills" / "keep" / "file.md").read_text(), "not ours\n")
        self.assertFalse((outside / "ekit" / "skills" / "automatic").exists())

    def test_a_hard_linked_copy_elsewhere_keeps_its_content(self) -> None:
        skills.claude_plugin_apply(self.root)
        generated = self.root / skills.CLAUDE_PLUGIN_DIR / "skills" / "automatic" / "SKILL.md"
        elsewhere = self.root / "hard-link.md"
        os.link(generated, elsewhere)
        before = elsewhere.read_bytes()
        (self.auto / "SKILL.md").write_text((self.auto / "SKILL.md").read_text() + "\nMore.\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        self.assertEqual(elsewhere.read_bytes(), before)
        self.assertIn("More.", generated.read_text())

    def test_a_generated_file_named_like_a_temporary_one_survives(self) -> None:
        (self.auto / "scripts" / ".run.sh.generated").write_text("a real file\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        target = self.root / skills.CLAUDE_PLUGIN_DIR / "skills" / "automatic" / "scripts"
        (self.auto / "scripts" / "run.sh").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        skills.claude_plugin_apply(self.root)
        self.assertEqual((target / ".run.sh.generated").read_text(), "a real file\n")
        self.assertIn("exit 1", (target / "run.sh").read_text())
        self.assertEqual(skills.claude_plugin_plan(self.root), {})

    def test_losing_one_execute_bit_is_planned(self) -> None:
        skills.claude_plugin_apply(self.root)
        generated = self.root / skills.CLAUDE_PLUGIN_DIR / "skills" / "automatic" / "scripts" / "run.sh"
        generated.chmod(0o655)
        self.assertEqual(skills.claude_plugin_plan(self.root), {"automatic/scripts/run.sh": "change"})

    def test_a_mode_only_change_is_planned_and_fixed(self) -> None:
        skills.claude_plugin_apply(self.root)
        generated = self.root / skills.CLAUDE_PLUGIN_DIR / "skills" / "automatic" / "scripts" / "run.sh"
        generated.chmod(0o644)
        self.assertEqual(skills.claude_plugin_plan(self.root), {"automatic/scripts/run.sh": "change"})
        skills.claude_plugin_apply(self.root)
        self.assertTrue(generated.stat().st_mode & 0o111)

    def test_the_mac_loads_the_local_plugin_and_not_the_accounts_copy(self) -> None:
        settings = self.root / "settings.json"
        self.assertEqual(len(skills.claude_plugin_settings_errors(settings)), 2)
        write_json(settings, {"enabledPlugins": {"ekit@elias-agent-skills": True, "ekit@synced": True}})
        self.assertEqual(len(skills.claude_plugin_settings_errors(settings)), 1)
        write_json(settings, {"enabledPlugins": {"ekit@elias-agent-skills": True, "ekit@synced": False}})
        self.assertEqual(skills.claude_plugin_settings_errors(settings), [])


class AntigravitySyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root, self.home = self.base / "repo", self.base / "home"
        make_repo(self.root)
        add_skill(self.root, "automatic")
        add_skill(self.root, "supporting-only", invocation=["supporting"])
        add_skill(self.root, "explicit-only", invocation=["explicit"])
        self.skills_target = self.home / ".agents" / "skills"
        self.global_target = self.home / ".codex" / "AGENTS.md"
        self.global_target.parent.mkdir(parents=True)
        self.global_target.write_text((self.root / "config" / "AGENTS.md").read_text())
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.home / ".agents" / "skill-backups")
        self.config_dir = self.home / ".gemini" / "config"
        self.rule_target = self.home / ".gemini" / "GEMINI.md"
        self.profiles = self.home / ".t3" / "userdata" / "providers" / "antigravity"
        self.profile = self.profiles / "profile-a"
        (self.profile / "config").mkdir(parents=True)
        self.backups = self.home / ".gemini" / "ekit-backups"
        self.environ = mock.patch.dict("os.environ", {"HOME": str(self.home)})
        self.environ.start()

    def tearDown(self) -> None:
        self.environ.stop()
        self.temporary.cleanup()

    def sync(self) -> skills.AntigravitySyncStatus:
        return skills.antigravity_sync_status(
            self.root, self.config_dir, self.profiles, self.skills_target, self.global_target,
            backup_root=self.backups,
        )

    def apply(self) -> Path | None:
        return skills.antigravity_sync_apply(
            self.root, self.config_dir, self.profiles, self.skills_target, self.global_target, self.backups,
        )

    def doctor(self) -> list[str]:
        return skills.antigravity_doctor(
            self.root, self.config_dir, self.profiles, self.skills_target, self.global_target,
            backup_root=self.backups,
        )

    def managed_bytes(self, text: bytes = b"# Old managed rule\n") -> bytes:
        return skills._antigravity_managed_content(text)

    def test_runtime_config_drops_profile_list_and_derives_profiles_root(self) -> None:
        raw = skills.read_json(REPOSITORY_ROOT / "config" / "runtime.json")
        self.assertNotIn("antigravity_t3_profiles", raw)
        self.assertNotIn("antigravity_t3_instances", raw)
        self.assertFalse(hasattr(skills, "antigravity_t3_profile"))
        config = skills.antigravity_runtime_config(REPOSITORY_ROOT)
        self.assertEqual(config["t3_antigravity_profiles"], config["t3_settings"].parent / "providers" / "antigravity")

    def test_preview_targets_global_root_rule_without_per_profile_writes(self) -> None:
        status = self.sync()
        self.assertEqual(status.rule_target, self.rule_target)
        self.assertTrue(status.rule_changed)
        self.assertEqual(status.stale_rules, [])
        self.assertTrue(status.link_changed)
        self.assertEqual(status.conflicts, [])
        self.assertFalse(self.rule_target.exists())
        self.assertFalse(self.config_dir.exists())

    def test_clean_install_without_profiles_passes_doctor_and_is_idempotent(self) -> None:
        self.profiles = self.home / ".t3" / "userdata" / "providers" / "not-created-yet"
        user_file = self.config_dir / "mcp_config.json"
        user_file.parent.mkdir(parents=True)
        user_file.write_text("{}\n")
        self.assertIsNotNone(self.apply())
        text = self.rule_target.read_text()
        self.assertTrue(text.startswith("<!-- ekit antigravity managed v1 sha256:"))
        self.assertIn("Managed Antigravity skill routing", text)
        self.assertIn("never own one: `supporting-only`", text)
        self.assertFalse((self.config_dir / "GEMINI.md").exists())
        link = self.config_dir / "skills"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), self.skills_target.resolve())
        self.assertEqual(user_file.read_text(), "{}\n")
        self.assertEqual(self.doctor(), [])
        self.assertIsNone(self.apply())

    def test_doctor_checks_existing_profile_link_and_stale_managed_copies(self) -> None:
        self.apply()
        # Existing profile without T3's root symlink fails doctor until T3 links it.
        errors = self.doctor()
        self.assertTrue(any("does not link" in item for item in errors))

        # Wrong link target fails doctor.
        other = self.home / "other.md"
        other.write_text("other\n")
        (self.profile / "GEMINI.md").symlink_to(other)
        self.assertTrue(any("points to" in item for item in self.doctor()))

        # Unmanaged real file at profile root fails doctor and is not deleted by apply.
        (self.profile / "GEMINI.md").unlink()
        (self.profile / "GEMINI.md").write_text("user profile rule\n")
        self.assertTrue(any("has a real file" in item for item in self.doctor()))
        self.assertIsNone(self.apply())
        self.assertEqual((self.profile / "GEMINI.md").read_text(), "user profile rule\n")

        # Valid symlink from profile root to ~/.gemini/GEMINI.md passes doctor.
        (self.profile / "GEMINI.md").unlink()
        (self.profile / "GEMINI.md").symlink_to(self.rule_target)
        self.assertEqual(self.doctor(), [])

        # Stale managed copy in profile config fails doctor even when the link is present.
        stale_copy = self.profile / "config" / "GEMINI.md"
        stale_copy.write_bytes(self.managed_bytes())
        self.assertTrue(any("Stale managed Antigravity rule copy" in item for item in self.doctor()))

    def test_migration_backs_up_and_removes_stale_managed_copies(self) -> None:
        profile_b = self.profiles / "profile-b"
        (profile_b / "config").mkdir(parents=True)
        legacy_cli = self.config_dir / "GEMINI.md"
        legacy_cli.parent.mkdir(parents=True)
        legacy_cli.write_bytes(self.managed_bytes(b"# Legacy CLI\n"))
        stale_profile_config = self.profile / "config" / "GEMINI.md"
        stale_profile_config.write_bytes(self.managed_bytes(b"# Legacy profile config\n"))
        stale_profile_root = profile_b / "GEMINI.md"
        stale_profile_root.write_bytes(self.managed_bytes(b"# Legacy profile root\n"))
        unmanaged_profile_config = profile_b / "config" / "GEMINI.md"
        unmanaged_profile_config.write_text("user personal rule\n")

        status = self.sync()
        self.assertEqual(status.stale_rules, [legacy_cli, stale_profile_config, stale_profile_root])
        self.assertTrue(any("Stale managed Antigravity rule copy" in item for item in self.doctor()))

        backup = self.apply()
        self.assertIsNotNone(backup)
        assert backup is not None
        self.assertTrue(self.rule_target.is_file())
        self.assertFalse(legacy_cli.exists())
        self.assertFalse(stale_profile_config.exists())
        self.assertFalse(stale_profile_root.exists())
        self.assertEqual(unmanaged_profile_config.read_text(), "user personal rule\n")

        snapshot = skills.read_json(backup / "snapshot.json")
        self.assertEqual(snapshot["schema"], 2)
        self.assertEqual(len(snapshot["removed_stale_rules"]), 3)
        for entry in snapshot["removed_stale_rules"]:
            self.assertTrue((backup / entry["backup"]).is_file())

        # Once T3 links both profiles on launch, doctor passes cleanly.
        (self.profile / "GEMINI.md").symlink_to(self.rule_target)
        (profile_b / "GEMINI.md").symlink_to(self.rule_target)
        self.assertEqual(self.doctor(), [])

    def test_rollback_restores_previous_files_and_link_from_backup_snapshot(self) -> None:
        legacy_cli = self.config_dir / "GEMINI.md"
        legacy_cli_bytes = self.managed_bytes(b"# Legacy CLI\n")
        legacy_cli.parent.mkdir(parents=True)
        legacy_cli.write_bytes(legacy_cli_bytes)
        stale_profile = self.profile / "config" / "GEMINI.md"
        stale_profile_bytes = self.managed_bytes(b"# Legacy profile\n")
        stale_profile.write_bytes(stale_profile_bytes)
        placeholder = self.config_dir / "skills"
        placeholder.mkdir()

        backup = self.apply()
        assert backup is not None
        self.assertTrue(self.rule_target.is_file())
        self.assertFalse(legacy_cli.exists())
        self.assertFalse(stale_profile.exists())
        self.assertTrue(placeholder.is_symlink())

        skills.antigravity_rollback(backup)
        self.assertFalse(self.rule_target.exists())
        self.assertEqual(legacy_cli.read_bytes(), legacy_cli_bytes)
        self.assertEqual(stale_profile.read_bytes(), stale_profile_bytes)
        self.assertTrue(placeholder.is_dir() and not placeholder.is_symlink())

        # Re-apply, update canonical instructions, apply again, then roll back the update.
        self.apply()
        previous_rule = self.rule_target.read_bytes()
        canonical = self.root / "config" / "AGENTS.md"
        canonical.write_text(canonical.read_text() + "\nUpdated canonical instruction.\n")
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.home / ".agents" / "skill-backups")
        update_backup = self.apply()
        assert update_backup is not None
        self.assertNotEqual(self.rule_target.read_bytes(), previous_rule)
        skills.antigravity_rollback(update_backup)
        self.assertEqual(self.rule_target.read_bytes(), previous_rule)
        self.assertTrue((self.config_dir / "skills").is_symlink())

        # Tampered backup file hash is refused before touching targets.
        tampered_backup = self.apply()
        assert tampered_backup is not None
        (tampered_backup / "GEMINI.md").write_bytes(b"tampered\n")
        with self.assertRaisesRegex(skills.CheckError, "hash mismatch"):
            skills.antigravity_rollback(tampered_backup)

    def test_rollback_refuses_post_sync_edits_and_malformed_snapshots_and_replaces_t3_link(self) -> None:
        stale_root = self.profile / "GEMINI.md"
        stale_root_bytes = self.managed_bytes(b"# Old profile root\n")
        stale_root.write_bytes(stale_root_bytes)

        backup = self.apply()
        assert backup is not None
        self.assertFalse(stale_root.exists())

        # Rollback refuses to clobber post-sync edits to ~/.gemini/GEMINI.md.
        edited_rule = self.rule_target.read_bytes() + b"post-sync edit\n"
        self.rule_target.write_bytes(edited_rule)
        with self.assertRaisesRegex(skills.CheckError, "changed after this sync"):
            skills.antigravity_rollback(backup)
        self.assertEqual(self.rule_target.read_bytes(), edited_rule)

        # Restore exact applied content, then simulate T3 creating <profile>/GEMINI.md -> ~/.gemini/GEMINI.md.
        self.rule_target.write_bytes(edited_rule[: -len(b"post-sync edit\n")])
        stale_root.symlink_to(self.rule_target)
        skills.antigravity_rollback(backup)
        self.assertFalse(self.rule_target.exists())
        self.assertTrue(stale_root.is_file() and not stale_root.is_symlink())
        self.assertEqual(stale_root.read_bytes(), stale_root_bytes)

        # Malformed snapshot raises CheckError, not KeyError.
        malformed = self.backups / "malformed"
        malformed.mkdir(parents=True)
        write_json(malformed / "snapshot.json", {"schema": 2, "rule": {}, "removed_stale_rules": []})
        with self.assertRaisesRegex(skills.CheckError, "Malformed"):
            skills.antigravity_rollback(malformed)

        # Rollback refuses if a real file was created at a removed stale target's path after apply.
        backup2 = self.apply()
        assert backup2 is not None
        stale_root.write_text("new user file\n")
        with self.assertRaisesRegex(skills.CheckError, "already exists after sync"):
            skills.antigravity_rollback(backup2)
        self.assertEqual(stale_root.read_text(), "new user file\n")

    def test_failed_apply_restores_the_empty_placeholder(self) -> None:
        placeholder = self.config_dir / "skills"
        placeholder.mkdir(parents=True)
        with mock.patch.object(Path, "symlink_to", side_effect=OSError("injected")):
            with self.assertRaisesRegex(OSError, "injected"):
                self.apply()
        self.assertTrue(placeholder.is_dir() and not placeholder.is_symlink())
        self.assertFalse(self.rule_target.exists())
        self.assertEqual(list(self.rule_target.parent.glob(".GEMINI.md.*")), [])

    def test_apply_replaces_empty_harness_placeholder_but_refuses_real_skills_folder(self) -> None:
        (self.config_dir / "skills").mkdir(parents=True)
        self.apply()
        self.assertTrue((self.config_dir / "skills").is_symlink())

        (self.config_dir / "skills").unlink()
        private = self.config_dir / "skills" / "private" / "SKILL.md"
        private.parent.mkdir(parents=True)
        private.write_text("private skill\n")
        self.assertTrue(any("not a link to the shared runtime" in item for item in self.sync().conflicts))
        with self.assertRaisesRegex(skills.CheckError, "Antigravity sync conflict"):
            self.apply()
        self.assertEqual(private.read_text(), "private skill\n")

    def test_unmanaged_rule_conflicts_and_managed_edit_is_drift(self) -> None:
        self.rule_target.parent.mkdir(parents=True, exist_ok=True)
        self.rule_target.write_text("user rules\n")
        self.assertTrue(any("not owned by this sync" in item for item in self.sync().conflicts))
        with self.assertRaisesRegex(skills.CheckError, "Antigravity sync conflict"):
            self.apply()
        self.assertEqual(self.rule_target.read_text(), "user rules\n")

        self.rule_target.unlink()
        self.apply()
        self.rule_target.write_bytes(self.rule_target.read_bytes() + b"manual edit\n")
        self.assertTrue(any("edited after" in item for item in self.sync().drift))
        self.assertTrue(any("edited after" in item for item in self.doctor()))

    def test_edited_stale_managed_profile_copy_is_drift_and_not_deleted(self) -> None:
        stale = self.profile / "config" / "GEMINI.md"
        edited = self.managed_bytes() + b"user edit\n"
        stale.write_bytes(edited)
        self.assertTrue(any("edited after" in item for item in self.sync().drift))
        with self.assertRaisesRegex(skills.CheckError, "drift"):
            self.apply()
        self.assertEqual(stale.read_bytes(), edited)

    def test_doctor_reports_missing_link_and_stale_rules(self) -> None:
        self.apply()
        (self.profile / "GEMINI.md").symlink_to(self.rule_target)
        (self.config_dir / "skills").unlink()
        self.assertTrue(any("skills link" in item and "missing" in item for item in self.doctor()))
        self.assertEqual(self.sync().link_state, "missing")
        self.apply()
        canonical = self.root / "config" / "AGENTS.md"
        canonical.write_text(canonical.read_text() + "\nUpdated canonical instruction.\n")
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.home / ".agents" / "skill-backups")
        self.assertTrue(any("differs from the canonical projection" in item for item in self.doctor()))

    def test_link_to_another_folder_is_drift(self) -> None:
        other = self.home / "elsewhere"
        other.mkdir()
        self.config_dir.mkdir(parents=True)
        (self.config_dir / "skills").symlink_to(other)
        self.assertTrue(any("points to" in item for item in self.sync().drift))
        with self.assertRaisesRegex(skills.CheckError, "drift"):
            self.apply()

    def test_failed_verification_restores_previous_rules_stale_copies_and_link(self) -> None:
        stale = self.profile / "config" / "GEMINI.md"
        stale_bytes = self.managed_bytes(b"# Old profile\n")
        stale.write_bytes(stale_bytes)
        self.apply()
        self.assertFalse(stale.exists())
        previous = self.rule_target.read_bytes()
        stale.write_bytes(stale_bytes)
        canonical = self.root / "config" / "AGENTS.md"
        canonical.write_text(canonical.read_text() + "\nUpdated canonical instruction.\n")
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.home / ".agents" / "skill-backups")
        with mock.patch.object(skills, "_verify_antigravity", side_effect=skills.CheckError("injected")):
            with self.assertRaisesRegex(skills.CheckError, "injected"):
                self.apply()
        self.assertEqual(self.rule_target.read_bytes(), previous)
        self.assertEqual(stale.read_bytes(), stale_bytes)
        self.assertTrue((self.config_dir / "skills").is_symlink())
        self.assertEqual(list(self.rule_target.parent.glob(".GEMINI.md.*")), [])
        self.assertEqual(list(stale.parent.glob(".GEMINI.md.*")), [])

    def test_failed_first_apply_removes_new_link_and_rules(self) -> None:
        with mock.patch.object(skills, "_verify_antigravity", side_effect=skills.CheckError("injected")):
            with self.assertRaisesRegex(skills.CheckError, "injected"):
                self.apply()
        self.assertFalse(self.rule_target.exists())
        self.assertFalse((self.config_dir / "skills").is_symlink())

    def test_shared_runtime_must_be_synced_first(self) -> None:
        self.global_target.write_text("stale instructions\n")
        self.assertTrue(self.sync().prerequisites)
        with self.assertRaisesRegex(skills.CheckError, "prerequisites"):
            self.apply()


class OpenCodeSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root, self.home = self.base / "repo", self.base / "home"
        make_repo(self.root)
        self.auto = add_skill(self.root, "automatic")
        self.support = add_skill(self.root, "supporting-only", invocation=["supporting"])
        self.explicit = add_skill(self.root, "explicit-only", invocation=["explicit"])
        self.mixed = add_skill(self.root, "automatic-supporting", invocation=["automatic", "supporting"])
        self.skills_target = self.home / ".agents" / "skills"
        self.global_target = self.home / ".codex" / "AGENTS.md"
        self.global_target.parent.mkdir(parents=True)
        self.global_target.write_text((self.root / "config" / "AGENTS.md").read_text())
        self.shared_backups = self.home / ".agents" / "skill-backups"
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.shared_backups)
        self.agents_target = self.home / ".config" / "opencode" / "AGENTS.md"
        self.backups = self.home / ".config" / "opencode" / "skill-backups" / "elias-agent-skills"
        self.environ = mock.patch.dict("os.environ", {"HOME": str(self.home)})
        self.environ.start()

    def tearDown(self) -> None:
        self.environ.stop()
        self.temporary.cleanup()

    def sync(self) -> skills.OpenCodeSyncStatus:
        return skills.opencode_sync_status(
            self.root, self.agents_target, self.skills_target, self.global_target,
            backup_root=self.backups,
        )

    def apply(self) -> Path | None:
        return skills.opencode_sync_apply(
            self.root, self.agents_target, self.skills_target, self.global_target, self.backups,
        )

    def test_shared_projection_enables_v2_loading_for_requested_skills(self) -> None:
        canonical_explicit = (self.explicit / "SKILL.md").read_bytes()
        projection = skills.runtime_projection(self.root, opencode_v2=True)
        self.assertIn(b"metadata:\n  opencode/autoinvoke: true", projection["explicit-only/SKILL.md"])
        self.assertNotIn(b"opencode/autoinvoke", projection["automatic/SKILL.md"])
        self.assertNotIn(b"opencode/autoinvoke", projection["supporting-only/SKILL.md"])
        self.assertNotIn(b"opencode/autoinvoke", projection["automatic-supporting/SKILL.md"])
        self.assertEqual((self.explicit / "SKILL.md").read_bytes(), canonical_explicit)
        self.assertNotIn(b"opencode/autoinvoke", skills.runtime_projection(self.root, opencode_v2=False)["explicit-only/SKILL.md"])

    def test_v2_sync_applies_metadata_only_to_generated_runtime(self) -> None:
        canonical_explicit = (self.explicit / "SKILL.md").read_bytes()
        with mock.patch.object(skills, "opencode_major_version", return_value=2):
            skills.sync_apply(self.root, self.skills_target, self.global_target, self.shared_backups)
        self.assertIn(b"opencode/autoinvoke: true", (self.skills_target / "explicit-only" / "SKILL.md").read_bytes())
        self.assertEqual((self.explicit / "SKILL.md").read_bytes(), canonical_explicit)

    def test_projection_preserves_existing_skill_metadata_and_normalizes_policy(self) -> None:
        source = (
            b"---\nname: explicit-only\nmetadata:\n  author: Elias\n  opencode/autoinvoke: true\n---\n\n# Skill\n"
        )
        projected = skills._opencode_skill_text(source, ["explicit"])
        self.assertIn(b"  author: Elias\n", projected)
        self.assertIn(b"  opencode/autoinvoke: true\n", projected)
        self.assertEqual(projected.count(b"opencode/autoinvoke:"), 1)

    def test_major_version_detection_selects_only_verified_v2_behavior(self) -> None:
        skills.opencode_major_version.cache_clear()
        with mock.patch.object(skills.shutil, "which", return_value="/usr/local/bin/opencode"), mock.patch.object(
            skills.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "opencode 2.1.0\n", ""),
        ):
            self.assertEqual(skills.opencode_major_version(), 2)
        skills.opencode_major_version.cache_clear()
        with mock.patch.object(skills.shutil, "which", return_value="/usr/local/bin/opencode"), mock.patch.object(
            skills.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "opencode 1.12.3\n", ""),
        ):
            self.assertEqual(skills.opencode_major_version(), 1)
        skills.opencode_major_version.cache_clear()
        with mock.patch.object(skills.shutil, "which", return_value=None):
            self.assertIsNone(skills.opencode_major_version())
        skills.opencode_major_version.cache_clear()

    def test_preview_reports_invocation_mapping_and_shared_runtime_prerequisite(self) -> None:
        self.skills_target = self.home / ".agents" / "missing-skills"
        with mock.patch.object(skills, "opencode_major_version", return_value=1):
            status = self.sync()
        self.assertTrue(any("shared Agent Skills runtime needs sync" in item for item in status.prerequisites))
        self.assertEqual(status.routing["automatic"], ["automatic", "automatic-supporting"])
        self.assertEqual(status.routing["supporting_only"], ["supporting-only"])
        self.assertEqual(status.routing["explicit"], ["explicit-only"])
        self.assertEqual(len(status.limitations), 2)

    def test_apply_preserves_other_opencode_files_and_is_idempotent(self) -> None:
        user_config = self.agents_target.parent / "opencode.json"
        private_skill = self.agents_target.parent / "skills" / "private-skill" / "SKILL.md"
        user_config.parent.mkdir(parents=True)
        user_config.write_text('{"model":"user/model"}\n')
        private_skill.parent.mkdir(parents=True)
        private_skill.write_text("private OpenCode skill\n")
        backup = self.apply()
        self.assertIsNotNone(backup)
        self.assertTrue(self.agents_target.is_file())
        self.assertIn("never own one: `supporting-only`", self.agents_target.read_text())
        self.assertEqual(user_config.read_text(), '{"model":"user/model"}\n')
        self.assertEqual(private_skill.read_text(), "private OpenCode skill\n")
        self.assertEqual(skills.opencode_doctor(
            self.root, self.agents_target, self.skills_target, self.global_target,
            backup_root=self.backups,
        ), [])
        self.assertIsNone(self.apply())

    def test_apply_refuses_unmanaged_instruction_file_and_detects_managed_drift(self) -> None:
        self.agents_target.parent.mkdir(parents=True)
        self.agents_target.write_text("user-owned OpenCode instructions\n")
        status = self.sync()
        self.assertTrue(any("not owned by this sync" in item for item in status.conflicts))
        with self.assertRaisesRegex(skills.CheckError, "OpenCode sync conflict"):
            self.apply()
        self.assertEqual(self.agents_target.read_text(), "user-owned OpenCode instructions\n")

        self.agents_target.unlink()
        self.apply()
        self.agents_target.write_bytes(self.agents_target.read_bytes() + b"manual edit\n")
        self.assertTrue(any("edited after" in item for item in self.sync().drift))
        with self.assertRaisesRegex(skills.CheckError, "OpenCode runtime drift"):
            self.apply()

    def test_apply_refuses_overlapping_managed_and_backup_targets(self) -> None:
        status = skills.opencode_sync_status(
            self.root, self.skills_target / "AGENTS.md", self.skills_target,
            self.global_target, backup_root=self.backups,
        )
        self.assertTrue(any("must be separate" in item for item in status.conflicts))
        with self.assertRaisesRegex(skills.CheckError, "OpenCode sync conflict"):
            skills.opencode_sync_apply(
                self.root, self.skills_target / "AGENTS.md", self.skills_target,
                self.global_target, self.backups,
            )
        status = skills.opencode_sync_status(
            self.root, self.root / "AGENTS.md", self.skills_target,
            self.global_target, backup_root=self.backups,
        )
        self.assertTrue(any("outside the canonical repository" in item for item in status.conflicts))

        overlapping_backups = self.skills_target / "backups"
        status = skills.opencode_sync_status(
            self.root, self.agents_target, self.skills_target, self.global_target,
            backup_root=overlapping_backups,
        )
        self.assertTrue(any("backup directory must be separate" in item for item in status.conflicts))

    def test_failed_verification_restores_previous_managed_instructions(self) -> None:
        self.apply()
        previous = self.agents_target.read_bytes()
        canonical = self.root / "config" / "AGENTS.md"
        canonical.write_text(canonical.read_text() + "\nUpdated canonical instruction.\n")
        skills.sync_apply(self.root, self.skills_target, self.global_target, self.shared_backups)
        with mock.patch.object(skills, "_verify_opencode", side_effect=skills.CheckError("injected")):
            with self.assertRaisesRegex(skills.CheckError, "injected"):
                self.apply()
        self.assertEqual(self.agents_target.read_bytes(), previous)


class RoutingFixtureTests(unittest.TestCase):
    def test_active_requested_workflows_stay_model_loadable(self) -> None:
        bundles = [item for item in skills.discover(REPOSITORY_ROOT) if item["lifecycle"] == "skills"
                   and "explicit" in skills.read_json(item["path"] / "metadata.json")["invocation"]]
        self.assertTrue(bundles)
        shared = skills.runtime_projection(REPOSITORY_ROOT, opencode_v2=True, include_private=False)
        claude, _ = skills.claude_projection(REPOSITORY_ROOT)
        for item in bundles:
            with self.subTest(skill=item["id"]):
                path = f"{item['id']}/SKILL.md"
                self.assertNotIn(b"disable-model-invocation: true", shared[path])
                self.assertNotIn(b"disable-model-invocation", claude[path])
                self.assertIn(b"opencode/autoinvoke: true", shared[path])
                self.assertIn(b"allow_implicit_invocation: true", shared[f"{item['id']}/agents/openai.yaml"])

    def test_routing_scenarios_reference_owned_skills_and_authority(self) -> None:
        scenarios = json.loads((REPOSITORY_ROOT / "evals" / "routing.json").read_text())
        bundles = skills.discover(REPOSITORY_ROOT)
        by_id = {item["id"]: item for item in bundles}
        metadata_by_id = {
            item["id"]: skills.read_json(item["path"] / "metadata.json")
            for item in bundles
        }
        self.assertGreaterEqual(len(scenarios), 10)
        for scenario in scenarios:
            with self.subTest(request=scenario["request"]):
                if scenario.get("no_fit"):
                    self.assertNotIn("owner", scenario)
                    self.assertTrue(scenario["authority_stop"].strip())
                    for forbidden in scenario.get("must_not_execute", []):
                        self.assertIn(forbidden, by_id)
                    continue
                self.assertIn(scenario["owner"], by_id)
                expected_lifecycle = "candidates" if scenario.get("candidate") else "skills"
                self.assertEqual(by_id[scenario["owner"]]["lifecycle"], expected_lifecycle)
                self.assertTrue(scenario["authority_stop"].strip())
                for support in scenario.get("supports", []):
                    self.assertIn(support, by_id)
                    self.assertEqual(by_id[support]["lifecycle"], "skills")
                metadata = metadata_by_id[scenario["owner"]]
                if "explicit" in scenario:
                    self.assertIsInstance(scenario["explicit"], bool)
                if scenario.get("explicit"):
                    self.assertIn("explicit", metadata["invocation"])
                if scenario.get("next"):
                    self.assertIn(scenario["next"], by_id)
        covered_explicit = {
            scenario["owner"]
            for scenario in scenarios
            if scenario.get("explicit") and not scenario.get("no_fit")
        }
        explicit_primaries = sorted(
            item["id"]
            for item in bundles
            if item["lifecycle"] == "skills"
            and "explicit" in metadata_by_id[item["id"]]["invocation"]
            and "supporting" not in metadata_by_id[item["id"]]["invocation"]
        )
        missing = [skill_id for skill_id in explicit_primaries if skill_id not in covered_explicit]
        self.assertEqual(missing, [], f"Missing explicit routing cases for active explicit primary skills: {missing}")


class SourceUpdateTests(unittest.TestCase):
    def test_repository_root_path_uses_the_commit_tree(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "upstream"
            repo.mkdir(); git(repo, "init", "--quiet"); git(repo, "config", "user.email", "test@example.com"); git(repo, "config", "user.name", "Test")
            (repo / "SKILL.md").write_text("one\n")
            git(repo, "add", "."); git(repo, "commit", "--quiet", "-m", "one")
            pinned = git(repo, "rev-parse", "HEAD")
            tree = git(repo, "rev-parse", "HEAD^{tree}")
            source = {"repository": str(repo), "ref": pinned, "path": ".", "digest": f"git-tree:{tree}"}
            result = skills.inspect_source_update(source)
            self.assertEqual(result.status, "unchanged")
            self.assertEqual(result.pinned_digest, f"git-tree:{tree}")

    def test_exact_path_object_detects_unchanged_and_changed_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "upstream"
            repo.mkdir(); git(repo, "init", "--quiet"); git(repo, "config", "user.email", "test@example.com"); git(repo, "config", "user.name", "Test")
            (repo / "skill").mkdir(); (repo / "skill" / "SKILL.md").write_text("one\n")
            git(repo, "add", "."); git(repo, "commit", "--quiet", "-m", "one")
            pinned = git(repo, "rev-parse", "HEAD")
            source = {"repository": str(repo), "ref": pinned, "path": "skill", "digest": f"git-commit:{pinned}"}
            unchanged = skills.inspect_source_update(source)
            self.assertEqual(unchanged.status, "unchanged")
            self.assertTrue(unchanged.pinned_digest.startswith("git-tree:"))
            (repo / "unrelated.txt").write_text("unrelated\n"); git(repo, "add", "."); git(repo, "commit", "--quiet", "-m", "unrelated")
            self.assertEqual(skills.inspect_source_update(source).status, "unchanged")
            (repo / "skill" / "SKILL.md").write_text("two\n"); git(repo, "add", "."); git(repo, "commit", "--quiet", "-m", "two")
            self.assertEqual(skills.inspect_source_update(source).status, "review available")

    def test_recorded_tree_digest_is_verified(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "upstream"
            repo.mkdir(); git(repo, "init", "--quiet"); git(repo, "config", "user.email", "test@example.com"); git(repo, "config", "user.name", "Test")
            (repo / "skill").mkdir(); (repo / "skill" / "SKILL.md").write_text("one\n")
            git(repo, "add", "."); git(repo, "commit", "--quiet", "-m", "one")
            pinned = git(repo, "rev-parse", "HEAD")
            source = {"repository": str(repo), "ref": pinned, "path": "skill", "digest": "git-tree:" + "0" * 40}
            self.assertEqual(skills.inspect_source_update(source).status, "invalid")

    def test_grouped_update_check_fetches_once_and_returns_each_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary); upstream = base / "upstream"; catalog = base / "catalog"
            upstream.mkdir(); git(upstream, "init", "--quiet"); git(upstream, "config", "user.email", "test@example.com"); git(upstream, "config", "user.name", "Test")
            (upstream / "one").mkdir(); (upstream / "two").mkdir()
            (upstream / "one" / "SKILL.md").write_text("one\n"); (upstream / "two" / "SKILL.md").write_text("two\n")
            git(upstream, "add", "."); git(upstream, "commit", "--quiet", "-m", "initial")
            pinned = git(upstream, "rev-parse", "HEAD")
            make_repo(catalog)
            for skill_id, path in (("one", "one"), ("two", "two")):
                add_skill(catalog, skill_id, origin="adapted", sources=[{
                    "repository": str(upstream), "ref": pinned, "path": path,
                    "digest": f"git-commit:{pinned}", "license": "mit-test",
                    "use": "adapted", "changes": "Adapted for the catalog.",
                }])
            results = skills.source_updates(catalog)
            self.assertEqual(len(results), 2)
            self.assertEqual({result.status for result in results}, {"unchanged"})


class WorkflowPathsTests(unittest.TestCase):
    def test_valid_paths_generate_readme_table_and_pass_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "alpha")
            add_skill(root, "beta")
            add_skill(root, "gamma")
            write_json(root / "config" / "paths.json", {
                "schema": 1,
                "paths": [
                    {
                        "situation": "Run a workflow",
                        "steps": [
                            {"skill": "alpha", "before": "Explicit", "after": "(first step)"},
                            {"text": "review manually"},
                            {"skill": "beta", "before": "Add", "label": "“Beta mode”", "after": "at the end"},
                        ],
                    },
                    {
                        "situation": "With comma notes",
                        "steps": [{"skill": "alpha"}],
                        "notes": ", with `beta` and `gamma` when needed",
                    },
                    {
                        "situation": "With semicolon notes",
                        "steps": [{"skill": "alpha"}],
                        "notes": "use `beta` when needed",
                    },
                ],
            })
            self.assertTrue(any("stale" in error for error in skills.check_repo(root)))
            updated = skills.catalog_apply(root)
            self.assertEqual(updated, [root / "README.md"])
            self.assertEqual(skills.check_repo(root), [])
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn(
                "| Run a workflow | Explicit `alpha` (first step) → review manually → Add “Beta mode” at the end |",
                readme,
            )
            self.assertIn("| With comma notes | `alpha`, with `beta` and `gamma` when needed |", readme)
            self.assertIn("| With semicolon notes | `alpha`; use `beta` when needed |", readme)

    def test_hand_edited_readme_table_and_missing_markers_fail_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "alpha")
            write_json(root / "config" / "paths.json", {
                "schema": 1,
                "paths": [{"situation": "Task", "steps": [{"skill": "alpha"}]}],
            })
            skills.catalog_apply(root)
            self.assertEqual(skills.check_repo(root), [])
            readme = root / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace("`alpha`", "`alpha` edited"), encoding="utf-8")
            errors = skills.check_repo(root)
            self.assertTrue(any("workflow table is stale" in error for error in errors))
            readme.write_text("# No markers\n", encoding="utf-8")
            errors = skills.check_repo(root)
            self.assertTrue(any("generated section" in error for error in errors))

    def test_unknown_candidate_and_paused_skills_in_paths_and_notes_fail_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "active-one")
            add_skill(root, "candidate-one", lifecycle="candidates")
            add_skill(root, "paused-one", lifecycle="paused")
            write_json(root / "config" / "paths.json", {
                "schema": 1,
                "paths": [
                    {"situation": "Unknown", "steps": [{"skill": "missing-skill"}]},
                    {"situation": "Candidate", "steps": [{"skill": "candidate-one"}]},
                    {"situation": "Paused", "steps": [{"skill": "paused-one"}]},
                    {"situation": "Notes unknown", "steps": [{"skill": "active-one"}], "notes": "see `ghost-skill`"},
                    {"situation": "Notes paused", "steps": [{"skill": "active-one"}], "notes": "see `paused-one`"},
                ],
            })
            errors = skills.check_repo(root)
            self.assertTrue(any("step 1 references unknown skill missing-skill" in error for error in errors))
            self.assertTrue(any("step 1 references inactive skill candidate-one (candidates)" in error for error in errors))
            self.assertTrue(any("step 1 references inactive skill paused-one (paused)" in error for error in errors))
            self.assertTrue(any("notes references unknown skill ghost-skill" in error for error in errors))
            self.assertTrue(any("notes references inactive skill paused-one (paused)" in error for error in errors))

    def test_malformed_paths_config_fails_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "alpha")
            write_json(root / "config" / "paths.json", {
                "schema": 2,
                "extra": True,
                "paths": [
                    {"situation": "", "steps": []},
                    {"situation": "Duplicate", "steps": [{"skill": "alpha"}]},
                    {"situation": "duplicate", "steps": [{"skill": "alpha"}]},
                    {"situation": "Both", "steps": [{"skill": "alpha", "text": "clash"}]},
                    {"situation": "Neither", "steps": [{}]},
                    {"situation": "Bad notes", "steps": [{"text": "ok"}], "notes": "line1\nline2"},
                    {"situation": "Text extras", "steps": [{"text": "ok", "before": "nope"}]},
                ],
            })
            errors = skills.check_repo(root)
            self.assertTrue(any("schema must be 1" in error for error in errors))
            self.assertTrue(any("unexpected keys extra" in error for error in errors))
            self.assertTrue(any("situation must be a non-empty single-line string" in error for error in errors))
            self.assertTrue(any("duplicate situation" in error for error in errors))
            self.assertTrue(any("must define either skill or text" in error for error in errors))
            self.assertTrue(any("notes must be a non-empty single-line string" in error for error in errors))
            self.assertTrue(any("unexpected keys before" in error for error in errors))

    def test_regenerating_unchanged_inputs_is_byte_identical_and_preview_is_read_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            add_skill(root, "alpha")
            write_json(root / "config" / "paths.json", {
                "schema": 1,
                "paths": [{"situation": "Task", "steps": [{"skill": "alpha"}]}],
            })
            readme = root / "README.md"
            before_preview = readme.read_bytes()
            with mock.patch.object(skills, "ROOT", root):
                preview_out = io.StringIO()
                with contextlib.redirect_stdout(preview_out):
                    rc = skills.command_catalog(skills.argparse.Namespace(apply=False))
                self.assertEqual(rc, 0)
                self.assertIn("README.md: change", preview_out.getvalue())
                self.assertIn("+| Task | `alpha` |", preview_out.getvalue())
                self.assertEqual(readme.read_bytes(), before_preview)

                apply_out = io.StringIO()
                with contextlib.redirect_stdout(apply_out):
                    rc = skills.command_catalog(skills.argparse.Namespace(apply=True))
                self.assertEqual(rc, 0)
                self.assertIn("Updated: README.md", apply_out.getvalue())

                after_first = readme.read_bytes()
                self.assertNotEqual(after_first, before_preview)

                second_preview = io.StringIO()
                with contextlib.redirect_stdout(second_preview):
                    rc = skills.command_catalog(skills.argparse.Namespace(apply=False))
                self.assertEqual(rc, 0)
                self.assertIn("README.md: unchanged", second_preview.getvalue())

            self.assertEqual(skills.catalog_apply(root), [])
            self.assertEqual(readme.read_bytes(), after_first)

    def test_repository_readme_workflow_table_is_generated_and_current(self) -> None:
        plan = skills.catalog_plan(REPOSITORY_ROOT)
        self.assertIn(REPOSITORY_ROOT / "README.md", plan)
        self.assertIn(REPOSITORY_ROOT / skills.SKILL_CATALOGUE_FILE, plan)
        for path, (current, desired) in plan.items():
            self.assertEqual(current, desired, f"{path} is out of date with its inputs")


class SkillCatalogueTests(unittest.TestCase):
    def _add_workflows(self, root: Path) -> Path:
        bundle = add_skill(root, "workflows", group="agent-system", invocation=["explicit"])
        skill_md = bundle / "SKILL.md"
        skill_md.write_text(
            skill_md.read_text(encoding="utf-8") + "\nRead [the Skill catalogue](references/skill-catalogue.md).\n",
            encoding="utf-8",
        )
        return bundle

    def test_catalogue_lists_active_skills_and_excludes_inactive_and_detects_staleness(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            self._add_workflows(root)
            local_bundle = add_skill(root, "alpha", group="software-workflows", role="lead")
            stop_bundle = add_skill(
                root,
                "beta",
                group="software-workflows",
                invocation=["explicit"],
                authority_stop="Stops before merging or deploying.",
                dependencies=["alpha"],
            )
            add_skill(root, "later-candidate", lifecycle="candidates")
            add_skill(root, "sleeping-paused", lifecycle="paused")
            write_json(root / "config" / "paths.json", {
                "schema": 1,
                "paths": [{"situation": "Ship a slice", "steps": [{"skill": "alpha"}, {"skill": "beta"}]}],
            })

            errors = skills.check_repo(root)
            self.assertTrue(any("Skill catalogue is stale" in error for error in errors), errors)

            updated = skills.catalog_apply(root)
            catalogue = root / skills.SKILL_CATALOGUE_FILE
            self.assertEqual(set(updated), {root / "README.md", catalogue})
            self.assertEqual(skills.check_repo(root), [])

            text = catalogue.read_text(encoding="utf-8")
            self.assertIn("Active skills: 3", text)
            self.assertIn("### software-workflows", text)
            self.assertIn("### agent-system", text)
            self.assertIn("| `alpha` | automatic | lead | 2026-09-10 | 2026-09-14 | Exercise alpha when its exact workflow applies. | none | No external side effects |", text)
            self.assertIn("| `beta` | explicit | either | 2026-09-10 | 2026-09-14 | Exercise beta when its exact workflow applies. | `alpha` | Stops before merging or deploying. |", text)
            self.assertIn("| `workflows` | explicit | either |", text)
            self.assertIn("| Ship a slice | `alpha` → `beta` |", text)
            self.assertNotIn("later-candidate", text)
            self.assertNotIn("sleeping-paused", text)

            # Regenerating unchanged inputs is byte-identical.
            first_bytes = catalogue.read_bytes()
            self.assertEqual(skills.catalog_apply(root), [])
            self.assertEqual(catalogue.read_bytes(), first_bytes)

            # Editing the catalogue directly fails check.
            catalogue.write_text(text + "\nHand edit.\n", encoding="utf-8")
            self.assertTrue(any("Skill catalogue is stale" in error for error in skills.check_repo(root)))
            skills.catalog_apply(root)
            self.assertEqual(skills.check_repo(root), [])

            # Editing metadata without regenerating fails check.
            meta_path = stop_bundle / "metadata.json"
            meta = skills.read_json(meta_path)
            meta["authority_stop"] = "Stops before publishing."
            write_json(meta_path, meta)
            self.assertTrue(any("Skill catalogue is stale" in error for error in skills.check_repo(root)))
            skills.catalog_apply(root)
            self.assertEqual(skills.check_repo(root), [])
            self.assertIn("Stops before publishing.", catalogue.read_text(encoding="utf-8"))

            # Editing SKILL.md description without regenerating fails check.
            skill_path = local_bundle / "SKILL.md"
            skill_path.write_text(
                skill_path.read_text(encoding="utf-8").replace("exact workflow", "updated workflow"),
                encoding="utf-8",
            )
            self.assertTrue(any("Skill catalogue is stale" in error for error in skills.check_repo(root)))
            skills.catalog_apply(root)
            self.assertEqual(skills.check_repo(root), [])

    def test_catalogue_dates_come_from_metadata_not_git_history(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            self._add_workflows(root)
            alpha = add_skill(root, "alpha")
            candidate = add_skill(root, "later-candidate", lifecycle="candidates")
            meta = skills.read_json(alpha / "metadata.json")
            meta["added"] = "2026-10-10"
            meta["reviewed"] = "2026-10-20"
            write_json(alpha / "metadata.json", meta)
            candidate_meta_path = candidate / "metadata.json"
            candidate_meta = skills.read_json(candidate_meta_path)
            candidate_meta["reviewed"] = "2026-12-31"
            write_json(candidate_meta_path, candidate_meta)

            skills.catalog_apply(root)
            catalogue = root / skills.SKILL_CATALOGUE_FILE
            text = catalogue.read_text(encoding="utf-8")
            self.assertIn("Generated: 2026-10-20 ", text)
            self.assertIn("| `alpha` | automatic | either | 2026-10-10 | 2026-10-20 |", text)

            # Committing on any later day leaves the catalogue current.
            git(root, "init", "--quiet")
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com",
                "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com",
                "GIT_AUTHOR_DATE": "2027-03-03T12:00:00Z", "GIT_COMMITTER_DATE": "2027-03-03T12:00:00Z",
            }
            subprocess.run(["git", "add", "."], cwd=root, check=True, capture_output=True, env=env)
            subprocess.run(["git", "commit", "--quiet", "-m", "later"], cwd=root, check=True, capture_output=True, env=env)
            self.assertEqual(skills.check_repo(root), [])
            self.assertEqual(skills.catalog_apply(root), [])
            self.assertEqual(catalogue.read_text(encoding="utf-8"), text)

    def test_metadata_requires_an_iso_added_date(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            bundle = add_skill(root, "alpha")
            meta = skills.read_json(bundle / "metadata.json")
            meta["added"] = "last week"
            write_json(bundle / "metadata.json", meta)
            self.assertTrue(any("added must be an ISO date" in error for error in skills.check_repo(root)))
            del meta["added"]
            write_json(bundle / "metadata.json", meta)
            self.assertTrue(any("added must be an ISO date" in error for error in skills.check_repo(root)))
            meta["added"] = "20260101"
            write_json(bundle / "metadata.json", meta)
            self.assertTrue(any("added must be an ISO date" in error for error in skills.check_repo(root)))

    def test_invalid_active_bundles_report_errors_instead_of_crashing_the_catalogue(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            self._add_workflows(root)
            broken_invocation = add_skill(root, "alpha")
            meta = skills.read_json(broken_invocation / "metadata.json")
            meta["invocation"] = None
            write_json(broken_invocation / "metadata.json", meta)
            missing_skill_md = add_skill(root, "beta")
            (missing_skill_md / "SKILL.md").unlink()
            errors = skills.check_repo(root)
            self.assertTrue(errors)
            self.assertFalse(any("Skill catalogue is stale" in error for error in errors), errors)
            with self.assertRaises(skills.CheckError):
                skills.catalog_plan(root)

    def test_symlinked_catalogue_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); make_repo(root)
            self._add_workflows(root)
            target = root / "elsewhere.md"
            target.write_text("outside\n", encoding="utf-8")
            catalogue = root / skills.SKILL_CATALOGUE_FILE
            catalogue.parent.mkdir(parents=True, exist_ok=True)
            catalogue.symlink_to(target)
            with self.assertRaises(skills.CheckError):
                skills.catalog_apply(root)
            self.assertEqual(target.read_text(encoding="utf-8"), "outside\n")

            catalogue.unlink()
            references = catalogue.parent
            references.rmdir()
            outside_dir = root / "outside-references"
            outside_dir.mkdir()
            references.symlink_to(outside_dir, target_is_directory=True)
            with self.assertRaises(skills.CheckError):
                skills.catalog_apply(root)
            self.assertEqual(list(outside_dir.iterdir()), [])

    def test_repository_skill_catalogue_covers_all_active_skills_and_no_inactive(self) -> None:
        text = (REPOSITORY_ROOT / skills.SKILL_CATALOGUE_FILE).read_text(encoding="utf-8")
        bundles = skills.discover(REPOSITORY_ROOT)
        active = [item for item in bundles if item["lifecycle"] == "skills"]
        inactive = [item for item in bundles if item["lifecycle"] != "skills"]
        self.assertIn(f"Active skills: {len(active)}", text)
        for item in active:
            self.assertIn(f"| `{item['id']}` |", text)
            meta = skills.read_json(item["path"] / "metadata.json")
            if "authority_stop" in meta:
                self.assertIn(skills._md_cell(meta["authority_stop"]), text)
        for item in inactive:
            self.assertNotIn(f"| `{item['id']}` |", text)


if __name__ == "__main__":
    unittest.main()
