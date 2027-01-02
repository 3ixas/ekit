"""Offline behaviour checks for the planning skill's hours helper."""
import contextlib
import datetime as dt
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "skills/knowledge-and-productivity/planning/scripts/week_hours.py"
REGISTRY = ROOT / "tests/fixtures/week_hours/registry.md"
spec = importlib.util.spec_from_file_location("week_hours", SCRIPT)
wh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wh)

MONDAY = dt.date(2027, 1, 4)


def task(task_id, list_id="A", **fields):
    return {"id": task_id, "title": f"🔀 Task {task_id}", "listId": list_id, "priority": "normal", "durationMinutes": 60,
            "completed": False, "recurrenceRule": None, "dueDateTime": None, "canBeStartedAt": None, "notes": None,
            "isAutoScheduled": True, "dateCreated": "2027-01-01T09:00:00Z", **fields}


def block(task_id, start, end, done=False, kind="task"):
    return {"itemId": task_id, "itemType": kind, "allDay": False, "title": f"Task {task_id}", "completed": done,
            "thisPartCompleted": done, "startTime": f"2027-01-{start}:00", "endTime": f"2027-01-{end}:00"}


class HoursTests(unittest.TestCase):
    def setUp(self):
        self.model = wh.load_model(REGISTRY)

    def week(self, opened, blocks=(), changes=None, today=None, completed=()):
        tasks = wh.Tasks(self.model, list(opened), list(completed))
        return wh.week_report(self.model, tasks, list(blocks), MONDAY, changes, today)

    def done(self, blocks, completed=(), opened=()):
        return wh.done_report(self.model, wh.Tasks(self.model, list(opened), list(completed)), list(blocks), MONDAY)

    def test_week_counts_placed_blocks_in_counted_lists_only(self):
        rows = [task("repeat", recurrenceRule="FREQ=DAILY"), task("split"), task("extra", "E"), task("job", "W"),
                task("walk", "R"), task("ritual", title="❤️ Example ritual")]
        blocks = [block("repeat", "04T18:00", "04T18:30"), block("repeat", "05T18:00", "05T18:30"),
                  block("split", "04T19:00", "04T20:00"), block("split", "06T19:00", "06T19:30"),
                  block("extra", "07T18:00", "07T21:00"), block("job", "04T09:00", "04T17:00"),
                  block("walk", "04T07:00", "04T08:00"), block("ritual", "04T21:00", "04T22:00")]
        report = self.week(rows, blocks)
        self.assertEqual((report["total_hours"], report["left_hours"]), (5.5, 4.5))
        self.assertEqual(report["by_list"], {"Aims": 2.5, "Extras": 3.0})
        self.assertEqual(report["capped_over_by"], 1.0)
        self.assertEqual([(r["id"], r["hours"]) for r in report["repeats"]], [("repeat", 1.0)])

    def test_a_proposal_adds_removes_and_re_estimates(self):
        rows = [task("keep"), task("back"), task("idea", "inbox", durationMinutes=45)]
        blocks = [block("keep", "04T18:00", "04T19:00"), block("back", "05T18:00", "05T19:00")]
        report = self.week(rows, blocks, {"choose": {"idea": "Extras"}, "return": ["back"], "estimates": {"keep": 90},
                                          "new": [{"title": "Buy gift", "list": "Aims", "minutes": 30}]})
        self.assertEqual(report["by_list"], {"Aims": 2.0, "Extras": 0.75})
        self.assertEqual({r["title"] for r in report["one_offs"]}, {"🔀 Task keep", "🔀 Task idea", "Buy gift"})
        self.assertEqual(self.week(rows, blocks, {"choose": {"idea": "Extras"}, "estimates": {"idea": 120}})["by_list"]["Extras"], 2.0)

    def test_a_proposal_refuses_what_it_cannot_add_up(self):
        rows = [task("listed"), task("repeat", recurrenceRule="FREQ=DAILY"), task("idea", "inbox")]
        for bad in ({"choose": {"gone": "Aims"}}, {"choose": {"listed": "Aims"}}, {"choose": {"idea": "Nowhere"}},
                    {"return": ["repeat"]}, {"return": ["idea"]}, {"estimates": {"repeat": 30}}, {"estimates": {"listed": 0}},
                    {"new": [{"title": "No list", "minutes": 30}]}, {"new": [{"list": "Aims", "title": "No time"}]},
                    {"chosen": {}}):
            with self.subTest(bad=bad), self.assertRaises(wh.PlanningError):
                self.week(rows, (), bad)

    def test_a_proposal_into_an_uncounted_list_adds_nothing(self):
        report = self.week([task("idea", "inbox")], (), {"choose": {"idea": "Job"}})
        self.assertEqual(report["total_hours"], 0)

    def test_late_work_and_work_flags_are_listed(self):
        rows = [task("late", dueDateTime="2027-01-05T17:00:00"), task("job", "W", dueDateTime="2027-01-01T17:00:00"),
                task("fine", "W", dueDateTime="2027-01-08T17:00:00"), task("waiting")]
        report = self.week(rows, [block("late", "06T18:00", "06T19:00")])
        self.assertEqual([r["id"] for r in report["late"]], ["late"])
        self.assertEqual([r["id"] for r in report["overdue_work"]], ["job"])
        self.assertEqual([r["id"] for r in report["not_in_week"]], ["waiting"])

    def test_the_inbox_is_grouped_by_horizon_and_flagged(self):
        rows = [task("next", "inbox", priority="asap"), task("someday", "inbox", priority="low"),
                task("due", "inbox", dueDateTime="2027-01-09T12:00:00"), task("lost", "inbox", recurrenceRule="FREQ=DAILY"),
                task("bare", "inbox", title="Ring the bank")]
        report = self.week(rows)
        self.assertEqual({k: [r["id"] for r in v] for k, v in report["inbox"].items()},
                         {"Next": ["next"], "Soon": [], "Later": ["due", "lost", "bare"], "Someday": ["someday"]})
        self.assertEqual([r["id"] for r in report["inbox_deadlines"]], ["due"])
        self.assertEqual([r["id"] for r in report["inbox_repeats"]], ["lost"])
        self.assertEqual([r["id"] for r in report["no_area"]], ["bare"])

    def test_old_inbox_tasks_come_up_until_kept(self):
        old = {"dateCreated": "2026-10-01T09:00:00Z"}
        rows = [task("old", "inbox", **old), task("kept", "inbox", notes="<p>Kept: 2026-12-20</p>", **old),
                task("dated", "inbox", dueDateTime="2027-06-01T12:00:00", **old), task("new", "inbox")]
        self.assertEqual([r["id"] for r in self.week(rows)["ageing"]], ["old"])

    def test_ticked_blocks_are_left_out_of_the_plan(self):
        report = self.week([task("open")], [block("done", "04T18:00", "04T19:00", done=True),
                                            block("open", "05T18:00", "05T19:00", done=True),
                                            block("open", "06T18:00", "06T19:00")],
                           completed=[task("done", completed=True)])
        self.assertEqual(report["total_hours"], 1.0)

    def test_done_counts_each_ticked_task_once_at_its_estimate(self):
        completed = [task("a", completed=True, durationMinutes=45), task("inbox", "inbox", completed=True),
                     task("job", "W", completed=True), task("ritual", title="❤️ Example ritual", completed=True)]
        blocks = [block("a", "04T18:00", "04T18:14", True), block("a", "05T18:00", "05T18:14", True),
                  block("inbox", "05T19:00", "05T19:14", True), block("job", "05T09:00", "05T10:00", True),
                  block("ritual", "05T20:00", "05T21:00", True), block("part", "06T18:00", "06T18:30", True),
                  block("part", "07T18:00", "07T18:30"), block("open", "06T19:00", "06T20:00")]
        report = self.done(blocks, completed, [task("part"), task("open")])
        self.assertEqual(report["completed_hours"], 2.25)
        self.assertEqual((report["work_ticks"], report["uncounted_ticks"], report["unread"]), (1, 1, []))

    def test_a_fixed_time_task_counts_its_own_length(self):
        fixed = {"durationMinutes": None, "startDateTime": "2027-01-04T18:00:00", "endDateTime": "2027-01-04T18:45:00"}
        report = self.done([block("a", "04T18:00", "04T18:45", True)], [task("a", completed=True, **fixed)])
        self.assertEqual(report["completed_hours"], 0.75)
        self.assertEqual(self.week([task("a", "inbox", **fixed)], (), {"choose": {"a": "Aims"}})["total_hours"], 0.75)
        with self.assertRaisesRegex(wh.PlanningError, "neither"):
            self.week([task("a", "inbox", durationMinutes=None)])

    def test_choosing_a_part_done_task_counts_the_work_left(self):
        rows = [task("a", "inbox", durationMinutes=120, progressMinutes=90)]
        self.assertEqual(self.week(rows, (), {"choose": {"a": "Aims"}})["total_hours"], 0.5)

    def test_work_over_several_weeks_adds_up_to_the_estimate(self):
        mondays = [MONDAY, dt.date(2027, 1, 11), dt.date(2027, 1, 18)]
        cut = [block("a", "10T22:14", "11T00:00", True), block("a", "11T00:00", "11T00:14", True)]
        apart = [block("a", "10T18:00", "10T18:30", True), block("a", "11T18:00", "11T18:30", True)]
        three = [block("a", f"{day}T18:00", f"{day}T18:30", True) for day in ("04", "11", "18")]
        cases = [(cut, 2, [0, 2.0]), (apart, 2, [0.5, 1.5]), (three, 3, [0.5, 0.5, 1.0])]
        for blocks, weeks, expected in cases:
            # Each review reads what had been ticked by then: the task is complete only at the last one.
            found = []
            for number, monday in enumerate(mondays[:weeks], 1):
                seen = [b for b in blocks if wh.day_of(b) <= monday + dt.timedelta(days=7)]
                row = task("a", durationMinutes=120, completed=number == weeks)
                tasks = wh.Tasks(self.model, [] if row["completed"] else [row], [row] if row["completed"] else [])
                found.append(wh.done_report(self.model, tasks, seen, monday)["completed_hours"])
            with self.subTest(blocks=blocks):
                self.assertEqual(found, expected)

    def test_a_ticked_occurrence_counts_beside_its_open_repeat(self):
        blocks = [block("once", "04T18:00", "04T19:00", True), block("repeat", "05T18:00", "05T19:00")]
        report = self.done(blocks, [task("once", completed=True)], [task("repeat", recurrenceRule="FREQ=DAILY")])
        self.assertEqual([r["id"] for r in report["counted"]], ["once"])

    def test_a_repeat_can_be_skipped_once(self):
        rows = [task("r", recurrenceRule="FREQ=DAILY"), task("one-off")]
        blocks = [{**block("r", "04T18:00", "04T19:00"), "occurrenceDate": "2027-01-04"},
                  {**block("r", "05T18:00", "05T19:00"), "occurrenceDate": "2027-01-05"}]
        self.assertEqual(self.week(rows, blocks, {"skip": {"r": ["2027-01-05"]}})["total_hours"], 1.0)
        for bad in ({"r": ["2027-01-09"]}, {"one-off": ["2027-01-04"]}):
            with self.subTest(bad=bad), self.assertRaises(wh.PlanningError):
                self.week(rows, blocks, {"skip": bad})

    def test_late_lists_a_split_task_once_and_late_repeats(self):
        rows = [task("split", dueDateTime="2027-01-04T17:00:00"), task("r", recurrenceRule="FREQ=WEEKLY")]
        blocks = [block("split", "05T18:00", "05T19:00"), block("split", "06T18:00", "06T19:00"),
                  {**block("r", "05T19:00", "05T20:00"), "occurrenceDate": "2027-01-03"},
                  {**block("r", "06T19:00", "06T20:00"), "occurrenceDate": "2027-01-10"}]
        self.assertEqual([(r["id"], r["placed_until"][:10]) for r in self.week(rows, blocks)["late"]],
                         [("split", "2027-01-06"), ("r", "2027-01-05")])

    def test_a_block_without_its_task_is_reported_not_guessed(self):
        self.assertEqual([r["id"] for r in self.week([], [block("gone", "04T18:00", "04T19:00")])["unread"]], ["gone"])
        self.assertEqual([r["id"] for r in self.done([block("gone", "04T18:00", "04T19:00", True)])["unread"]], ["gone"])

    def test_a_list_missing_from_the_registry_stops_it(self):
        with self.assertRaisesRegex(wh.PlanningError, "not in the registry"):
            wh.Tasks(self.model, [task("x", "NEW")], [])

    def test_pages_must_be_one_complete_read(self):
        with tempfile.TemporaryDirectory() as folder:
            first, last = Path(folder, "1.json"), Path(folder, "2.json")
            first.write_text(json.dumps({"items": [task("a")], "nextPageToken": "b"}), encoding="utf-8")
            last.write_text(json.dumps({"items": [task("b")], "nextPageToken": None}), encoding="utf-8")
            self.assertEqual(len(wh.load_pages([first, last])), 2)
            for bad in ([first], [last, last], [first, first]):
                with self.subTest(files=len(bad)), self.assertRaisesRegex(wh.PlanningError, "one complete read"):
                    wh.load_pages(bad)

    def test_the_schedule_is_cut_to_the_week_and_to_tasks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "s.json")
            rows = [block("in", "04T18:00", "04T19:00"), block("before", "03T18:00", "03T20:00"),
                    block("after", "11T18:00", "11T20:00"), block("event", "05T18:00", "05T19:00", kind="event")]
            path.write_text(json.dumps({"scheduleItems": rows}), encoding="utf-8")
            blocks = wh.load_schedule(path)
            self.assertEqual([r["itemId"] for r in blocks], ["in", "before", "after"])
            self.assertEqual(self.week([task("in"), task("before"), task("after")], blocks)["total_hours"], 1.0)

    def test_a_missing_registry_key_is_named(self):
        with tempfile.TemporaryDirectory() as folder:
            note = Path(folder, "registry.md")
            note.write_text(REGISTRY.read_text(encoding="utf-8").replace('"capped_hours"', '"other"'), encoding="utf-8")
            with self.assertRaisesRegex(wh.PlanningError, "budget.capped_hours"):
                wh.load_model(note)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as folder:
            opened, completed, schedule = (Path(folder, n) for n in ("o.json", "c.json", "s.json"))
            opened.write_text(json.dumps({"items": [task("a")], "nextPageToken": None}), encoding="utf-8")
            completed.write_text(json.dumps({"items": [], "nextPageToken": None}), encoding="utf-8")
            schedule.write_text(json.dumps({"scheduleItems": [block("a", "04T18:00", "04T19:00")]}), encoding="utf-8")
            common = ["--registry", str(REGISTRY), "--open", str(opened), "--completed", str(completed),
                      "--schedule", str(schedule)]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(wh.main(["week", "--start", "2027-01-04", "--weekly-hours", "15", *common]), 0)
            self.assertEqual(json.loads(out.getvalue())["left_hours"], 14.0)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(wh.main(["done", "--start", "2027-01-05", *common]), 1)
            self.assertIn("must be a Monday", err.getvalue())


if __name__ == "__main__":
    unittest.main()
