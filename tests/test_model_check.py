import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("model_check", ROOT / "evals" / "model-check" / "check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


class ModelCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "one"
        self.folder.mkdir()

    def request(self, **changes):
        body = {"name": "one", "model": "claude-test-1", "ekit": "a" * 40, "claude_code": "2.1.357", "skills": ["last-item"], "runs": 1, "workflow_runs": 0, "approved_sessions": 2}
        path = self.folder / "request.json"
        path.write_text(json.dumps(body | changes))
        return path

    def record(self, arm, **changes):
        return {"case": "last-item", "arm": arm, "run": 1, "cost_usd": 0.5, "checks": 4, "passed": 4, "failed": [], "error": None} | changes

    def summary(self, records):
        saved = self.folder / "skills" / "last-item"
        saved.mkdir(parents=True)
        (saved / "records.json").write_text(json.dumps(records))
        with redirect_stdout(StringIO()):
            check.summarise(Namespace(folder=self.folder))
        return (self.folder / "SUMMARY.md").read_text()

    def test_counts_both_sides_and_every_workflow_version(self):
        self.assertEqual(check.read_request(self.request(runs=3, workflow_runs=2, approved_sessions=10))["sessions"], 10)

    def test_can_skip_the_runs_without_ekit(self):
        self.assertEqual(check.read_request(self.request(runs=2, plain=False))["sessions"], 2)
        self.request(plain=False)
        self.assertNotIn("Incomplete", self.summary([self.record("ekit")]))

    def test_a_check_without_the_plain_runs_finishes_cleanly(self):
        def finish(command, **_):
            trace = self.folder / "kept" / "run" / "trace.jsonl"
            trace.parent.mkdir(parents=True)
            workspace = self.folder / "workspace"
            workspace.mkdir()
            trace.write_text(json.dumps({"type": "system", "subtype": "init", "cwd": str(workspace)}))
            out = Path(command[command.index("--output-dir") + 1])
            out.mkdir(parents=True)
            run = {"durationSeconds": 1, "costUsd": 0.5, "turns": 1, "tracePath": str(trace), "graders": []}
            (out / "aggregate-result.json").write_text(json.dumps({"cases": [{"arms": {"with": [run]}}]}))
            self.assertIn("--no-plain", command)
            return Namespace(returncode=0)

        request = check.read_request(self.request(plain=False))
        with patch.object(check.subprocess, "run", finish):
            self.assertEqual(check.run_skill(request, "last-item", self.folder), 0)

    def test_plans_one_job_per_task_and_one_per_workflow_session(self):
        labels = [part["label"] for part in check.parts(check.read_request(self.request(workflow_runs=1, workflow_arms=["full", "tailored", "raw"], approved_sessions=5)))]
        self.assertEqual(labels, ["skill-last-item", "workflow-full-1", "workflow-tailored-1", "workflow-raw-1"])

    def test_only_screen_tasks_get_a_browser(self):
        parts = check.parts(check.read_request(self.request(skills=["last-item", "billing-screen", "polish-t01"], approved_sessions=6)))
        self.assertEqual([part["browser"] for part in parts], [False, True, True])

    def test_every_task_leaves_out_the_screens_nothing_can_score(self):
        cases = check.read_request(self.request(skills=["*"], approved_sessions=1000))["skills"]
        self.assertIn("billing-screen", cases)
        self.assertFalse([case for case in cases if case.startswith(("polish-", "replay-", "ios-", "apple-"))])

    def test_counts_every_fresh_session_of_a_planning_project(self):
        request = check.read_request(self.request(skills=[], runs=0, workflow_runs=3, workflow_project="choir-sharing", workflow_arms=["before", "full"], ekit_before="b" * 40, approved_sessions=12))
        self.assertEqual((request["sessions"], len(check.parts(request))), (12, 6))
        request = check.read_request(self.request(skills=[], runs=0, workflow_runs=1, workflow_project="first-rounds", workflow_arms=["before", "full"], ekit_before="b" * 40, approved_sessions=16))
        self.assertEqual((request["sessions"], len(check.parts(request))), (16, 2))

    def test_the_before_version_needs_its_commit(self):
        for change in ({"workflow_arms": ["before"]}, {"ekit_before": "b" * 40}):
            with self.subTest(change), self.assertRaisesRegex(SystemExit, "ekit_before"):
                check.read_request(self.request(**change))

    def test_a_negative_count_cannot_hide_sessions(self):
        for change in ({"runs": -1, "workflow_runs": 2}, {"workflow_runs": -1}, {"runs": 1.5}, {"approved_sessions": "9"}):
            with self.subTest(change), self.assertRaisesRegex(SystemExit, "whole number"):
                check.read_request(self.request(**change))

    def test_refuses_more_sessions_than_approved(self):
        with self.assertRaisesRegex(SystemExit, "needs 6 long sessions, but only 2 are approved"):
            check.read_request(self.request(runs=3))

    def test_refuses_values_that_could_reach_a_shell_or_another_folder(self):
        for change in ({"model": "x; id"}, {"name": "../other"}, {"ekit": "main"}, {"skills": ["../x"]}, {"workflow_project": "../x"}, {"workflow_arms": ["other"]}, {"run": 3}):
            with self.subTest(change), self.assertRaises(SystemExit):
                check.read_request(self.request(**change))

    def test_summary_names_missed_checks(self):
        self.request()
        text = self.summary([self.record("ekit"), self.record("raw", passed=3, failed=["sells once"])])
        self.assertIn("| last-item | 4 of 4 | 3 of 4 | $0.50 / $0.50 |", text)
        self.assertIn("**last-item, raw 1:** sells once", text)
        self.assertNotIn("Incomplete", text)

    def test_summary_flags_missing_failed_and_unscored_runs(self):
        self.request()
        for number, records in enumerate(([self.record("ekit")], [self.record("ekit"), self.record("raw", error="rate limit")], [self.record("ekit"), self.record("raw", checks_broke="no output")])):
            with self.subTest(number):
                self.folder = Path(self.temp.name) / f"part-{number}"
                self.folder.mkdir()
                self.request()
                self.assertIn("Incomplete: 1 of 2 runs", self.summary(records))

    def test_copies_files_out_of_a_locked_run(self):
        kept = self.folder / "kept"
        (kept / "sealed" / "home" / "cwd").mkdir(parents=True)
        (kept / "sealed" / "home" / "cwd" / "a.ts").write_text("x")
        (kept / "sealed").chmod(0)
        check.copy_workspace(kept / "out" / "trace.jsonl", kept / "home" / "cwd", self.folder / "copy")
        self.assertEqual((self.folder / "copy" / "a.ts").read_text(), "x")

    def test_checks_get_no_credentials(self):
        with patch.dict(os.environ, {"CLAUDE_CODE_OAUTH_TOKEN": "secret"}):
            result = check.scores(["bash", "-c", 'echo "PASS ${CLAUDE_CODE_OAUTH_TOKEN:-none}"; echo "FAIL other"; echo "FAIL $CLAUDE_CODE_OAUTH_TOKEN"'])
        self.assertEqual(result["failed"], ["other", ""])

    def test_clean_removes_credentials(self):
        saved = self.folder / "trace.jsonl"
        saved.write_text("a secret-value-123 and sk-ant-oat01-abcdefgh kept")
        with patch.dict(os.environ, {"TOKEN": "secret-value-123"}), redirect_stdout(StringIO()):
            check.clean(Namespace(folder=self.folder, variable=["TOKEN"]))
        self.assertEqual(saved.read_text(), "a [removed] and [removed] kept")

    def test_clean_leaves_out_a_history_that_holds_a_credential(self):
        repo = self.folder / "repo"
        git = ["git", "-c", "user.name=Owner", "-c", "user.email=owner@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "init", "-q", str(repo)], check=True)
        for number, body in enumerate(("nothing here", "sk-ant-oat01-abcdefgh")):
            (repo / "note.txt").write_text(body)
            subprocess.run([*git, "add", "-A"], cwd=repo, check=True)
            subprocess.run([*git, "commit", "-qm", "Note"], cwd=repo, check=True)
            bundle = self.folder / "origin.bundle"
            subprocess.run(["git", "bundle", "create", "-q", str(bundle), "--all"], cwd=repo, check=True)
            with self.subTest(body), patch.dict(os.environ, {"TOKEN": "secret-value-123"}), redirect_stdout(StringIO()):
                check.clean(Namespace(folder=self.folder, variable=["TOKEN"]))
                self.assertEqual(bundle.exists(), number == 0)

    def test_clean_stops_when_a_named_credential_is_missing(self):
        with patch.dict(os.environ, clear=True), self.assertRaisesRegex(SystemExit, "TOKEN"):
            check.clean(Namespace(folder=self.folder, variable=["TOKEN"]))

    def test_checks_that_stop_early_are_not_a_pass(self):
        result = check.scores(["printf", "PASS one\nPASS two\nBROKE\n"])
        self.assertIn("checks_broke", result)
        self.assertIn("checks_broke", check.scores(["printf", "PASS one\n"]))
        self.assertNotIn("checks_broke", check.scores(["printf", "PASS one\n"], fewest=1))

    def test_a_session_that_never_opens_its_pull_request_is_a_result(self):
        for project, ended, scored in ((project, *case) for project in ("delete-account", "choir-sharing") for case in (("reply limit", True), ("error: rate limit", False))):
            with self.subTest(project=project, ended=ended):
                (self.folder / "record.json").write_text(json.dumps({"project": project, "pull_request": False, "ended": ended}))
                self.assertEqual(check.score_workflow(self.folder), scored)

    def test_refuses_requests_that_would_mislead(self):
        planning = {"skills": [], "runs": 0, "workflow_runs": 1, "workflow_project": "choir-sharing"}
        for change in (planning | {"workflow_arms": ["raw"]}, {"effort": "low"}, {"compare_with": "missing"}):
            with self.subTest(change), self.assertRaises(SystemExit):
                check.read_request(self.request(**change))


if __name__ == "__main__":
    unittest.main()
