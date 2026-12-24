---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix: clear socket._meta after response to prevent keep-alive leaks**
>
> When a route has an onTimeout hook, the socket is tagged with `_meta = { context, request, reply }` to prevent duplicate listener registration. This reference was never cleared, keeping request/reply objects alive for the entire lifetime of the socket on keep-alive connections.
>
> Clear `socket._meta` in onResFinished when the current request still owns the property (a `socket._meta.request === request` guard prevents clearing a reference already claimed by the next request on the same socket).
>
> Add a test that asserts `socket._meta` is null inside the onResponse hook, which runs after onResFinished completes the cleanup.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
