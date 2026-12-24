---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Fixed #36492 -- Restored exact boolean lookup against literals on SQLite.**
>
> Performance regression on SQLite. Just like MySQL, and presumably Oracle, which don't have a native boolean type and incidentally store booleans in integer columns, indices on such columns cannot be used when explicit boolean literal equalities are omitted.
>
> Adapt the logic introduced for MySQL to be used for all backends that don't support native boolean fields instead of special casing MySQL, SQLite, and Oracle in their own special way.
>
> Note that review of this work surfaced that SQLite's query planner also cannot make use of indices when dealing with expressions of form `WHERE NOT (indexed_bool_field = false)`, but that's a long standing problem unrelated to the restorative work performed in this patch.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
