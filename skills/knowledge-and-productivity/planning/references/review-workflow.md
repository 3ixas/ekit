# Review workflow

FlowSavvy is the task authority and scheduler. The vault's registry note (`planning_workflow.registry`, its "Machine-readable model" block) holds the operating model: which lists are counted, which is the work list, each list's default scheduling hours, the weekly and planned hours, the correction rule, the dated-Inbox window, the Inbox ageing limit, the Do ASAP age limit, the rollover limit, the repeats outside the count and the personal repeats that run at High. Read them live; quote them from the registry when reporting. The helper is `scripts/flowsavvy_planning.py --vault <vault>`; see [private state](private-state.md) for its commands.

## Questioning

Use the `grilling` skill as a supporting method, adapted for operational planning: investigate facts first; ask only what Elias must decide; group independent questions into one numbered round with a recommendation each; wait for answers before forming the next round. Do not turn the task inventory into a questionnaire: the proposal is one table, not an item-by-item pass. If Elias prefers one question at a time, follow that.

## Sunday review

Run these in order. Nothing is prepared ahead.

1. **Read, before any question.** Things (every goal, its milestones, Today; see [Goals in Things](#goals-in-things)); FlowSavvy through `dry-run` (lists, Inbox, open tasks, last week's completed blocks, next week's schedule); the coming week's fixed commitments in Google Calendar; the review state. Pass the IDs of tasks backing this week's milestones with `--backing` once they are known; rerun the dry run after the rollover if they change.
2. **Report.** From the dry run: counted personal hours completed against the weekly budget and where the correction rule stands; what the reserve went on; priority raises since the last review (promotions excluded); Low tasks completed against returned; work-list hours completed and any work task that is overdue or Do ASAP past the registry's age limit (FlowSavvy's warnings are not in the API: ask Elias or look in the app); any personal Do ASAP task past that limit; any repeat with auto-ignore back on, or at a level the registry's repeat rule does not give it; a coming week whose fixed commitments leave less room in the counted lists' scheduling hours than the plan needs (`room_next_week`), checked against Google Calendar.
3. **Things rollover**, as in [Goals in Things](#goals-in-things).
4. **Judgement calls**, before the proposal: milestones with nothing backing them (backing means naming a repeat, a fixed ritual, an active task, an Inbox task to promote or a new task to create); tasks that have reached the registry's rollover limit; Inbox tasks parked longer than the ageing limit (keeping one resets its clock).
5. **One proposal table**, never above the planned hours without saying so. After the counted repeats, one-offs claim hours in this order: real deadlines whose start date falls this week (including dated Inbox tasks being filed), tasks backing this week's milestones, unfinished Normal, High and Do ASAP tasks still in lists, then the Inbox ladder from Do ASAP down, oldest first within a level. Unfinished Low tasks are proposed for return to the Inbox. At promotion a task becomes Normal unless it meets the High test; its Inbox level is dropped.
6. **Overflow.** If the hard-to-refuse items exceed the planned hours, show by how much and offer: return a rollover, thin a repeat for this week only, or plan into the reserve on purpose. Elias chooses.
7. **Apply once, after Elias's yes**: Things changes, then FlowSavvy moves, hours and priorities through `apply`. Read both back. The helper stops at the first failed or mismatched write; report it and do not retry blindly.
8. **Record**: the Things snapshot, a short weekly note under `planning_workflow.weekly_note_root` covering last week's result and this week's plan (it names a backing item for every milestone and holds no work task details), and the review state: park, promote, rollover, keep and forget operations for what changed, then `close-review` with every active task's and personal repeat's level and the updated budget streaks.

## Rules the review carries

- **Dated Inbox tasks** are filed into their list when their start date is within the registry's dated-Inbox window, or at once if they have a due date and no start date. Further-off ones stay in the Inbox and are listed in the report. The home list comes from the state's Inbox entry when recorded; otherwise propose one.
- **Repeating series are never parked in the Inbox.** The helper refuses that write; a series found there is reported for moving back.
- **Promotion** always sets the list, the list's scheduling hours and the priority in one write; hours do not follow an API move.
- **No raising priority to get time.** A raise is recorded with its date; the review reports every raise since the last review.
- **Rollover.** An unfinished Low task returns to the Inbox by default. Unfinished Normal and High tasks stay active and their remaining hours count first. Rollover counts rise once per review held, not per week missed.
- **Missed Sunday:** nothing moves. The next review covers the gap.
- **Outside the count:** the work list, lists the registry marks not counted, fixed-time tasks and the registry's uncounted repeat titles. An unticked block in an uncounted, non-work list means nothing: no catch-up, no chasing.
- **Completed hours** come from FlowSavvy's completed blocks, which undercount work done without ticking. Say so when the figure decides the correction rule.

## Plan tomorrow

Check and adjust; FlowSavvy keeps choosing the times and nothing is pinned by hand.

1. Run `tomorrow`: today's unticked task blocks, tomorrow's placed blocks, Do ASAP tasks past the age limit, the dated-Inbox sweep and the reserve room left this week. Read tomorrow's fixed commitments in Google Calendar and Today in Things (read only; daily planning changes nothing in Things).
2. Ask what happened to anything unticked today; do not assume failure. Flag clashes between commitments and placed blocks, warnings Elias reports, and Do ASAP tasks past the age limit.
3. File the dated Inbox tasks the sweep found. Offer an Inbox task only when the reserve has room for it.
4. Apply what Elias agrees through `apply`, read it back, and record any priority raise (`raise`) and any filed or promoted task in the state for Sunday's count.

## Goals in Things

Resolve `goal_authority`, `goal_access` and `goal_snapshot_root` from the live vault configuration and follow the vault's review guide. When Things 3 is the goal authority:

- Read with `uv run --with things.py`: every area, goal project (title, notes with the why and "Done when" line), its headings (This week, This quarter, This year, Later) and their milestones with status, plus the Today list. AppleScript cannot read headings. Never write to the Things database or read its data folder with plain shell commands.
- Daily planning reads Today for the week's goal focus and changes nothing in Things.
- Sunday rollover, inside the weekly review: go through last week's Today milestones; for each, Elias ticks, cancels, carries or rewrites it (nothing carries automatically). Propose the new week's milestones under each goal's This week heading, rewriting practices for that week rather than repeating them. Once he agrees, apply: create with `open -g 'things:///json?data=…'` using `list-id` (the project) and `heading-id`, `when: today`; complete, cancel or move existing milestones with `update` URLs, or with `osascript` where no heading is involved. Build any URL that needs the auth token inside one Python process: read `things.token()` into memory and call `subprocess.run(["open", "-g", url])`, so the token is never printed, logged or stored. Never delete, even on request. Read back with things.py and report the result.
- Then save the snapshot: `uv run --with things.py python scripts/things_snapshot.py "<vault>/<goal_snapshot_root>/YYYY-MM-DD — Things Snapshot.md" YYYY-MM-DD`, and confirm it reflects the read-back.
- A heading cannot be added to an existing project. A new goal is a new project created with all four headings in one `json` call, after Elias agrees.
