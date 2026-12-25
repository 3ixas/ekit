---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **feat(issues): Merge two issues by ID or URL**
>
> If you have two issues open in separate tabs, you can now paste one issue's short ID, numeric ID, or URL into **Merge with...** on the other. The dialog previews both issues and only enables **Merge** for two different error issues in the same project. Issue Details takes you to the surviving issue after the merge.
>
> Selecting multiple issues still opens the existing confirmation under **Merge Selected**. This also removes the outdated warning about experimental unmerging.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
