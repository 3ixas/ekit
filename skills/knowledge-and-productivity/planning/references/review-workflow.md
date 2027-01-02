# Review workflow

FlowSavvy is the task authority and scheduler. The vault's registry note (`planning_workflow.registry`) defines the model in prose and in its "Machine-readable model" block. Read it live and quote it when reporting. In outline:

- **The lists hold this week.** Everything in a list is scheduled: the chosen one-offs, the repeats, and all work tasks. In a list, priority is priority.
- **The Inbox holds the rest** and is never scheduled. There, priority is a time horizon, not importance: the registry's `inbox_horizons` says which.
- **The emoji that starts a title** is its life area. A new task without one has not been sorted yet.
- **FlowSavvy picks the times.** Nothing is pinned by hand.

## Questioning

Use the `grilling` skill as a supporting method, adapted for operational planning: investigate facts first; ask only what Elias must decide; group independent questions into one numbered round with a recommendation each; wait for answers before forming the next round. Do not turn the task inventory into a questionnaire: the proposal is one table, not an item-by-item pass. If Elias prefers one question at a time, or is on a voice call, ask one at a time.

## Sunday review

Run these in order. Nothing is prepared ahead.

1. **Read, before any question.** Things (see [Goals in Things](#goals-in-things)); every open FlowSavvy task, the tasks completed in the last week, and the blocks for last week and the coming one; the coming week's events in every calendar the vault's calendar registry counts as busy; the last weekly note. Run `week_hours.py` `done` for last week and `week` for the coming one. When the last weekly note has changed the weekly hours, pass its figure to both as `--weekly-hours`.
2. **Report**, briefly:
   - Hours ticked against the weekly hours, and where the registry's correction rule now stands. Ticks count at their estimate and work done without ticking is missing; say so when the figure decides the rule.
   - Last week's chosen tasks: finished, and not finished.
   - The work list: anything overdue. Flags only.
   - Anything FlowSavvy has placed past its due date (`late`; a flag only for the work list), and a repeat in the Inbox.
3. **Things rollover**, as in [Goals in Things](#goals-in-things).
4. **Clear the decks.** Put these to Elias together:
   - Each unfinished one-off in a counted list: keep it for this week, return it to the Inbox at a horizon, complete or delete. One already chosen the registry's limit of times running gets a real decision: keep, park, split or delete.
   - New Inbox tasks with no life area: an emoji and a horizon.
   - Inbox tasks past the registry's ageing limit, a few at a time: keep, which needs its `Kept:` line, or delete.
   - A milestone with nothing backing it. Backing means a named repeat, fixed ritual, chosen task or new task.
5. **One proposal table**: task, list, estimate, real deadline if there is one, and running total. Repeats come first as one line. One-offs then claim the hours in this order: real deadlines that fall in the week (Inbox ones are in `inbox_deadlines`), tasks backing milestones, unfinished tasks being kept, then the Inbox's first horizon. The registry's capped list stays within its hours. Mark each estimate you would change, with the reason in a few words. Run `week --changes` on the table before showing it, so the total is computed.
6. **Overflow.** If deadlines and milestones alone exceed the weekly hours, show by how much and offer: return a chosen task, leave something from the capped list out, or skip a repeat this week only. Elias chooses. Never go over without saying so.
7. **Move the horizons up.** Once the first horizon has gone into lists, propose its refill for the following week from the second, and the second's from the third when it runs short. Show only the tasks you suggest moving.
8. **Apply once, after Elias's yes**: Things; then FlowSavvy. A chosen task with no real deadline is due at the registry's `chosen_due`, so FlowSavvy warns when the week does not fit. Read back with `week`, confirm the total matches the agreed table, and report anything still `late`.
9. **Record**: the Things snapshot, then the weekly note.

If a review was missed, nothing moved. The next one covers the gap and counts it once.

## The weekly note

One short note under `planning_workflow.weekly_note_root`, named and linked as the existing ones are. It is the review's only memory, so it always holds:

- **Last week**: what happened, in two or three sentences.
- **Hours line**: ticked hours, weekly hours, weeks running under them, weeks running at or over them, and the weekly hours now in force. The registry's figure applies until a note changes it. Leave out a week the registry says is not counted.
- **Chosen**: a table of the chosen one-offs with a task link, list, estimate and times chosen running. Next Sunday reads this to see what was finished and what has been carried.
- **Milestones**: each with what backs it.

No work task details.

## Rules the review carries

- **Hours counted**: repeats and chosen one-offs in the registry's counted lists. Not counted: the work list, lists marked not counted, and the uncounted titles. An unticked uncounted task means nothing: no catch-up, no chasing.
- **Estimates** cover the work left, not the whole task. When Elias says something ran long or short, use that for similar tasks.
- **No raising priority to win time.** Choosing a task decides whether it happens; priority only orders work within the week.
- **Midweek arrivals.** A task that cannot wait goes straight into its list and pushes something from the capped list back; anything else waits in the Inbox for Sunday.
- **Structure stays put.** Do not add, rename or delete lists, calendars or scheduling hours during a review.

## Plan tomorrow

Check and adjust; FlowSavvy keeps choosing the times.

1. Read today's and tomorrow's blocks, open tasks, tomorrow's events, and Today in Things (read only; daily planning changes nothing in Things).
2. **Settle what is left.** Ask what happened to anything unticked today; do not assume failure. Each is ticked, left for FlowSavvy to place again, returned to the Inbox or dropped.
3. **Sort new Inbox tasks**: propose a life-area emoji and a horizon for each.
4. **Check tomorrow**: show the day in order. Flag clashes between blocks and events, and tasks placed past their due date. Say plainly when the day is too full, and what to push back.
5. Flag any Inbox task with a deadline within the registry's at-risk window.
6. Apply what Elias agrees and read it back.

## Goals in Things

Resolve `goal_authority`, `goal_access` and `goal_snapshot_root` from the live vault configuration and follow the vault's review guide. When Things 3 is the goal authority:

- Read with `uv run --with things.py`: every area, goal project (title, notes with the why and "Done when" line), its headings (This week, This quarter, This year, Later) and their milestones with status, plus the Today list. AppleScript cannot read headings. Never write to the Things database or read its data folder with plain shell commands.
- Daily planning reads Today for the week's goal focus and changes nothing in Things.
- Sunday rollover, inside the weekly review: go through last week's Today milestones; for each, Elias ticks, cancels, carries or rewrites it (nothing carries automatically). Propose the new week's milestones under each goal's This week heading, rewriting practices for that week rather than repeating them. Once he agrees, apply: create with `open -g 'things:///json?data=…'` using `list-id` (the project) and `heading-id`, `when: today`; complete, cancel or move existing milestones with `update` URLs, or with `osascript` where no heading is involved. Build any URL that needs the auth token inside one Python process: read `things.token()` into memory and call `subprocess.run(["open", "-g", url])`, so the token is never printed, logged or stored. Never delete, even on request. Read back with things.py and report the result.
- Then save the snapshot: `uv run --with things.py python scripts/things_snapshot.py "<vault>/<goal_snapshot_root>/YYYY-MM-DD — Things Snapshot.md" YYYY-MM-DD`, and confirm it reflects the read-back.
- A heading cannot be added to an existing project. A new goal is a new project created with all four headings in one `json` call, after Elias agrees.
