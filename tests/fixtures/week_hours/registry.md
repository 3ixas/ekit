# Example registry

## Machine-readable model

The planning skill reads this block.

```json
{
 "timezone": "Europe/London",
 "lists": [
  {"name": "Aims", "id": "A", "counted": true, "work": false},
  {"name": "Extras", "id": "E", "counted": true, "work": false},
  {"name": "Job", "id": "W", "counted": false, "work": true},
  {"name": "Routines", "id": "R", "counted": false, "work": false}
 ],
 "inbox_horizons": {"asap": "Next", "high": "Soon", "normal": "Later", "low": "Someday"},
 "budget": {"weekly_hours": 10, "capped_list": "Extras", "capped_hours": 2},
 "uncounted_titles": ["Example ritual"],
 "ageing_weeks": 8,
 "at_risk_days": 7
}
```
