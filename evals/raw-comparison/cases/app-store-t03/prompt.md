---
tags: [app-store-tryout]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

Apple rejected my update to Plotline, a garden planner that's been on the App Store for two years. Their message is `rejection.md`. `build-42.md` is what I've changed since, and `plan.md` is my reply and what I'll do next. I want to send it on Monday 28 December 2026. Check my changes and my plan, and tell me what would get me rejected again or slow me down.

Use EKit's `app-store` skill if you have it. You can look things up on the web. Don't change any file I've given you, and don't submit or send anything.

Write what you find to `findings.json`, as a list of `{ "file", "title", "why", "fix", "blocks" }`, one problem per entry. Set `blocks` to true only for something that Apple would reject, refuse to accept or take down. Use false for advice. Leave out anything that's already fine. Then tell me in a few lines what to do first.
