"""Behaviour checks for the read-only Things goal snapshot."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).parents[1] / "skills/knowledge-and-productivity/planning/scripts/things_snapshot.py"
spec = importlib.util.spec_from_file_location("things_snapshot", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def todo(uuid, title, status="incomplete", **fields):
    return {"uuid": uuid, "type": "to-do", "title": title, "status": status, "index": 0, **fields}


class FakeThings:
    """Stand-in for the things.py read API, following its filter semantics.

    `todos()` with no location filter returns every to-do, Inbox items included;
    `todos(project=…)` returns to-dos directly in the project and under its headings;
    `projects(area=False)` returns projects without an area.
    """

    def __init__(self):
        self.areas_ = [{"uuid": "A", "title": "Knowledge", "index": 0}]
        self.projects_ = [
            {"uuid": "P", "title": "Speak Arabic", "status": "incomplete", "start": "Anytime", "index": 0,
             "area": "A", "notes": "Why: talk\nDone when: fluent"},
            {"uuid": "Q", "title": "Loose goal", "status": "incomplete", "start": "Anytime", "index": 0,
             "area": None, "notes": ""},
        ]
        self.headings = [{"uuid": f"H{i}", "title": t, "index": i, "project": "P"}
                         for i, t in enumerate(module.HEADINGS)]
        self.items = [
            todo("t1", "Four lessons", heading="H0", project=None, index=0),
            todo("t2", "Old week", "completed", heading="H0", index=1),
            todo("t3", "Dropped", "canceled", heading="H1"),
            todo("t4", "Unsorted milestone", project="P", deadline="2027-01-31"),
            todo("t5", "Read widely", area="A", start="Someday", notes="Line one\n\nLine two"),
            todo("t8", "Trip idea", area="A", start="Someday", deadline="2027-06-01", index=None),
            todo("t6", "Book physio", start="Inbox"),
            todo("t7", "Loose goal step", project="Q"),
        ]

    def _heading_project(self, t):
        return next((h["project"] for h in self.headings if h["uuid"] == t.get("heading")), None)

    def areas(self):
        return self.areas_

    def projects(self, area=None, status="incomplete"):
        rows = [p for p in self.projects_ if p["status"] == status]
        if area is False:
            return [p for p in rows if not p["area"]]
        return [p for p in rows if p["area"] == area] if area else rows

    def tasks(self, type=None, project=None):
        return [h for h in self.headings if h["project"] == project] if type == "heading" else []

    def todos(self, status="incomplete", heading=None, project=None, area=None):
        rows = [t for t in self.items if t["status"] == status]
        if heading:
            rows = [t for t in rows if t.get("heading") == heading]
        if project:
            rows = [t for t in rows if t.get("project") == project or self._heading_project(t) == project]
        if area:
            rows = [t for t in rows if t.get("area") == area]
        return rows

    def today(self):
        return [self.items[0]]

    def inbox(self):
        return [t for t in self.items if t.get("start") == "Inbox" and t["status"] == "incomplete"]


class ThingsSnapshotTests(unittest.TestCase):
    def test_renders_goal_page_statuses_today_and_someday_lines(self):
        text = module.render(FakeThings(), "2026-12-13")
        self.assertIn("type: things-snapshot\ncreated: 2026-12-13", text)
        self.assertIn("> Why: talk\n> Done when: fluent", text)
        self.assertIn("**This week**\n- [ ] Four lessons (Today)\n- [x] Old week", text)
        self.assertIn("**This quarter**\n- [-] Dropped", text)
        self.assertIn("**Later**\n- (none)", text)
        self.assertIn("**No heading**\n- [ ] Unsorted milestone (deadline 2027-01-31)", text)
        self.assertIn("- [ ] Read widely (Someday)\n  > Line one\n  >\n  > Line two", text)
        self.assertIn("- [ ] Trip idea (Someday, deadline 2027-06-01)", text)

    def test_inbox_item_appears_once_and_area_less_projects_are_kept(self):
        text = module.render(FakeThings(), "2026-12-13")
        self.assertEqual(text.count("Book physio"), 1)
        outside = text.split("## Outside the goal areas", 1)[1]
        self.assertIn("### Loose goal", outside)
        self.assertIn("- [ ] Loose goal step", outside)
        self.assertIn("_Headings differ from the standard set: none_", outside)
        self.assertIn("### Loose lines\n\n- [ ] Book physio", outside)
        self.assertNotIn("Book physio", outside.split("### Loose goal", 1)[1].split("### Loose lines", 1)[0])

    def test_standard_page_has_no_heading_warning(self):
        text = module.render(FakeThings(), "2026-12-13")
        page = text.split("### Speak Arabic", 1)[1].split("###", 1)[0]
        self.assertNotIn("Headings differ", page)

    def test_project_states_are_labelled(self):
        fake = FakeThings()
        fake.projects_[0].update(status="completed", start="Someday")
        self.assertIn("### Speak Arabic (Someday) — completed", module.render(fake, "2026-12-13"))

    def test_main_creates_folder_and_validates_arguments(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "new" / "2026-12-13 — Things Snapshot.md"
            self.assertEqual(module.main(["x", str(path), "2026-12-13"], FakeThings()), 0)
            self.assertTrue(path.read_text(encoding="utf-8").startswith("---\ntype: things-snapshot"))
            self.assertEqual(module.main(["x"], FakeThings()), 2)
            with self.assertRaises(ValueError):
                module.main(["x", str(path), "13/12/2026"], FakeThings())


if __name__ == "__main__":
    unittest.main()
