# Private state and the FlowSavvy helper

`scripts/flowsavvy_planning.py` reads FlowSavvy, applies agreed writes and keeps the review state. Every command takes `--vault <vault root>` and prints JSON (or a Markdown table with `dry-run --markdown`); errors go to stderr with exit status 1. Use the host's authorised local-vault access when the vault is outside its writable workspace.

## What it reads from the vault

`99 System/system-config.json` → `planning_workflow` must hold `task_authority` (FlowSavvy), `registry`, `review_state`, `weekly_note_root` (paths relative to the vault) and `timezone`. The registry note holds one fenced `json` block under the heading "Machine-readable model":

- `lists`: one entry per FlowSavvy list with `name`, `default_hours` (the name of its default scheduling hours), `counted` and `work` (true or false; a list is never both). Other keys, such as `area`, are ignored.
- `budget`: `weekly_hours`, `planned_hours`, and the correction rule's `lower_to_weekly_hours`, `lower_after_weeks_under_planned` and `raise_allowed_after_weeks_at_weekly`.
- `dated_inbox_window_days`, `inbox_ageing_weeks`, `do_asap_max_age_days`, `rollovers_before_review`, `uncounted_repeat_titles` and `high_personal_repeat_titles`.

A missing key stops the helper with a message naming it. Fix the vault record; never supply a remembered value.

## The API key

Read at run time from the macOS Keychain item `flowsavvy-api-key`; on a host where the Keychain cannot be read, from the file named by `FLOWSAVVY_API_KEY_FILE`, which must be readable by its owner only. The key is never printed, logged, stored in the vault, the repository or the state. If neither is available, stop and report that the live read did not run; do not ask for the key in chat.

## Commands

- `dry-run [--today YYYY-MM-DD] [--backing FILE] [--markdown]`: the Sunday report inputs, judgement calls, dated-Inbox sweep and the proposal table. `--backing` is a JSON array of task IDs that back this week's milestones. Read-only.
- `tomorrow [--today YYYY-MM-DD]`: the plan-tomorrow inputs. Read-only.
- `apply`: reads a JSON array of agreed writes on stdin and runs them one at a time, stopping at the first failure:
  - `{"op": "promote", "id", "list", "priority"}`: an Inbox task into the named list with that list's scheduling hours and the priority, in one write.
  - `{"op": "park", "id", "priority"?}`: a one-off into the Inbox.
  - `{"op": "update", "id", "changes": {...}}`: a one-off task.
  - `{"op": "series", "id", "changes": {...}}`: a whole repeating series.
- `state show` and `state update` (operations on stdin, below).

`--fixture FILE` on `dry-run` and `tomorrow` answers reads from an offline file instead of the API; it exists for tests and demonstrations.

## API traps the helper encodes

- `GET /api/items` is paginated (up to 200 a page) and allows 30 calls a minute, one request at a time; the helper paces calls and backs off on HTTP 429.
- `PUT /api/tasks/{id}` replaces the whole task. The helper reads the task, changes only the named fields, strips read-only fields, sends everything else back, then reads it back and compares every field.
- A series is edited from its row in the list read (the row whose `id` is the series and whose `parentItemId` is null), never from `GET /api/items/{id}`, which can return an edited occurrence. The write uses `scope=thisAndFutureOccurrences` with the series' own first occurrence date: the due date for an auto-scheduled series, the start date for a fixed-time one.
- An API move changes only the list; promotion sets the hours explicitly.
- The helper refuses every redirect, so the key is never sent to another address, and stops on any response whose rows are not an array of objects (`null` counts as none). A read-back must be the same task, and a repeating task, or one the write would make repeat, never goes to the Inbox.

## The state file

`planning_workflow.review_state` is private JSON holding IDs, dates and levels only: no titles, notes, reasons or work details.

```json
{
  "version": 1,
  "inbox": {"<task id>": {"entered": "YYYY-MM-DD", "level": "low|normal|high|asap", "home": "<list id or null>"}},
  "active": {"<task id>": {"level": "...", "rollovers": 0, "since": "YYYY-MM-DD"}},
  "last_review": {"date": "YYYY-MM-DD", "levels": {"<task or series id>": "..."}},
  "raises": [{"id": "...", "date": "YYYY-MM-DD", "from": "...", "to": "..."}],
  "budget": {"weekly_hours": null, "planned_hours": null, "under_streak": 0, "full_streak": 0}
}
```

`budget` hours are null until the correction rule changes them; the registry's values apply until then. A version 0 file (the migration seed: `inbox`, `active`, `repeatLevels`, `seeded`) is read as version 1 in memory and rewritten as version 1 on the first update, keeping every entry; `seeded` becomes the last review date and each active entry's `since`, and `repeatLevels` join the last review's levels. An absent file is an empty state. Malformed state is never overwritten: stop and report it.

`state update` applies these operations under a lock, then replaces the file atomically with owner-only permissions; if any operation is invalid, nothing is written:

- `park` (`id`, `entered`, `level`, `home`), `promote` (`id`, `level`, `date`; also drops any last-review level, so a promotion never counts as a raise), `activate` (`id`, `level`, `date`: a task chosen without passing through the Inbox), `forget` (`id`: completed or deleted). `date` becomes the active entry's `since`, which ages a task that went active at Do ASAP.
- `rollover` (`id`), `keep` (`id`, `date`: resets the Inbox clock), `level` (`id`, `level`), `home` (`id`, `home`).
- `raise` (`id`, `date`, `from`, `to`).
- `close-review` (`date`, `levels`, optional `budget`): sets the last review and clears the raises. `levels` names active tasks and repeats only; an Inbox task is refused.

The state adds no write authority, and it is not proof of completion.
