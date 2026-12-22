---
name: planning
description: "Use when Elias asks to plan tomorrow, plan the week, or run a personal daily or weekly planning review; support direction and focus reviews requested through planning. Runs the Sunday review and the plan-tomorrow check on Todoist against the vault's operating model, Things goals and calendar commitments, proposing one plan within the weekly hours. Not for ordinary task edits or general productivity advice."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Planning

## Outcome

A realistic week or day in Todoist, inside the vault's weekly hours, with every agreed change applied once and read back. Elias chooses what happens this week; nothing is scheduled for him. Goals and milestones come from Things 3, fixed commitments from Google Calendar, and the operating model (areas, quadrants, budget, rules) from the vault. A date or a calendar block is a plan, not evidence of work done.

## Method

1. Resolve the day or week in the configured timezone. Read `99 System/system-config.json` → `planning_workflow` and the registry note it names. If `task_authority` is not Todoist, or a key is missing, stop and say so; never substitute remembered numbers, names or rules. For direction or focus reviews, use the existing `obsidian` commitment-review method.
2. Pick the entry point:
   - **The Sunday review** ("plan the week"): follow [the review workflow](references/review-workflow.md#sunday-review) in order. Read everything before asking anything.
   - **Plan tomorrow**: follow [plan tomorrow](references/review-workflow.md#plan-tomorrow).
3. Read and change Todoist through the host's connected Todoist tools, following [Todoist reads and writes](references/todoist.md). Add up hours with `scripts/week_hours.py`, never by eye. Without the connection, stop and say the live read did not run.
4. Give every task being chosen a time estimate. Show Todoist's where it has one and suggest one where it does not; Elias accepts or counters it.
5. Use the `grilling` skill as a supporting method for the decisions, adapted as in [the review workflow](references/review-workflow.md#questioning).
6. Apply once, after Elias's yes: Things first, then Todoist. Read both back and report actual results.
7. Record on Sunday: the Things snapshot with `scripts/things_snapshot.py`, and [one weekly note](references/review-workflow.md#the-weekly-note). Plan tomorrow records nothing.

## Boundaries

Personal rules and numbers live in the vault; this skill carries none. Work-project (employer) tasks are reported and flagged only: no proposals, and no work task details in vault notes. A planning request authorizes reads and discussion; Elias's decisions authorize the specific Todoist, Things milestone and note changes, without re-confirming already agreed actions. Never delete anything in Things, even on request: complete or cancel instead. Other deletion, completion, integration changes and messages need their own authority.
