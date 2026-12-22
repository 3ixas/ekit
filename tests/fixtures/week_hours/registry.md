# Example registry

## Machine-readable model

The planning skill reads this block.

```json
{
 "timezone": "Europe/London",
 "chosen_label": "picked",
 "quadrants": {"p1": "Must", "p2": "Goals", "p3": "Upkeep", "p4": "Wants"},
 "budget": {"weekly_hours": 10, "wants_hours": [1, 2]},
 "personal_hours": {
  "monday": [["18:00", "22:00"]], "tuesday": [["18:00", "22:00"]], "wednesday": [["18:00", "22:00"]],
  "thursday": [["18:00", "22:00"]], "friday": [["18:00", "22:00"]],
  "saturday": [["09:00", "12:00"], ["13:00", "00:00"]], "sunday": []
 },
 "work_projects": [{"name": "Work", "id": "W"}],
 "uncounted_titles": ["Example ritual"],
 "split_repeat_note": "create a one-off with that deadline"
}
```
