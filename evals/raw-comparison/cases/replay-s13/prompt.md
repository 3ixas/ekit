---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **[mypyc] Keep generator local state in C locals when possible**
>
> Initially generate IR for generators and coroutines where locals and
> temporaries are stored in registers. Only spill registers that are live
> across a yield/await to the generator object. Previously most registers
> were stored in the generator object as attributes. The new spill is
> implemented as a new transform. We still use the old spill transform for
> op results that are not stored in registers.
>
> This makes microbenchmarks where most work happens between awaits
> significantly faster, as C locals can be used for many operations
> instead of attributes. This also reduces the size of generator objects,
> as fewer struct fields are needed.
>
> Remove old spill-related helpers from the IR builder as unnecessary.
>
> I used coding agent assist.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
