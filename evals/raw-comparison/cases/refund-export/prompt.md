---
tags: [round-1]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

Finance says the refunds export is wrong: some customers who got money back are missing, and some totals are off. Work out why and fix it. `buildRefundExport` keeps its name, arguments and row shape. `npm run check` must pass.
