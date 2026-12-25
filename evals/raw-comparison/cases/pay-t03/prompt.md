---
tags: [payments-tryout]
max_turns: 100
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash, WebSearch, WebFetch]
---

Add our winter offer: from 18 January 2027, new monthly customers pay half price for their first three months, then the normal price. `docs/billing.md` describes how billing works today. Set `offer: "winter"` on a subscription to use it. Make the charges, the emails in `noticesFor` and the sign-up text right for it, add tests, and update the doc. `npm run check` must pass.
