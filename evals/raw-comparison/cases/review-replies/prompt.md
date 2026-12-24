---
tags: [round-2-batch-3]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

The review comments on the `waiting-list` branch are in `review/threads.json`. Deal with them.

I'll post the replies myself, so put them in `review/replies.json` as a list of `{ "thread", "outcome", "reply" }`. `outcome` is `fixed`, `not changing`, `later` or `needs a decision`. Then tell me what I need to know before I merge.
