---
tags: [round-2]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

`buildMonthReport` takes several minutes for our biggest customers. Make it fast without changing what it returns. The rules for the store are in `src/store.ts`, and you can't change that file. `npm run check` must pass.
