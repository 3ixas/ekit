---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix(taskworker): Reset database connections when a task fails**
>
> Taskbroker enforces `processing_deadline_duration` by raising `ProcessingDeadlineExceeded` from a SIGALRM handler. When that lands inside Django's `Atomic.__exit__` after `in_atomic_block` is cleared but before COMMIT finishes, the cleanup's `set_autocommit(True)` fails. The connection is left mid-transaction with autocommit off, and every later task on that worker child fails until the child hits its max task count and is replaced. In one case that was ~40 minutes and 8k+ failures.
>
> This adds `DatabaseConnectionResetHook`, a `ContextHook` in the same shape as `LocalCacheClearHook`. When a task raises anything, including `ProcessingDeadlineExceeded`, it closes every open Django connection and re-raises, so the next task reconnects from a clean state. Successful tasks keep their connections.
>
> Details:
> - `close()` leaves a connection that is still flagged `in_atomic_block` in place, so the hook clears that flag first. No atomic block can legitimately be open once an error has left the task.
> - The hook's exit still runs inside the deadline alarm, so SIGALRM is blocked while the connections close. A deadline that comes due meanwhile is raised as soon as the mask is restored.
> - It's registered first in `context_hooks` so its cleanup runs after the other hooks.
>
> Not covered: the task where the deadline lands still loses its writes. This only stops the damage from spreading to later tasks.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
