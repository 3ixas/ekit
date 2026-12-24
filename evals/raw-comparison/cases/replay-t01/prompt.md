---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Fix empty group/chain handling in chains and group headers**
>
> Handles empty groups and empty chains inside chains and group/chord headers.
>
> - `_chain.prepare_steps()`: normalise the head of the chain before the reverse walk. Leading empty groups are stripped and a nested chain at the head is spliced in place, so the first real task is still the one detected by `not steps` and receives the chain's partial args. Previously `_chain(group(), add.s(10))(1, 2)` silently ran `add(10)`. A chain made up of empty groups only keeps a single one, as the existing in-loop skip does, so it still yields an (empty) GroupResult.
> - `group._prepared()`, `_freeze_unroll()` and `_freeze_tasks()`: drop empty chains, which have no result to freeze and otherwise raise IndexError from `_chain.freeze()` inside a group or chord header.
>
> Regression tests cover leading, middle and trailing empty groups, nested chains with leading empty groups, a leading empty chain, chains consisting only of empty groups, and empty chains in list-backed and generator-backed group freezes.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
