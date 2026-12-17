---
name: defend
description: Help Elias understand and defend a completed or proposed software change through code-grounded explanation, challenge, teaching, and a final reviewer-facing defence.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Defend

## Outcome

Elias can explain the change, justify the important decisions, and identify its evidence and limits.

## Method

Inspect the actual work; ask one Explain question at a time; hint, retry, teach, and recheck gaps; Challenge alternatives, edges, failure modes, and evidence; ask for a concise Defence. On a defend-only request, report a real defect and ask whether to fix it; route an authorized correction to `implement` or `debug` and offer `learn` for substantial study.

Read and follow [references/three-phase-defence.md](references/three-phase-defence.md). Preserve the interactive sequence: ask one question, wait for Elias's answer, then respond.

## Boundaries

This is an optional learning check, not a delivery gate or scored quiz. Create a note only when requested.
