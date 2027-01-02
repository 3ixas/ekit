---
name: planning
description: "On request: plan the week or tomorrow, or run the Sunday review, in FlowSavvy. Not for ordinary task edits."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Planning

## Outcome

A realistic week or day in FlowSavvy, inside the vault's weekly hours, with every agreed change applied once and read back. Elias chooses what happens this week; FlowSavvy chooses the times. Goals and milestones come from Things 3, fixed commitments from Google Calendar, and the operating model (lists, Inbox horizons, budget, rules) from the vault. A calendar block is a plan, not evidence of work done.

## Method

1. Resolve the day or week in the configured timezone. Read `99 System/system-config.json` → `planning_workflow` and the registry note it names. If `task_authority` is not FlowSavvy, or a key is missing, stop and say so; never substitute remembered numbers, names or rules. For direction or focus reviews, use the existing `obsidian` commitment-review method.
2. Pick the entry point:
   - **The Sunday review** ("plan the week"): follow [the review workflow](references/review-workflow.md#sunday-review) in order. Read everything before asking anything.
   - **Plan tomorrow**: follow [plan tomorrow](references/review-workflow.md#plan-tomorrow).
3. Read and change FlowSavvy through the host's connected FlowSavvy tools, following [FlowSavvy reads and writes](references/flowsavvy.md). Add up hours with `scripts/week_hours.py`, never by eye. Without the connection, stop and say the live read did not run.
4. Check the time estimate of every task being chosen. Suggest a better one where FlowSavvy's looks wrong or is only the default; Elias accepts or counters it.
5. Use the `grilling` skill as a supporting method for the decisions, adapted as in [the review workflow](references/review-workflow.md#questioning).
6. Apply once, after Elias's yes: Things first, then FlowSavvy. Read both back and report actual results.
7. Record on Sunday: the Things snapshot with `scripts/things_snapshot.py`, and [one weekly note](references/review-workflow.md#the-weekly-note). Plan tomorrow records nothing.

## Boundaries

Personal rules and numbers live in the vault; this skill carries none. Work-list (employer) tasks are reported and flagged only: no proposals, and no work task details in vault notes. A planning request authorizes reads and discussion; Elias's decisions authorize the specific FlowSavvy, Things milestone and note changes, without re-confirming already agreed actions. Never delete anything in Things, even on request: complete or cancel instead. Other deletion, completion, integration changes and messages need their own authority.
