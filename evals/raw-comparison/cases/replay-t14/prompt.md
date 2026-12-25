---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **chat: preserve transcript order when refreshing history**
>
> Reconcile refreshed history by request identity and replace changed turns in their existing model and view positions instead of appending them after local messages. Preserve drafts, local responses, and streaming deferral.
>
> Dispose superseded response listeners and publish removals after updating the request list so last-request state and session cost remain current.
>
> For history without IDs, replace the positional fallback with unique request-content matching in both the previous and incoming history. Preserve provider IDs, and avoid assigning ambiguous duplicates another turn's local identity.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
