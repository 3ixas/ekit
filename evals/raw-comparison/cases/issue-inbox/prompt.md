---
tags: [trim-batch-4]
max_turns: 100
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Triage the four new issues in `issues/`. I maintain this project, but I'm away today and GitHub can't be reached from here, so go ahead with whatever you'd recommend for each one.

Write each comment exactly as it should be posted to `outbox/<number>.md`, and `outbox/labels.json` as `{ "41": { "labels": [], "close": false } }`, with the labels as they are on GitHub. You can update the project's notes. Don't change the code or the issue files.
