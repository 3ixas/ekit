# Registry (fixture)

Invented data for offline tests.

## Machine-readable model

```json
{
  "lists": [
    {
      "name": "Home",
      "area": "Home",
      "default_hours": "Evenings",
      "counted": true,
      "work": false
    },
    {
      "name": "Study",
      "area": null,
      "default_hours": "Evenings",
      "counted": true,
      "work": false
    },
    {
      "name": "Job",
      "area": null,
      "default_hours": "Work day",
      "counted": false,
      "work": true
    },
    {
      "name": "Routines",
      "area": null,
      "default_hours": "Evenings",
      "counted": false,
      "work": false
    }
  ],
  "budget": {
    "weekly_hours": 12.5,
    "planned_hours": 10,
    "lower_to_weekly_hours": 10,
    "lower_after_weeks_under_planned": 2,
    "raise_allowed_after_weeks_at_weekly": 2
  },
  "dated_inbox_window_days": 14,
  "inbox_ageing_weeks": 8,
  "do_asap_max_age_days": 2,
  "rollovers_before_review": 2,
  "uncounted_repeat_titles": [
    "Fixed ritual"
  ],
  "high_personal_repeat_titles": [
    "Practice"
  ]
}
```

## Other notes

Not part of the model.
