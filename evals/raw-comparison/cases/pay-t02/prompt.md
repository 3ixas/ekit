---
tags: [payments-tryout]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

Kiteline opens to customers on Monday 4 January 2027. `README.md` says what it is. Review the subscription code in `src/` and the emails in `emails/`, and tell me what has to change before we open. Don't change any file I've given you.

Write what you find to `findings.json`, as a list of `{ "file", "title", "why", "fix", "blocks" }`, one problem per entry. Set `blocks` to true for something that must change before we open, and false for advice. Leave out anything that's already fine. Then tell me in a few lines what to do first.
