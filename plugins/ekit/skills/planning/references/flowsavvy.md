# FlowSavvy reads and writes

Use the host's connected FlowSavvy tools; names below are that connector's. No API key is involved. Every change needs Elias's yes at the time.

## Reads

- **Open tasks**: `list_items` with `itemType` task, `completed` false, limit 200, following `nextPageToken` until it is null.
- **Completed tasks**: the same with `completed` true and `modifiedAfter` set a week before the earliest day being counted.
- **Blocks**: `get_schedule` for the week's seven days, one call per week; for `done`, from three weeks before that week to the day after it (29 days; the limit is 31). It returns tasks and events, in the calendars FlowSavvy shows, as placed.
- **Lists and hours**: `list_lists` and `list_scheduling_hours`, for IDs.

Save every page to a file for the helper, in the connector's own JSON. If the host cannot save results, write the needed fields yourself: for tasks `id`, `title`, `listId`, `priority`, `durationMinutes`, `progressMinutes`, `completed`, `recurrenceRule`, `dueDateTime`, `startDateTime`, `endDateTime`, `canBeStartedAt`, `isAutoScheduled`, `dateCreated`, `notes`; for blocks `itemId`, `itemType`, `allDay`, `title`, `startTime`, `endTime`, `completed`, `thisPartCompleted`, `occurrenceDate`.

After about 60 calls in a minute the connector refuses more. Wait a minute, then re-send only what was refused.

## The helper

`scripts/week_hours.py` only does arithmetic on saved files; `--help` describes `week`, `done` and the `--changes` file. It reads the registry's model block: `timezone`, `lists` (`name`, `id`, `counted`, `work`), `inbox_horizons` (`asap`, `high`, `normal`, `low`), `budget` (`weekly_hours`, `capped_list`, `capped_hours`), `uncounted_titles`, `ageing_weeks` and `at_risk_days`. A missing key or an unknown list stops it: fix the vault record, never supply a remembered value.

`week` adds up the blocks FlowSavvy has placed in that week, so a task placed earlier or later isn't in it; those one-offs are listed as `not_in_week`. Act on the lists as well as the totals: `late` (placed past the due date), `overdue_work`, `inbox_deadlines`, `inbox_repeats`, `no_area`, `ageing`, and `unread` (a block whose task wasn't in the saved reads: read again with an earlier `modifiedAfter`).

## Writes

- **`update_task` replaces the whole task.** Read it with `get_item`, change the named fields, and send everything else back, notes included.
- **Choosing an Inbox task** is one write: the list, that list's default hours from the registry (`schedulingHoursId`), the priority, the agreed estimate, the due date, and `canBeStartedAt` at 00:00 on the Monday of the planned week, or its own later start, so that Sunday's free time doesn't take it. A move alone keeps the old hours.
- **Estimates are the work left.** `durationMinutes` is the whole task, so write `progressMinutes` plus the work left, and leave `progressMinutes` as it is.
- **Returning a task to the Inbox**: the list `inbox` and the priority for its horizon. Keep a real deadline and clear any other due date.
- **A repeat**: take the series from the `list_items` row whose `parentItemId` is null, since `get_item` can return one edited occurrence. Send `scope` `thisAndFutureOccurrences` with `occurrenceDate` set to its first occurrence: the due date when auto-scheduled, the start date when fixed. Re-check its skipped dates afterwards.
- **Skipping a repeat once**: `delete_item` on the series with `scope` `thisOccurrence` and that block's `occurrenceDate`. Elias choosing that skip is the yes for it. Never leave the scope out or use the other one: that removes the repeat.
- **Keeping an ageing Inbox task**: add a `Kept: YYYY-MM-DD` line to its notes, or update the one there. The helper then leaves it alone until the limit passes again.
- **A new repeat** needs `isAutoIgnored` false; FlowSavvy's default is on.
- **Never put a repeat in the Inbox.** Nothing there is scheduled, so it would stop coming up.
- **Never delete a list**: its tasks go too, completed ones included.
- Nothing is pinned by hand. Leave `isAutoScheduled` as it is unless Elias asks for a fixed time.
- FlowSavvy moves blocks a few seconds after a change. Call `recalculate`, then read back every changed task and the schedule. Report a mismatch rather than retrying blindly.
