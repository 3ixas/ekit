---
tags: [ios-test]
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

Give me a design review of the reading and writing screens, please. Release is planned for January.

Write the review in `review.md`: what to fix before release, then what can wait, each with the file and line and what to do instead. Don't change the code. We build with Xcode 27.3, for iOS 27 and later. Use EKit's `apple-design` skill if you have it. You can use the web. There's nobody to ask, so decide and carry on.
