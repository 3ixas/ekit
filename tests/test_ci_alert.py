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
    found = [i for i in state["issues"] if i["state"] == "open"]
    for start in range(0, len(found) if "--paginate" in args else 1, 100):
        print(json.dumps(found[start:start + 100]))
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
        sleep = self.folder / "sleep"
        sleep.write_text("#!/bin/sh\n")
        sleep.chmod(0o755)
        self.issues: list[dict] = []

    def after(self, *runs: dict, test: bool = False) -> list[dict]:
        """The issues once the script has run with this run history."""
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
        }
        subprocess.run(["bash", "-c", script()], env=env, check=True, capture_output=True, text=True)
        self.issues = json.loads(state.read_text())["issues"]
        return self.issues

    def states(self) -> list[str]:
        return [issue["state"] for issue in self.issues]

    def test_failure_opens_one_labelled_issue(self):
        [issue] = self.after(run(2, "timed_out"), run(1, "success"))
        self.assertEqual((issue["title"], issue["label"]), ("Check fails on main", "alert"))
        for part in ("Result: timed_out", "https://example.test/2", "sha2"):
            self.assertIn(part, issue["body"])

    def test_first_ever_run_failing_opens_an_issue(self):
        self.assertEqual(len(self.after(run(1, "failure"))), 1)

    def test_repeat_updates_the_open_issue(self):
        self.after(run(2, "failure"))
        [issue] = self.after(run(4, "failure"), run(3, "cancelled"), run(2, "failure"))
        self.assertIn("https://example.test/4", issue["body"])

    def test_running_twice_on_one_result_changes_nothing(self):
        before = self.after(run(2, "failure"))
        self.assertEqual(self.after(run(2, "failure")), before)

    def test_pass_closes_the_alert(self):
        self.after(run(2, "failure"))
        self.after(run(3, "success"), run(2, "failure"))
        self.assertEqual(self.states(), ["closed"])

    def test_passing_rerun_closes_the_alert_and_a_new_failure_opens_another(self):
        self.after(run(2, "failure"))
        self.after(run(2, "success"))
        self.after(run(2, "failure"))
        self.assertEqual(self.states(), ["closed", "open"])

    def test_rerun_of_an_old_run_follows_the_newest_run(self):
        self.after(run(3, "failure"), run(2, "failure"))
        [issue] = self.after(run(3, "failure"), run(2, "success"))
        self.assertIn("https://example.test/3", issue["body"])
        self.assertEqual(self.states(), ["open"])

    def test_nothing_happens_without_a_conclusive_run(self):
        self.after(run(2, "failure"))
        self.after(run(3, "cancelled"))
        self.assertEqual(self.states(), ["open"])

    def test_pull_request_runs_do_not_count(self):
        self.after(run(2, "failure"))
        self.after(run(3, "success", "pull_request_target"), run(2, "failure"))
        self.assertEqual(self.states(), ["open"])

    def test_other_alerts_are_left_alone(self):
        self.issues = [{"number": 1, "state": "open", "title": "App", "body": "<!-- alert:workflow-70 -->", "label": "alert"},
                       {"number": 2, "state": "open", "title": "Empty", "body": None, "label": "alert"}]
        self.after(run(1, "failure"))
        self.after(run(2, "success"))
        self.assertEqual(self.states(), ["open", "open", "closed"])

    def test_alert_behind_a_hundred_others_is_found(self):
        self.issues = [{"number": n, "state": "open", "title": "App", "body": "", "label": "alert"} for n in range(1, 101)]
        self.after(run(1, "failure"))
        self.after(run(2, "failure"))
        self.assertEqual(len(self.issues), 101)

    def test_copies_of_an_alert_are_closed(self):
        self.issues = [{"number": n, "state": "open", "title": "Check fails on main", "body": "<!-- alert:workflow-7 -->", "label": "alert"} for n in (1, 2, 3)]
        self.after(run(2, "failure"))
        self.assertEqual(self.states(), ["open", "closed", "closed"])

    def test_every_manual_run_opens_a_test_alert(self):
        self.after(test=True)
        self.after(test=True)
        self.assertEqual([issue["title"] for issue in self.issues], ["Test alert"] * 2)

    def test_skipped_runs_and_forks_stay_out_of_the_queue(self):
        text = TEMPLATE.read_text()
        self.assertNotRegex(text, r"(?m)^concurrency:")
        self.assertRegex(text, r"(?m)^    concurrency:\n      group: alert-.+workflow_id \|\| github\.run_id")
        self.assertIn("!github.event.repository.fork &&", text)

    def test_waits_for_githubs_lists_before_reading_them(self):
        self.assertLess(script().index("sleep 15"), script().index("gh api"))

    def test_ekit_uses_the_template_unchanged(self):
        self.assertEqual((ROOT / ".github/workflows/alert.yml").read_text(), TEMPLATE.read_text())


if __name__ == "__main__":
    unittest.main()
