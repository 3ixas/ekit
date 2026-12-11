# FlowSavvy live-operation contract

## Read before deciding

- Query the current connector schema and account configuration; do not rely on old registry notes.
- Paginate until the requested review is complete.
- Keep task identity distinct from scheduled calendar blocks. A past block does not prove completion.
- For replacement-style update APIs, read the full object and preserve every field the user did not ask to change.
- Treat recurring-series scope as a decision: one occurrence, this and future, or entire series.

## Mutations

Planning, reviewing, or drafting changes does not authorize writes. When writes are authorized, make the narrowest change, preserve list/calendar placement and scheduling properties, then re-read the affected objects. Report returned IDs and any scheduling consequence.

## Known API traps

Found on the live account through the public API (December 2026); check them before any scripted write.

- `GET /api/items/{id}` on a repeating series can return an edited occurrence in place of the series. To edit a series, take its object from the list read (`GET /api/items`: the row whose `id` is the series and whose `parentItemId` is null) and send `PUT /api/tasks/{id}` with `scope=thisAndFutureOccurrences` and the series' own first occurrence date (the due date for an auto-scheduled series, the start date for a fixed-time one). That keeps one series, its ID and its settings.
- `PUT /api/tasks/{id}` replaces the whole task; omitted fields are cleared. Read it, change only the named fields, send the rest back without read-only fields, then read it back.
- Moving a task to another list through the API changes only the list, not its scheduling hours: set `schedulingHoursId` in the same write. A move inside the app applies the list's default hours. `GET /api/lists` returns each list's default hours.
- New repeating tasks default to auto-ignore on (`isAutoIgnored`), whether created in the app or the API, and no setting changes that default; set it explicitly when it should be off.
- `DELETE /api/lists/{id}` deletes the list's tasks, completed ones included.
- Creating a list through the API when no default list is set makes it the default list; the API cannot change it back, so it has to be reset in the app.
- `GET /api/items` allows 30 calls a minute and one request at a time; pace reads and back off on HTTP 429.
- A due date on an Inbox task raises no warning, and Inbox tasks are never scheduled.

## Reviews

FlowSavvy is authoritative for tasks, completion, and scheduled work. Google Calendar owns fixed commitments. Personal Knowledge owns goals and life context. Compare these sources without copying their full contents into one another.

If the connector is unavailable or pagination is incomplete, state the exact gap and avoid claims about the complete task inventory.
