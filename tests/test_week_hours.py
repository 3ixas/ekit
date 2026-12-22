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
SUNDAY = dt.date(2027, 1, 10)


def task(task_id, **fields):
    return {"id": task_id, "content": f"Task {task_id}", "priority": "p2", "projectId": "A", "duration": "1h", **fields}


def tick(object_id, when, kind="completed", project="A", **data):
    return {"id": f"{object_id}{when}{kind}", "objectId": object_id, "eventType": kind, "eventDate": when,
            "parentProjectId": project, "extraData": {"content": f"Task {object_id}", **data}}


def event(start, end, **fields):
    return {"status": "confirmed", "start": {"dateTime": start}, "end": {"dateTime": end}, **fields}


class HoursTests(unittest.TestCase):
    def setUp(self):
        self.model = wh.load_model(REGISTRY)

    def days(self, rule, due, start=MONDAY, end=SUNDAY):
        found = wh.occurrences(rule, due, start, end)
        return None if found is None else [d.day for d in found]

    def test_repeat_rules(self):
        cases = [
            ("every day", MONDAY, [4, 5, 6, 7, 8, 9, 10]),
            ("every day", dt.date(2027, 1, 8), [8, 9, 10]),
            ("every sun, tue, thu, sat", dt.date(2027, 1, 5), [5, 7, 9, 10]),
            ("every tue, thu at 09:45", dt.date(2027, 1, 5), [5, 7]),
            ("every 4 days", dt.date(2027, 1, 2), [6, 10]),
            ("every other fri at 16:00", dt.date(2027, 1, 1), []),
            ("every other fri at 16:00", dt.date(2026, 12, 25), [8]),
            ("every 5th", dt.date(2027, 1, 5), [5]),
            ("every 6 jan", dt.date(2027, 1, 6), [6]),
            ("every last sunday", dt.date(2026, 12, 27), []),
            ("every tue, thu", dt.date(2027, 1, 6), [6, 7]),
            ("every mon", dt.date(2027, 1, 5), [5]),
            ("every weekday", MONDAY, [4, 5, 6, 7, 8]),
        ]
        for rule, due, expected in cases:
            with self.subTest(rule=rule, due=due):
                self.assertEqual(self.days(rule, due), expected)
        self.assertEqual(self.days("every last sunday", MONDAY, dt.date(2027, 1, 25), dt.date(2027, 1, 31)), [31])
        self.assertEqual(self.days("every 31st", MONDAY, dt.date(2027, 2, 22), dt.date(2027, 2, 28)), [28])

    def test_a_rule_it_cannot_read_is_reported_not_guessed(self):
        self.assertIsNone(self.days("every 3rd friday", MONDAY))
        report = wh.week_report(self.model, [task("1", recurring="every 3rd friday", dueDate="2027-01-15")], MONDAY)
        self.assertEqual([r["rule"] for r in report["unread_rules"]], ["every 3rd friday"])
        self.assertEqual(report["total_hours"], 0)

    def test_week_counts_repeats_and_chosen_tasks_only(self):
        rows = [
            task("daily", recurring="every day", dueDate="2027-01-04", duration="30m"),
            task("ritual", content="Example ritual", recurring="every day", dueDate="2027-01-04"),
            task("future", recurring="every day", dueDate="2027-01-19"),
            task("picked", labels=["picked"], duration="1h30m"),
            task("want", labels=["picked"], priority="p4", duration="2.5h"),
            task("bare", labels=["picked"], duration=None),
            task("waiting"),
            task("job", projectId="W", labels=["picked"], dueDate="2027-01-01"),
        ]
        report = wh.week_report(self.model, rows, MONDAY)
        self.assertEqual((report["repeat_hours"], report["chosen_hours"], report["total_hours"], report["left_hours"]),
                         (3.5, 4.0, 7.5, 2.5))
        self.assertEqual(report["by_quadrant"], {"Must": 0.0, "Goals": 5.0, "Upkeep": 0.0, "Wants": 2.5})
        self.assertEqual(report["wants_over_by"], 0.5)
        self.assertEqual([m["id"] for m in report["missing_estimates"]], ["bare"])
        self.assertEqual([w["id"] for w in report["work_flags"]], ["job"])

    def test_a_proposal_replaces_the_labels_and_refuses_unknown_tasks(self):
        rows = [task("old", labels=["picked"]), task("new", duration=None)]
        report = wh.week_report(self.model, rows, MONDAY, {"new": "45m"})
        self.assertEqual([(c["id"], c["hours"]) for c in report["chosen"]], [("new", 0.75)])
        self.assertEqual(wh.week_report(self.model, rows, MONDAY, {})["chosen"], [])
        with self.assertRaisesRegex(wh.PlanningError, "gone"):
            wh.week_report(self.model, rows, MONDAY, {"gone": None})

    def test_a_proposal_can_hold_tasks_that_do_not_exist_yet(self):
        note = "Finish by the 24th. When this comes up, create a one-off with that deadline."
        rows = [task("repeat", recurring="every 6 jan", dueDate="2027-01-06", description=note), task("old")]
        gift = {"title": "Buy gift", "priority": "p3", "estimate": "30m"}
        report = wh.week_report(self.model, rows, MONDAY, {"old": None, "new-1": gift})
        self.assertEqual((report["total_hours"], report["by_quadrant"]["Upkeep"]), (1.5, 0.5))
        self.assertEqual([c["title"] for c in report["chosen"]], ["Task old", "Buy gift"])
        for bad in ({"repeat": None}, {"old": gift}, {"new-1": {"title": "No priority"}}):
            with self.subTest(bad=bad), self.assertRaises(wh.PlanningError):
                wh.week_report(self.model, rows, MONDAY, bad)

    def test_a_starting_repeat_is_listed_and_never_counted(self):
        note = "Finish by 24 January each time. When this comes up, create a one-off with that deadline."
        rows = [task("now", recurring="every 6 jan", dueDate="2027-01-06", description=note),
                task("late", recurring="every 1st", dueDate="2027-01-01", description=note),
                task("later", recurring="every 1 feb", dueDate="2027-02-01", description=note)]
        report = wh.week_report(self.model, rows, MONDAY)
        self.assertEqual([r["id"] for r in report["starting_repeats"]], ["now", "late"])
        self.assertEqual(report["total_hours"], 0)

    def test_an_unchosen_deadline_is_flagged(self):
        rows = [task("due", deadlineDate="2027-01-08"), task("far", deadlineDate="2027-01-30"),
                task("picked", labels=["picked"], deadlineDate="2027-01-08")]
        self.assertEqual([d["id"] for d in wh.week_report(self.model, rows, MONDAY)["deadlines_not_chosen"]], ["due"])

    def test_done_counts_each_tick_at_its_estimate(self):
        events = [
            tick("a", "2027-01-04T19:00:00.000Z", duration=60, durationUnit="minute"),
            tick("a", "2027-01-05T19:00:00.000Z", duration=60, durationUnit="minute"),
            tick("undone", "2027-01-05T19:00:00.000Z", duration=30),
            tick("undone", "2027-01-05T19:05:00.000Z", kind="uncompleted"),
            tick("bare", "2027-01-06T19:00:00.000Z"),
            tick("job", "2027-01-06T10:00:00.000Z", project="W", duration=60),
            tick("last-week", "2027-01-03T23:30:00.000Z", duration=60),
        ]
        report = wh.done_report(self.model, events, MONDAY)
        self.assertEqual(report["completed_hours"], 2.0)
        self.assertEqual(report["without_estimate"], ["Task bare"])
        self.assertEqual(report["work_ticks"], 1)

    def test_done_uses_local_days_in_summer(self):
        events = [tick("a", "2027-06-06T23:30:00.000Z", duration=60)]
        self.assertEqual(wh.done_report(self.model, events, dt.date(2027, 6, 7))["completed_hours"], 1.0)

    def test_room_takes_out_events_and_timed_tasks(self):
        events = [event("2027-01-04T17:30:00Z", "2027-01-04T18:30:00Z"),
                  event("2027-01-04T18:15:00Z", "2027-01-04T19:00:00Z"),
                  event("2027-01-04T19:00:00Z", "2027-01-04T20:00:00Z", availability="AVAILABILITY_FREE"),
                  {"start": {"date": "2027-01-04"}, "end": {"date": "2027-01-05"}}]
        tasks = [task("timed", dueDate="2027-01-04T21:00:00Z", duration="30m"), task("untimed", dueDate="2027-01-04")]
        report = wh.room_report(self.model, events, MONDAY, 1, tasks)
        self.assertEqual(report["days"][0]["gaps"], ["19:00-21:00", "21:30-22:00"])
        self.assertEqual(report["free_hours"], 2.5)

    def test_room_handles_split_windows_and_midnight(self):
        report = wh.room_report(self.model, [event("2027-01-09T22:00:00Z", "2027-01-10T01:00:00Z")],
                                dt.date(2027, 1, 9), 2)
        self.assertEqual([d["free_hours"] for d in report["days"]], [12.0, 0])

    def test_room_leaves_space_for_untimed_repeats(self):
        tasks = [task("daily", recurring="every day", dueDate="2027-01-04"),
                 task("job", projectId="W", recurring="every day", dueDate="2027-01-04"),
                 task("marker", recurring="every 4 jan", dueDate="2027-01-04",
                      description="When this comes up, create a one-off with that deadline."),
                 task("one-off", dueDate="2027-01-04")]
        day = wh.room_report(self.model, [], MONDAY, 1, tasks)["days"][0]
        self.assertEqual((day["free_hours"], day["untimed_repeat_hours"], day["left_hours"]), (4.0, 1.0, 3.0))

    def test_room_reports_a_rule_it_cannot_read(self):
        tasks = [task("untimed", recurring="every 3rd friday", dueDate="2027-01-04"),
                 task("timed", recurring="every 3rd friday", dueDate="2027-01-04T18:00:00")]
        report = wh.room_report(self.model, [], MONDAY, 1, tasks)
        self.assertEqual([r["id"] for r in report["unread_rules"]], ["untimed", "timed"])
        self.assertEqual(report["days"][0]["left_hours"], 2.0)

    def test_room_reports_missing_estimates_on_the_days_it_covers(self):
        tasks = [task("repeat", recurring="every day", dueDate="2027-01-04", duration=None),
                 task("timed", dueDate="2027-01-04T18:00:00", duration=None),
                 task("later", recurring="every day", dueDate="2027-01-06", duration=None),
                 task("job", projectId="W", recurring="every day", dueDate="2027-01-04", duration=None)]
        report = wh.room_report(self.model, [], MONDAY, 1, tasks)
        self.assertEqual([m["id"] for m in report["missing_estimates"]], ["repeat", "timed"])

    def test_an_uncounted_title_never_counts_when_chosen(self):
        rows = [task("1", content="Example ritual", labels=["picked"]), task("2", labels=["picked"])]
        report = wh.week_report(self.model, rows, MONDAY)
        self.assertEqual((report["total_hours"], report["by_quadrant"]["Goals"]), (1.0, 1.0))

    def test_a_leave_day_gets_saturday_hours(self):
        report = wh.room_report(self.model, [], MONDAY, 2, None, [MONDAY])
        self.assertEqual([d["free_hours"] for d in report["days"]], [14.0, 4.0])


class InputTests(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = wh.main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def test_an_incomplete_read_stops(self):
        with tempfile.TemporaryDirectory() as folder:
            first, last = Path(folder, "1.json"), Path(folder, "2.json")
            first.write_text(json.dumps({"tasks": [task("1", labels=["picked"])], "hasMore": True}))
            last.write_text(json.dumps({"tasks": [task("2", labels=["picked"])], "hasMore": False}))
            base = ("week", "--registry", REGISTRY, "--start", "2027-01-04", "--tasks")
            code, _, err = self.run_cli(*base, first)
            self.assertEqual(code, 1)
            self.assertIn("not one complete read", err)
            code, out, _ = self.run_cli(*base, first, last)
            self.assertEqual((code, json.loads(out)["chosen_hours"]), (0, 2.0))
            _, out, _ = self.run_cli(*base, first, last, "--weekly-hours", "7.5")
            self.assertEqual((json.loads(out)["weekly_hours"], json.loads(out)["left_hours"]), (7.5, 5.5))
            ticks = Path(folder, "ticks.json")
            ticks.write_text(json.dumps({"events": [], "hasMore": False}))
            _, out, _ = self.run_cli("done", "--registry", REGISTRY, "--start", "2027-01-04", "--activity", ticks,
                                     "--weekly-hours", "7.5")
            self.assertEqual(json.loads(out)["weekly_hours"], 7.5)
            self.assertEqual(self.run_cli("week", "--registry", REGISTRY, "--start", "2027-01-05", "--tasks", last)[0], 1)

    def test_a_registry_without_a_needed_key_stops(self):
        with tempfile.TemporaryDirectory() as folder:
            note = Path(folder, "registry.md")
            note.write_text(REGISTRY.read_text().replace('"weekly_hours": 10, ', ""))
            with self.assertRaisesRegex(wh.PlanningError, "budget.weekly_hours"):
                wh.load_model(note)
            note.write_text("# Nothing here\n")
            with self.assertRaisesRegex(wh.PlanningError, "Machine-readable model"):
                wh.load_model(note)

    def test_a_strange_estimate_stops(self):
        self.assertEqual([wh.minutes(v) for v in ("1h30m", "1.5h", "45m", None)], [90, 90, 45, None])
        with self.assertRaises(wh.PlanningError):
            wh.minutes("a while")


if __name__ == "__main__":
    unittest.main()
