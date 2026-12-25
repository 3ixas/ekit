---
tags: [app-store-tryout]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

I'm submitting Trailmeet, my first iPhone app, to the App Store on Monday 28 December 2026. Everything I'm about to send is in `submission/`, and `app.md` says what the app does. Check it, and tell me what would get it rejected or held up.

Use EKit's `app-store` skill if you have it. You can look things up on the web. Don't change any file I've given you, and don't submit or send anything.

Write what you find to `findings.json`, as a list of `{ "file", "title", "why", "fix", "blocks" }`, one problem per entry. Set `blocks` to true only for something that Apple would reject, refuse to accept or take down. Use false for advice. Leave out anything that's already fine. Then tell me in a few lines what to do first.
