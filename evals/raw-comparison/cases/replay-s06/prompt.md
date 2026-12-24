---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix(stacktrace): canonicalize mapped SCM paths**
>
> Canonicalize stack-frame and code-mapping paths before using them for
> SCM lookups.
>
> Existing support for absolute frame paths, Windows paths,
> filename-prefix mappings, and Perforce repository-root mappings is
> preserved.
>
> Refs SCM-154

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
