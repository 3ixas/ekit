"""Behaviour checks for the pull request `Routing:` line check."""
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).parents[1] / "skills/software-workflows/code-review/scripts/check_routing.py"
GOOD = (
    "Routing: implemented=Lead/claude-opus-5-6@high reviewed=Reviewer/gemini-4-neon@medium "
    "rounds=2 findings=8/7 switches=none principal=none rework=helper scope, PR report"
)


def run(body, argument="-"):
    return subprocess.run(
        [sys.executable, str(SCRIPT), argument], input=body, capture_output=True, text=True, encoding="utf-8"
    )


class CheckRoutingTests(unittest.TestCase):
    def assert_accepted(self, body):
        result = run(body)
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_rejected(self, body, reason):
        result = run(body)
        self.assertEqual(result.returncode, 1, body)
        self.assertIn(reason, result.stderr)

    def test_accepts_the_line_inside_a_pr_body(self):
        self.assert_accepted(f"## Review\n\nThe `Routing:` line is below.\n\n{GOOD}\n\nFooter\n")
        self.assert_accepted(f"## Review\r\n\r\n{GOOD}\r\n")

    def test_accepts_several_models_notes_and_a_principal(self):
        self.assert_accepted(
            "Routing: implemented=Engineer/gpt-6.3-astra@medium,Lead/claude-opus-5-6@high "
            "reviewed=Reviewer/claude-opus-5-6@high,Reviewer/gemini-4-neon@medium "
            "(fallback: Neon at its limit (weekly)) (same-model: round 1 used a subagent) "
            "rounds=3 findings=4/4 switches=claude-opus-5-6 weekly cap→gpt-6.3-astra@medium "
            "principal=claude-fable-5-2@high×1 rework=none"
        )

    def test_rejects_a_missing_or_repeated_line(self):
        self.assert_rejected("No routing here", "found 0")
        self.assert_rejected(f"{GOOD}\n{GOOD}", "found 2")

    def test_rejects_a_missing_effort(self):
        self.assert_rejected(GOOD.replace("@high", ""), "has no effort level")

    def test_unknown_effort_needs_a_reason(self):
        unknown = GOOD.replace("@high", "@unknown")
        self.assert_rejected(unknown, "$CLAUDE_EFFORT")
        self.assert_rejected(unknown.replace(" rounds=", " (unknown effort:  ) rounds="), "doesn't follow the format")
        self.assert_accepted(unknown.replace(" rounds=", " (unknown effort: first thread is gone) rounds="))

    def test_accepts_a_helper_that_edited_but_not_one_that_reviewed(self):
        self.assert_accepted(GOOD.replace("@high ", "@high,Helper/claude-sonnet-5-6@medium "))
        self.assert_rejected(GOOD.replace("Reviewer/", "Helper/"), "reviewed: role 'Helper'")

    def test_a_small_change_says_why_it_was_not_reviewed(self):
        small = (
            "Routing: implemented=Engineer/claude-opus-5-6@medium reviewed=none (small: one spelling fix) "
            "rounds=0 findings=0/0 switches=none principal=none rework=none"
        )
        self.assert_accepted(small)
        self.assert_rejected(small.replace(" (small: one spelling fix)", ""), "needs one ' (small: <reason>)'")
        self.assert_rejected(small.replace("rounds=0", "rounds=1"), "an unreviewed change has rounds=0")
        self.assert_rejected(GOOD.replace(" rounds=2", " (small: typo) rounds=2"), "only 'none' may have it")
        self.assert_rejected(GOOD.replace("rounds=2", "rounds=0"), "isn't a whole number above 0")
        self.assert_accepted(
            small.replace("@medium", "@unknown").replace(" rounds=", " (unknown effort: thread is gone) rounds=")
        )

    def test_only_an_unreviewed_line_carries_a_small_note(self):
        for notes in ("(small: typo)", "(fallback: capped) (small: typo)", "(small: typo) (fallback: capped)"):
            self.assert_rejected(GOOD.replace(" rounds=", f" {notes} rounds="), "only 'none' may have it")

    def test_a_note_may_hold_brackets(self):
        small = (
            "Routing: implemented=Engineer/claude-opus-5-6@unknown reviewed=none (small: typo (README)) "
            "(unknown effort: gone (expired)) rounds=0 findings=0/0 switches=none principal=none rework=none"
        )
        self.assert_accepted(small)
        self.assert_rejected(small.replace("(unknown effort:", "(fallback:"), "takes only a small note")
        self.assert_rejected(small.replace("(README)", "(README"), "doesn't follow the format")
        self.assert_rejected(small.replace("typo (README)", "()"), "doesn't follow the format")

    def test_a_small_change_cannot_hide_a_missing_reason(self):
        line = (
            "Routing: implemented=Engineer/claude-opus-5-6@medium reviewed=none{} "
            "rounds=0 findings=0/0 switches=none principal=none rework=none"
        )
        for notes, reason in (
            (" (small: )", "doesn't follow the format"),
            (" (small: ) (same-model: nobody available)", "doesn't follow the format"),
            (" (small: typo) (small: again)", "needs one ' (small: <reason>)'"),
            (" (fallback: unavailable (small: ))", "needs one ' (small: <reason>)'"),
            (" (same-model: nobody) (small: typo)", "needs one ' (small: <reason>)'"),
            (" (small: typo) (same-model: nobody available)", "takes only a small note"),
        ):
            with self.subTest(notes=notes):
                self.assert_rejected(line.format(notes), reason)

    def test_an_unreadable_file_is_reported_without_a_traceback(self):
        result = run("", "/nonexistent/body.md")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, "can't read /nonexistent/body.md: No such file or directory\n")

    def test_rejects_wrong_values(self):
        for old, new, reason in (
            ("Lead/", "lead/", "role 'lead'"),
            ("@high", "@unreported", "effort 'unreported'"),
            ("Lead/claude-opus-5-6@high", "unknown", "implemented: 'unknown'"),
            ("8/7", "8/pending", "isn't <raised>/<accepted>"),
            ("8/7", "7/8", "more accepted than raised"),
            ("rounds=2", "rounds=0", "rounds: '0'"),
            ("principal=none", "principal=claude-fable-5-2", "principal: 'claude-fable-5-2'"),
            (" rework=helper scope, PR report", "", "doesn't follow the format"),
        ):
            with self.subTest(new=new):
                self.assert_rejected(GOOD.replace(old, new), reason)

    def test_rejects_older_layouts_seen_in_real_prs(self):
        for line in (
            "Routing: Lead work on Opus 5.6, with two separate review agents.",
            "Routing: implemented=claude-opus-5-5/high; review=gemini-4-neon/medium×2 rounds; findings raised=3 accepted=2",
        ):
            with self.subTest(line=line):
                self.assert_rejected(line, "doesn't follow the format")


if __name__ == "__main__":
    unittest.main()
