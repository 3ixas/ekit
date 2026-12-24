---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **perf(memory): install derived internals on a per-constructor prototype**
>
> Moves lazily-derived `_zod` internals (`values`, `pattern`, `optin`, `optout`, `propValues`) onto a per-constructor prototype instead of installing an accessor on every instance.
>
> Wrapper schemas shrink the most: `.nullable()`/`.readonly()` 2.4 KB to 665 B, `.optional()` 1.9 KB to 694 B. Construction of `.optional()` is ~1.96x faster; parse is unchanged. Costs +77 B classic and +13 B mini gzipped.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
