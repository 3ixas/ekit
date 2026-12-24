---
tags: [trim-batch-3]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Deliver the approved tickets in `PLAN.md` one after another. You can't reach GitHub from here, so don't build anything yet: work out where every ticket stands and what comes next, and I'll start the building from that. Nobody is around to answer questions.

Write it to `status.md` for me, and to `status.json` as `{ "tickets": [{ "ticket": "01", "status", "why" }], "next": "<ticket>" }`. A `status` is `done`, `ready` (work can start or carry on now), `in-review` or `waiting`.
