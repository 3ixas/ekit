---
tags: [round-2]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

Finish `handleWebhook` so each account's plan access and payments stay right. `docs/provider.md` describes what the payment provider sends, and `docs/access.md` describes what an account should end up with. Keep the function's name and arguments, and the shape `readAccount` returns. `npm run check` must pass.
