# Review workflow

Todoist is the task authority. The vault's registry note (`planning_workflow.registry`) defines the model in prose and in its "Machine-readable model" block. Read it live and quote it when reporting. In outline:

- **Areas are projects; priority is the quadrant** (Must, Goals, Upkeep, Wants). It says why a task matters, not when it happens.
- **The chosen label** marks the one-offs picked for this week. Repeats show by date and never carry it.
- **The date** is the day Elias will do it, or the day it can start. **The deadline** is a real outside cut-off and nothing else.
- **Nothing moves by itself.** An unfinished one-off stays overdue until Elias decides.

## Questioning

Use the `grilling` skill as a supporting method, adapted for operational planning: investigate facts first; ask only what Elias must decide; group independent questions into one numbered round with a recommendation each; wait for answers before forming the next round. Do not turn the task inventory into a questionnaire: the proposal is one table, not an item-by-item pass. If Elias prefers one question at a time, or is on a voice call, ask one at a time.

## Sunday review

Run these in order. Nothing is prepared ahead.

1. **Read, before any question.** Things (see [Goals in Things](#goals-in-things)); every open Todoist task and last week's ticks; the coming week's events in every calendar the vault's calendar registry counts as busy; the last weekly note. Run `week_hours.py` `done` for last week, and `week` and `room` for the coming one, with `--leave` for weekdays Elias is off work. When the last weekly note has changed the weekly hours, pass its figure to `done` and `week` as `--weekly-hours`.
2. **Report**, briefly:
   - Hours ticked against the weekly hours, and where the registry's correction rule now stands. Ticks count at their estimate and work done without ticking is missing; say so when the figure decides the rule.
   - Last week's chosen tasks: finished, and not finished.
   - Work projects: anything overdue. Flags only.
   - Free hours in the coming week, when there are fewer than the plan needs.
3. **Things rollover**, as in [Goals in Things](#goals-in-things).
4. **Clear the decks.** Put these to Elias together:
   - Each unfinished chosen task: choose again, return it (label and date off, deadline kept), complete or delete. One already chosen the registry's limit of times running gets a real decision: keep, park, split or delete.
   - Anything in the Inbox: an area and a quadrant.
   - Tasks past the registry's ageing limit, a few at a time: keep or delete.
   - A milestone with nothing backing it. Backing means a named repeat, fixed ritual, chosen task or new task.
5. **Propose one-offs from starting repeats** (`starting_repeats`), as in [Todoist reads and writes](todoist.md#repeats-with-a-work-window). They join the proposal like any other task.
6. **One proposal table**: task, area, quadrant, estimate, day if there is one, and running total. Repeats come first as one line. One-offs then claim the hours in this order: real deadlines that fall in the week, tasks backing milestones, unfinished tasks chosen again, then Goals, Upkeep and Wants from the tasks not yet chosen. Mark each estimate you suggested or would change, with the reason in a few words. Wants, repeats included, stay within the registry's Wants hours. Run `week --chosen` on the table before showing it, so the total is computed; one-offs not created yet go in as new tasks.
7. **Overflow.** If deadlines and milestones alone exceed the weekly hours, show by how much and offer: leave a chosen task out, push a Want out, or skip a repeat this week only. Elias chooses. Never go over without saying so.
8. **Apply once, after Elias's yes**: Things; then in Todoist the old labels off, the new labels, estimates, dates and deadlines on, and the new one-offs created. Read back with `week` and confirm the total matches the agreed table.
9. **Record**: the Things snapshot, then the weekly note.

If a review was missed, nothing moved. The next one covers the gap and counts it once.

## The weekly note

One short note under `planning_workflow.weekly_note_root`, named and linked as the existing ones are. It is the review's only memory, so it always holds:

- **Last week**: what happened, in two or three sentences.
- **Hours line**: ticked hours, weekly hours, weeks running under them, weeks running at or over them, and the weekly hours now in force. The registry's figure applies until a note changes it.
- **Chosen**: a table of the chosen one-offs with a task link, quadrant, estimate and times chosen running. Next Sunday reads this to see what was finished and what has been carried.
- **Milestones**: each with what backs it.

No work task details.

## Rules the review carries

- **Hours counted**: repeats and chosen one-offs in personal projects. Not counted: work projects and the registry's uncounted titles. An unticked uncounted task means nothing: no catch-up, no chasing.
- **Estimates** cover the work left, not the whole task. When Elias says something ran long or short, use that for similar tasks.
- **No raising priority to win time.** Choosing a task decides whether it happens; the quadrant changes only when its importance or urgency really has.
- **Midweek arrivals.** A task that cannot wait is chosen at once and pushes a Want back; anything else waits for Sunday.
- **Structure stays put.** Do not add projects, labels, filters or sections during a review.

## Plan tomorrow

1. Read today's and overdue tasks, tomorrow's, the chosen tasks, the Inbox, tomorrow's events, and Today in Things (read only; daily planning changes nothing in Things). Run `room` with `--tasks` for tomorrow, and settle any estimate it reports missing before using its figures.
2. **Settle what is left.** Ask what happened to anything overdue or unticked today; do not assume failure. Each gets a new day, goes back to having no day, or is ticked or dropped. A missed repeat moves to its next date with no catch-up.
3. **Empty the Inbox**: propose an area, quadrant and estimate for each.
4. **Pick tomorrow** from the chosen tasks, within `left_hours`, which already allows for tomorrow's repeats and anything with a clock time that day, so do not count a chosen task that is already timed again: nearest deadline first, then quadrant order, leaving slack. Say plainly when tomorrow's estimates exceed the room, and what to drop.
5. **Give clock times to at most the registry's limit of tasks**, in real gaps: the ones that would otherwise slip. The rest keep a day only.
6. Flag any task that is not chosen and has a deadline within the registry's at-risk window.
7. Apply what Elias agrees and read it back.

## Goals in Things

Resolve `goal_authority`, `goal_access` and `goal_snapshot_root` from the live vault configuration and follow the vault's review guide. When Things 3 is the goal authority:

- Read with `uv run --with things.py`: every area, goal project (title, notes with the why and "Done when" line), its headings (This week, This quarter, This year, Later) and their milestones with status, plus the Today list. AppleScript cannot read headings. Never write to the Things database or read its data folder with plain shell commands.
- Daily planning reads Today for the week's goal focus and changes nothing in Things.
- Sunday rollover, inside the weekly review: go through last week's Today milestones; for each, Elias ticks, cancels, carries or rewrites it (nothing carries automatically). Propose the new week's milestones under each goal's This week heading, rewriting practices for that week rather than repeating them. Once he agrees, apply: create with `open -g 'things:///json?data=…'` using `list-id` (the project) and `heading-id`, `when: today`; complete, cancel or move existing milestones with `update` URLs, or with `osascript` where no heading is involved. Build any URL that needs the auth token inside one Python process: read `things.token()` into memory and call `subprocess.run(["open", "-g", url])`, so the token is never printed, logged or stored. Never delete, even on request. Read back with things.py and report the result.
- Then save the snapshot: `uv run --with things.py python scripts/things_snapshot.py "<vault>/<goal_snapshot_root>/YYYY-MM-DD — Things Snapshot.md" YYYY-MM-DD`, and confirm it reflects the read-back.
- A heading cannot be added to an existing project. A new goal is a new project created with all four headings in one `json` call, after Elias agrees.
