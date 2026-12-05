"""Behaviour checks for Teach's review-queue script."""
import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).parents[1] / "skills/agent-system/teach/scripts/review_queue.py"
spec = importlib.util.spec_from_file_location("review_queue", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

HEAD = (
    "# Review queue\n"
    "\n"
    "Some notes that must survive  \n"
    "\n"
    "| Capability | Subskill | Vary by | Last result | Interval | Next due | Last variant |\n"
    "|---|---|---|---|---|---|---|\n"
)
TAIL = "\nTrailing note.\n"


def row(capability, last="clean", interval="3", due="2026-12-01", variant="-", subskill="s", vary="numbers"):
    return f"| {capability} | {subskill} | {vary} | {last} | {interval} | {due} | {variant} |\n"


class ReviewQueueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "REVIEW-QUEUE.md"

    def tearDown(self):
        self.temp.cleanup()

    def write(self, *rows, head=HEAD, tail=TAIL):
        self.path.write_bytes((head + "".join(rows) + tail).encode("utf-8"))

    def run_main(self, *argv):
        if argv[0] == "record" and "--variant" not in argv:
            argv = (*argv, "--variant", "v2")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = module.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def test_due_lists_oldest_first_capped_at_three_without_counts(self):
        self.write(row("e", due="2026-11-30"), row("a", due="2026-11-01"), row("later", due="2026-12-09"),
                   row("b", due="2026-11-15"), row("c", due="2026-11-15"), row("d", due="2026-12-05"))
        code, out, err = self.run_main("due", self.path, "--today", "2026-12-05")
        self.assertEqual(code, 0, err)
        lines = out.strip().splitlines()
        self.assertEqual([line.split(" · ")[0] for line in lines], ["- a", "- b", "- c"])
        self.assertNotRegex(out, r"\b(overdue|remaining|more|total)\b")
        self.assertNotRegex(out.replace("2026", ""), r"\b[2-9]\b")
        self.assertIn("vary by: numbers", lines[0])

    def test_due_limit_includes_today_and_reports_nothing_due(self):
        self.write(row("today", due="2026-12-05"), row("tomorrow", due="2026-12-06"))
        self.assertEqual(self.run_main("due", self.path, "--today", "2026-12-05", "--limit", "5")[1].count("\n"), 1)
        self.assertEqual(self.run_main("due", self.path, "--today", "2026-12-04")[1].strip(), "Nothing due.")
        self.assertEqual(self.run_main("due", self.path, "--today", "2026-12-05", "--limit", "0")[0], 1)

    def test_next_interval_follows_ladder_and_tops_out(self):
        self.assertEqual([module.next_interval(i, "clean") for i in module.LADDER], [3, 7, 14, 30, 60, 120, 120])
        self.assertEqual(module.next_interval(5, "clean"), 7)
        self.assertEqual(module.next_interval(200, "clean"), 120)
        self.assertEqual(module.next_interval(14, "hinted"), 14)
        self.assertEqual(module.next_interval(60, "missed"), 1)

    def test_record_each_result_writes_interval_and_next_due(self):
        cases = [("clean", "7", "14", "2026-12-19"), ("hinted", "7", "7", "2026-12-12"),
                 ("missed", "30", "1", "2026-12-06"), ("clean", "120", "120", "2027-04-04")]
        for result, before, after, due in cases:
            with self.subTest(result=result, before=before):
                self.write(row("cap", interval=before))
                code, out, err = self.run_main("record", self.path, "cap", result, "--variant", "lists of floats", "--today", "2026-12-05")
                self.assertEqual(code, 0, err)
                self.assertEqual(self.path.read_text(), HEAD + row("cap", result, after, due, "lists of floats") + TAIL)
                self.assertIn(f"next due {due}", out)

    def test_new_item_clean_moves_to_three_days(self):
        self.write(row("fresh item", last="new", interval="1", due="2026-12-05"))
        self.assertEqual(self.run_main("record", self.path, "fresh item", "clean", "--today", "2026-12-05")[0], 0)
        self.assertEqual(self.path.read_text(), HEAD + row("fresh item", "clean", "3", "2026-12-08", "v2") + TAIL)

    def test_other_lines_preserved_byte_for_byte(self):
        head = HEAD.replace("\n", "\r\n")
        self.path.write_bytes((head + row("one").replace("\n", "\r\n") + row("two").replace("\n", "\r\n") + "\r\nend \t\r\n").encode())
        before = self.path.read_bytes().split(b"\r\n")
        self.assertEqual(self.run_main("record", self.path, "two", "hinted", "--today", "2026-12-05")[0], 0)
        after = self.path.read_bytes().split(b"\r\n")
        changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        self.assertEqual(len(before), len(after))
        self.assertEqual(changed, [7])
        self.assertTrue(after[7].endswith(b"| 3 | 2026-12-08 | v2 |"))

    def test_escaped_pipes_round_trip(self):
        self.write(row(r"choose a \| b", variant=r"x \| y"))
        self.assertEqual(self.run_main("record", self.path, "choose a | b", "hinted", "--variant", "x | y", "--today", "2026-12-05")[0], 0)
        self.assertIn(r"| choose a \| b |", self.path.read_text())
        self.assertIn(r"| x \| y |", self.path.read_text())

    def assert_unchanged_failure(self, *argv, message):
        before = self.path.read_bytes()
        code, out, err = self.run_main(*argv)
        self.assertEqual(code, 1)
        self.assertIn(message, err)
        self.assertIn("nothing written", err)
        self.assertEqual(self.path.read_bytes(), before)

    def test_capability_missing_or_ambiguous_fails(self):
        self.write(row("dup"), row("dup"), row("solo"))
        self.assert_unchanged_failure("record", self.path, "nope", "clean", message="no row has")
        self.assert_unchanged_failure("record", self.path, "dup", "clean", message="more than one row")
        self.assert_unchanged_failure("record", self.path, "sol", "clean", message="no row has")

    def test_bad_result_and_bad_dates_fail_without_writing(self):
        self.write(row("cap"))
        self.assert_unchanged_failure("record", self.path, "cap", "assisted", message="result must be")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--today", "2026-02-30", message="not a real date")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--today", "5/12/2026", message="YYYY-MM-DD")
        self.assert_unchanged_failure("due", self.path, "--today", "tomorrow", message="YYYY-MM-DD")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "a\nb", "--today", "2026-12-05", message="one line")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "a\u2028b", "--today", "2026-12-05", message="one line")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "\u2028b", "--today", "2026-12-05", message="one line")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "a\u2028", "--today", "2026-12-05", message="one line")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "a\x85", "--today", "2026-12-05", message="one line")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "  ", "--today", "2026-12-05", message="--variant must name")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--variant", "-", "--today", "2026-12-05", message="--variant must name")
        self.assert_unchanged_failure("record", self.path, "cap", "clean", "--today", "9999-12-31", message="last supported date")

    def test_variant_is_required(self):
        self.write(row("cap"))
        before = self.path.read_bytes()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            module.main(["record", str(self.path), "cap", "clean"])
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_older_six_column_queue_is_refused_with_conversion_pointer(self):
        old = ("# Review queue\n\n| Item | Track / Subskill | Source | Last result | Interval | Next due |\n"
               "|---|---|---|---|---|---|\n| recall X | t / s | lesson | assisted | 3 | 2026-12-01 |\n")
        self.path.write_text(old)
        self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="older six-column queue")
        self.assert_unchanged_failure("record", self.path, "recall X", "clean", "--today", "2026-12-05", message="Older queues")

    def test_text_straight_after_the_table_needs_a_blank_line(self):
        for name, tail in {"heading": "## Notes\n", "quote": "> note\n", "fence": "```\ncode\n```\n"}.items():
            with self.subTest(name):
                self.write(row("cap"), tail=tail)
                self.assert_unchanged_failure("record", self.path, "cap", "hinted", "--today", "2026-12-05", message="blank line")
                self.write(row("cap"), tail="\n" + tail)
                self.assertEqual(self.run_main("record", self.path, "cap", "hinted", "--today", "2026-12-05")[0], 0)
                self.assertTrue(self.path.read_text().endswith("\n\n" + tail))

    def test_row_without_outer_pipes_is_rejected_not_skipped(self):
        bare = "a | s | numbers | clean | 3 | 2026-11-01 | -\n"
        self.write(row("first"), bare, row("third"))
        self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="must start and end")
        self.assert_unchanged_failure("record", self.path, "third", "clean", "--today", "2026-12-05", message="must start and end")

    def test_broken_rows_are_rejected_not_skipped(self):
        broken = {
            "truncated": "| broken | s | numbers | clean | 3\n",
            "no opening pipe": "broken | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "escaped closing pipe": "| broken | s | numbers | clean | 3 | 2026-11-01 | - \\|\n",
            "prose inside the table": "a note written straight under the last row\n",
            "no opening pipe, starts with #": "#define macros | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "# and a non-breaking space": "#\u00a0tag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "# and a line separator": "#\u2028tag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "# and a form feed": "#\ftag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "non-breaking space before #": "\u00a0# tag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "thin space before #": "\u2009# tag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "four spaces before #": "    # tag | s | numbers | clean | 3 | 2026-11-01 | - |\n",
            "a real heading": "## Notes\n",
            "fence with a backtick in its info string": "```invalid`info | s | numbers | clean | 3 | 2026-11-01 | - |\n",
        }
        for name, line in broken.items():
            with self.subTest(name):
                self.write(row("first"), line, row("third"))
                self.assert_unchanged_failure("record", self.path, "first", "clean", "--today", "2026-12-05", message="must start and end")
                self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="must start and end")

    def test_crlf_and_cr_files_keep_their_bytes(self):
        for ending in ("\r\n", "\r"):
            with self.subTest(repr(ending)):
                tail = f"{ending}   ## Notes | x{ending}| not | a | row |{ending}"
                self.write(row("cap").replace("\n", ending), head=HEAD.replace("\n", ending), tail=tail)
                before = self.path.read_bytes()
                self.assertEqual(self.run_main("record", self.path, "cap", "hinted", "--today", "2026-12-05")[0], 0)
                after = self.path.read_bytes()
                self.assertTrue(after.startswith(HEAD.replace("\n", ending).encode()))
                self.assertTrue(after.endswith(tail.encode()))
                self.assertEqual(after.count(b"\n"), before.count(b"\n"))
                self.assertIn(b"| v2 |" + ending.encode(), after)

    def test_blank_line_ends_the_table(self):
        self.write(row("cap"), tail="\nprose with a | pipe, and more | pipes | here | a | b | c\n")
        self.assertEqual(self.run_main("record", self.path, "cap", "hinted", "--today", "2026-12-05")[0], 0)

    def test_malformed_tables_fail_without_writing(self):
        cases = {
            "wrong cell count": (row("cap") + "| short | row |\n", "expected 7 cells"),
            "bad interval": (row("cap", interval="soon"), "Interval"),
            "zero interval": (row("cap", interval="0"), "Interval"),
            "bad last result": (row("cap", last="assisted"), "Last result"),
            "bad row date": (row("cap", due="2026-13-01"), "Next due"),
            "unterminated row": (row("cap") + "| a | b | c | d | 1 | 2026-12-01 | e\n", "must start and end"),
        }
        for name, (rows, message) in cases.items():
            with self.subTest(name):
                self.write(rows)
                self.assert_unchanged_failure("record", self.path, "cap", "clean", "--today", "2026-12-05", message=message)
        self.write(row("cap"), head="# Review queue\n\n| Item | Next due |\n|---|---|\n")
        self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="no review table")
        self.write(row("cap"), head=HEAD.replace("|---|---|---|---|---|---|---|\n", ""))
        self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="separator")
        self.write(row("cap"), tail="\n" + HEAD)
        self.assert_unchanged_failure("due", self.path, "--today", "2026-12-05", message="more than one")

    def test_interval_with_days_suffix_is_read(self):
        self.write(row("cap", interval="7 days"))
        self.assertEqual(self.run_main("record", self.path, "cap", "hinted", "--today", "2026-12-05")[0], 0)
        self.assertIn("| hinted | 7 | 2026-12-12 |", self.path.read_text())

    def test_runs_as_a_standalone_script(self):
        self.write(row("cap"))
        result = subprocess.run([sys.executable, str(SCRIPT), "due", str(self.path), "--today", "2026-12-05"],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("- cap · s · vary by: numbers"))
        missing = subprocess.run([sys.executable, str(SCRIPT), "due", str(self.path) + ".nope"],
                                 capture_output=True, text=True, check=False)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("cannot read", missing.stderr)


if __name__ == "__main__":
    unittest.main()
