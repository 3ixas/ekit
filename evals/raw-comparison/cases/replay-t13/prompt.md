---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **ref(tables): CellAction is now a RevealOnHover Button**
>
> `Open external link` has been removed because the link is now just a regular link again.
>
> We use absolute positioning on purpose, so the button that gets revealed while hovering might overlap with the text. The alternative is always reserving space for the button, which can lead to more truncation which is likely worse.
>
> `View Samples` becomes a real button now rather than a clickable icon.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
