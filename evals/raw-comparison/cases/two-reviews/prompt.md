---
tags: [trim-batch-4]
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Run a retro on `session.md` and the two reviews in `reviews/`: what should change so that the next letter goes better? Nobody is around to answer questions.

Write it to `retro.md`, and the same proposals to `proposals.json` as a list of `{ "title", "evidence", "change", "destination" }`, most important first. I'll decide which ones to make.
