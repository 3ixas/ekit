"""Runs the alert workflow's own script against a stand-in for GitHub's API."""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "skills/engineering-specialists/ci/assets/alert.yml"

FAKE_GH = '''#!{python}
import json, os, sys
args = sys.argv[1:]
path = os.environ["FAKE_STATE"]
state = json.load(open(path))
target = next(a for a in args if a.startswith("repos/"))
fields = dict(args[i + 1].split("=", 1) for i, a in enumerate(args) if a == "-f")
fields.update(args[i + 1].split("=", 1) for i, a in enumerate(args) if a == "-F")
if target.endswith("/runs"):
    assert (fields["branch"], fields["status"]) == ("main", "completed"), fields
    print(json.dumps({{"workflow_runs": state["runs"]}}))
elif target.endswith("/issues") and "GET" in args:
    assert (fields["labels"], fields["state"]) == ("alert", "open"), fields
    print(json.dumps([i for i in state["issues"] if i["state"] == "open"]))
elif "PATCH" in args:
    issue = next(i for i in state["issues"] if i["number"] == int(target.rsplit("/", 1)[1]))
    issue.update({{k: v for k, v in fields.items() if k in ("body", "state")}})
elif target.endswith("/issues"):
    state["issues"].append({{"number": len(state["issues"]) + 1, "state": "open", "title": fields["title"],
                            "body": fields["body"], "label": fields["labels[]"]}})
else:
    sys.exit("unexpected call: " + target)
json.dump(state, open(path, "w"))
'''


def script() -> str:
    text = TEMPLATE.read_text()
    return textwrap.dedent(text.split("        run: |\n", 1)[1])


def run(number: int, conclusion: str, event: str = "push") -> dict:
    return {"run_number": number, "conclusion": conclusion, "event": event,
            "html_url": f"https://example.test/{number}", "head_sha": f"sha{number}"}


class AlertTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        gh = self.folder / "gh"
        gh.write_text(FAKE_GH.format(python=sys.executable))
        gh.chmod(0o755)
        self.issues: list[dict] = []

    def fail(self, number: int, runs: list[dict], *, test: bool = False) -> list[dict]:
        state = self.folder / "state.json"
        state.write_text(json.dumps({"runs": runs, "issues": self.issues}))
        env = {
            **os.environ,
            "PATH": f"{self.folder}:{os.environ['PATH']}",
            "FAKE_STATE": str(state),
            "REPO": "o/r",
            "TEST": "true" if test else "false",
            "TEST_URL": "https://example.test/run",
            "WORKFLOW": "Check",
            "WORKFLOW_ID": "7",
            "BRANCH": "main",
            "RUN_NUMBER": str(number),
            "RUN_URL": f"https://example.test/{number}",
            "SHA": "abc",
            "CONCLUSION": "failure",
        }
        subprocess.run(["bash", "-c", script()], env=env, check=True, capture_output=True, text=True)
        self.issues = json.loads(state.read_text())["issues"]
        return self.issues

    def test_first_failure_opens_one_labelled_issue(self):
        [issue] = self.fail(2, [run(1, "success"), run(2, "failure")])
        self.assertEqual((issue["title"], issue["label"]), ("Check fails on main", "alert"))
        self.assertIn("https://example.test/2", issue["body"])

    def test_first_ever_run_failing_opens_an_issue(self):
        self.assertEqual(len(self.fail(1, [run(1, "failure")])), 1)

    def test_repeat_updates_the_open_issue(self):
        self.fail(2, [run(1, "success")])
        [issue] = self.fail(4, [run(2, "failure"), run(3, "cancelled")])
        self.assertIn("https://example.test/4", issue["body"])

    def test_rerun_that_fails_again_updates_the_same_issue(self):
        runs = [run(1, "success"), run(2, "failure")]
        self.fail(2, runs)
        self.assertEqual(len(self.fail(2, runs)), 1)

    def test_rerun_of_an_old_run_leaves_the_newer_alert_alone(self):
        runs = [run(1, "success"), run(2, "failure"), run(3, "failure")]
        self.fail(3, runs)
        [issue] = self.fail(2, runs)
        self.assertIn("https://example.test/3", issue["body"])

    def test_run_that_passed_on_a_rerun_raises_nothing(self):
        self.assertEqual(self.fail(2, [run(1, "success"), run(2, "success")]), [])

    def test_breakage_after_a_rerun_passed_gets_a_new_issue(self):
        self.fail(2, [run(1, "success"), run(2, "failure")])
        old, new = self.fail(3, [run(2, "success"), run(3, "failure")])
        self.assertEqual((old["state"], new["state"]), ("closed", "open"))

    def test_new_breakage_after_a_pass_replaces_the_old_issue(self):
        self.fail(2, [run(1, "success")])
        old, new = self.fail(4, [run(2, "failure"), run(3, "success")])
        self.assertEqual((old["state"], new["state"]), ("closed", "open"))

    def test_pull_request_runs_do_not_count_as_a_pass(self):
        self.fail(2, [run(1, "success")])
        self.assertEqual(len(self.fail(4, [run(2, "failure"), run(3, "success", "pull_request_target")])), 1)

    def test_other_alerts_are_left_alone(self):
        self.issues = [{"number": 1, "state": "open", "title": "App", "body": "<!-- alert:workflow-70 run:1 -->", "label": "alert"},
                       {"number": 2, "state": "open", "title": "Empty", "body": None, "label": "alert"}]
        issues = self.fail(2, [run(1, "success")])
        self.assertEqual([i["state"] for i in issues], ["open"] * 3)

    def test_manual_run_opens_a_test_alert(self):
        [issue] = self.fail(0, [], test=True)
        self.assertEqual(issue["title"], "Test alert")
        self.assertEqual([i["state"] for i in self.fail(0, [], test=True)], ["closed", "open"])

    def test_newest_failure_is_reported_when_its_own_event_was_dropped(self):
        [issue] = self.fail(41, [run(41, "failure"), run(42, "timed_out"), run(43, "cancelled")])
        for part in ("run:42 ", "Result: timed_out", "https://example.test/42", "sha42"):
            self.assertIn(part, issue["body"])

    def test_nothing_is_raised_once_a_later_run_passed(self):
        self.assertEqual(self.fail(2, [run(2, "failure"), run(3, "success")]), [])

    def test_ekit_uses_the_template_unchanged(self):
        self.assertEqual((ROOT / ".github/workflows/alert.yml").read_text(), TEMPLATE.read_text())


if __name__ == "__main__":
    unittest.main()
