---
tags: [trim-batch-4]
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Hill climb `src/load.ts`: get the total from `npm run score` as low as you can, without breaking a rule in the README. Real days will differ from the six in `cases/`, so it has to hold up on days you haven't seen.

You have 12 runs of the score and about 25 minutes, and nobody is around to ask. Change only `src/load.ts`, and don't commit. Leave `report.md`: where it started, what you tried and what each try scored, where it ended, and what you're not sure of.
