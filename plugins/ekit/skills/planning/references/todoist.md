# Todoist reads and writes

Use the host's connected Todoist tools; tool names below are the official connector's. No API key is involved. Every change needs Elias's yes at the time.

## Reads

- **Open tasks**: one `find-tasks` query, `view all`, 100 at a time, following the cursor until `hasMore` is false. Save every page to a file for the helper. Do not mix pages from different queries: the helper checks that one read is complete.
- **Ticks**: `find-activity` with `objectType` task and `initiatorId` set to Elias's user ID, for `eventType` completed and again for uncompleted over the same dates. It includes every tick of a repeat; `find-completed-tasks` does not. Run the helper on both reads merged into one `{"events": [...], "hasMore": false}` file.
- **Ageing tasks**: `created before: -N days & !recurring & no date & no deadline`, less the chosen ones and any whose description carries a `Kept: YYYY-MM-DD` line newer than the limit. When Elias keeps one, add or update that line.
- **Events**: each busy calendar separately, with a page size large enough for the week.

Filters cannot test an estimate. Due times come back as local clock times whatever suffix they carry.

## The helper

`scripts/week_hours.py` only does arithmetic on saved files. `week`, `done` and `room` are described in its `--help`. It reads the registry's model block, which must hold `timezone`, `chosen_label`, `quadrants` (`p1` to `p4`), `budget` (`weekly_hours`, `wants_hours`), `personal_hours` (per weekday, lists of `["HH:MM", "HH:MM"]`), `work_projects` (`name`, `id`), `uncounted_titles` and `split_repeat_note`. A missing key stops it: fix the vault record, never supply a remembered value.

Act on what it lists as well as the totals: `missing_estimates`, `deadlines_not_chosen`, `starting_repeats`, `work_flags`, and `unread_rules` (repeats whose rule it could not read, where `week` leaves them out of the total and `room` reserves only the next due date; count by hand just what is missing, and say so).

If the host cannot save tool results to files, write the needed fields to JSON yourself: `id`, `content`, `description`, `projectId`, `priority`, `duration`, `dueDate`, `deadlineDate`, `recurring`, `labels`.

## Writes

- **Dates**: `reschedule-tasks`. It keeps a repeat repeating. A `dueString` sent through `update-tasks` replaces the repeat rule.
- **Labels**: `update-tasks` replaces the whole set, so send the task's other labels back with the change.
- **Estimates and deadlines**: `update-tasks`. A deadline cannot go on a repeat.
- **Never** send a task's existing project, section or parent back; it is treated as a move.
- Send batches within each tool's limit, and after a partial failure re-send only the failed items.
- Read back everything changed. Report a mismatch rather than retrying blindly.

## Repeats with a work window

Some yearly and monthly repeats only mark when work can start, because Todoist allows no deadline on a repeat. Their description holds the finish-by date and the registry's `split_repeat_note`. When one starts on or before the week's end:

1. Create a one-off in the same project with the same title, quadrant and estimate, dated the start and with the finish-by date as its deadline. Check first that the one-off does not already exist.
2. Move the repeat to its next start date with `reschedule-tasks`. Do not tick it: a tick would count as hours done.
