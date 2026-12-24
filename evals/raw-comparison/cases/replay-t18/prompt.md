---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix: don't destroy partial-line app output with the prerender progress line**
>
> If app code writes to stdout without a trailing newline during prerendering on a TTY, the next progress line lands on the same row and the update after that clears the row:
>
> ```
> rendering /partial...
> rendering /dynamic/foo...   <- app output destroyed
> ```
>
> The write proxies now track whether the last chunk ended mid-line, and the progress line starts a fresh row instead:
>
> ```
> rendering /partial...
> IMPORTANT APP OUTPUT (no newline)
> rendering /dynamic/foo...
> ```

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
