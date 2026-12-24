---
tags: [trim-batch-1]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Ticket 07 is built and staged. Review the staged slice against `HEAD` before it's committed. The ticket is `tickets/07-pause-membership.md`, and `proof.md` is the implementer's proof plan. An Engineer built it with claude-opus-5-6 at medium. Nobody is around to answer questions, and don't change the code.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before committing.
