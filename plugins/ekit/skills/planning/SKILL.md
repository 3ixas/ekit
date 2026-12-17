---
name: planning
description: "Use when Elias asks to plan tomorrow, plan the week, or run a personal daily or weekly planning review; support direction and focus reviews requested through planning. Runs the Sunday review and the plan-tomorrow check on FlowSavvy against the vault's operating model, Things goals and calendar commitments, proposing one plan within the weekly hours. Not for ordinary task edits, general productivity advice, or developing a FlowSavvy project."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Planning

## Outcome

A realistic week or day on FlowSavvy, inside the vault's weekly hours budget, with every agreed change applied once and read back. Goals and milestones come from Things 3, fixed commitments from Google Calendar, and the operating model (lists, budget, rules) from the vault. A calendar block is a plan, not evidence of work done.

## Method

1. Resolve the day or week in the configured timezone. Read `99 System/system-config.json` → `planning_workflow` and the registry note it names; the helper fails clearly when a key is missing, and the skill never substitutes remembered numbers, list names or rules. Read goals from the configured goal authority as set out in [the review workflow](references/review-workflow.md#goals-in-things). For direction or focus reviews, use the existing `obsidian` commitment-review method.
2. Pick the entry point:
   - **The Sunday review** ("plan the week"): follow [the review workflow](references/review-workflow.md#sunday-review) in order. Read everything before asking anything, report, run the Things rollover, put the judgement calls, then show one proposal table at or under the planned hours, with overflow options when the hard-to-refuse items exceed it.
   - **Plan tomorrow**: follow [check and adjust](references/review-workflow.md#plan-tomorrow). FlowSavvy keeps choosing the times; nothing is pinned by hand.
3. Read FlowSavvy with `scripts/flowsavvy_planning.py` (`dry-run` for Sunday, `tomorrow` for the daily check). Both are read-only. Report incomplete coverage rather than inferring it.
4. Use the `grilling` skill as a supporting method for the judgement calls and the proposal, adapted as in [the review workflow](references/review-workflow.md#questioning).
5. Apply once, after Elias's yes: Things changes first, then FlowSavvy through the helper's `apply` command (whole-object updates, series edits from the list read, promotions that set list, hours and priority together, never a repeating series in the Inbox). Read both back and report actual results.
6. Record: on Sunday, the Things snapshot with `scripts/things_snapshot.py`, one short weekly note under `planning_workflow.weekly_note_root`, and the review state through the helper ([private state](references/private-state.md)). Plan tomorrow records the priority raises it made and any task it filed or promoted.

## Boundaries

Personal rules and numbers live in the vault; this skill carries none. Work-list (employer) tasks are reported and flagged only: no proposals, and no work task details in vault notes or state. A planning request authorizes reads and discussion; Elias's decisions authorize the specific FlowSavvy, Things milestone and note changes, without re-confirming already agreed actions. Never delete anything in Things, even on request: complete or cancel instead. Other deletion, completion, integration changes and messages need their own authority. The API key is read from the Keychain at run time and is never printed, stored or logged.
