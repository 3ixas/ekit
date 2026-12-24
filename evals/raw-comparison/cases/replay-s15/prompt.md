---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix(core-server): list every matching export error in SB_CORE-SERVER_0004**
>
> Applies the contribution-review suggestions: type the builder errors as
> esbuild Message via a small type guard (drops the any-cast), keep the
> detail formatter module-private, collect all "No matching export" errors
> into the card instead of only the first, split the guidance sentence,
> and pin the full card with inline snapshots (plus cases for the legacy
> fallback, data.error identity, and location: null).

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
