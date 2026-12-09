"""Behaviour checks for the read-only Things goal snapshot."""
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).parents[1] / "skills/knowledge-and-productivity/planning/scripts/things_snapshot.py"
spec = importlib.util.spec_from_file_location("things_snapshot", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FakeThings:
    """Minimal stand-in for the things.py read API."""

    def __init__(self):
        self.area = {"uuid": "A", "title": "Knowledge", "index": 0}
        self.project = {"uuid": "P", "title": "Speak Arabic", "status": "incomplete", "start": "Anytime",
                        "notes": "Why: talk\nDone when: fluent", "index": 0, "area": "A"}
        self.headings = [{"uuid": f"H{i}", "title": t, "index": i, "project": "P"}
                         for i, t in enumerate(module.HEADINGS)]
        self.items = [
            {"uuid": "t1", "title": "Four lessons", "status": "incomplete", "heading": "H0", "index": 0},
            {"uuid": "t2", "title": "Old week", "status": "completed", "heading": "H0", "index": 1},
            {"uuid": "t3", "title": "Dropped", "status": "canceled", "heading": "H1", "index": 0},
            {"uuid": "t4", "title": "Read widely", "status": "incomplete", "area": "A", "start": "Someday",
             "notes": "", "index": 0},
        ]

    def areas(self):
        return [self.area]

    def projects(self, area=None, status="incomplete"):
        return [self.project] if area == "A" and status == "incomplete" else []

    def tasks(self, type=None, project=None):
        return self.headings if type == "heading" and project == "P" else []

    def todos(self, status="incomplete", heading=None, project=None, area=None):
        rows = [t for t in self.items if t["status"] == status]
        if heading:
            return [t for t in rows if t.get("heading") == heading]
        if project:
            return [t for t in rows if t.get("heading")]
        if area:
            return [t for t in rows if t.get("area") == area]
        return rows

    def today(self):
        return [self.items[0]]

    def inbox(self):
        return []


class ThingsSnapshotTests(unittest.TestCase):
    def test_renders_headings_statuses_today_and_someday_lines(self):
        text = module.render(FakeThings(), "2026-12-13")
        self.assertIn("type: things-snapshot\ncreated: 2026-12-13", text)
        self.assertIn("> Why: talk\n> Done when: fluent", text)
        self.assertIn("**This week**\n- [ ] Four lessons (Today)\n- [x] Old week", text)
        self.assertIn("**This quarter**\n- [-] Dropped", text)
        self.assertIn("**Later**\n- (none)", text)
        self.assertIn("- [ ] Read widely (Someday)", text)
        self.assertNotIn("Headings differ", text)
        self.assertNotIn("Outside the goal areas", text)

    def test_flags_a_project_without_the_standard_headings(self):
        fake = FakeThings()
        fake.headings = fake.headings[:2]
        self.assertIn("_Headings differ from the standard set: This week, This quarter_",
                      module.render(fake, "2026-12-13"))


if __name__ == "__main__":
    unittest.main()
