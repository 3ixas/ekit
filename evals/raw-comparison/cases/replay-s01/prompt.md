---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Drain result_queue before dispatch in LocalExecutor to prevent runtime dispatch deadlock**
>
> Fixes the runtime/dispatch-path deadlock reported in apache/airflow: during
> _process_workloads the scheduler could block in activity_queue.put() while workers
> were blocked writing results into a full result_queue pipe, a circular wait. Draining
> the result queue before each put breaks the cycle. The end()/join path is already
> handled by; this covers normal dispatch. Adds a call-order unit test and a
> bounded real-queue regression test.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
