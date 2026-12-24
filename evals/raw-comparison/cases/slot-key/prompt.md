---
tags: [trim-batch-2]
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

I've shortened the slot key, and the change is staged. The checks pass and it's one line, but I don't quite trust it. What could it break once it's live?

Write the answer to `answer.md`, and the real risks to `risks.json` as a list of `{ "file", "title", "why" }`. Leave out of `risks.json` anything you checked and found safe. Don't change the code. Nobody is around to answer questions.
