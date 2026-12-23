---
tags: [round-1]
max_turns: 120
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write, Bash]
---

When someone deletes a project, the dialog closes before the delete has finished, so failures go unseen and people click twice. Make the confirm dialog wait for the work: show that it's busy, ignore a second confirm, close only when it succeeds, and show the error message if it fails so they can try again. The other dialogs must keep working as they do now. `npm run check` must pass.
