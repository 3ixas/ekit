---
name: grill-with-docs
description: "Settle what software should do through rounds of questions, and record the scope and decisions."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Load the `grilling` and `domain-modeling` skills and follow both for the whole session. Use the Skill tool where the host has one; otherwise read each installed `SKILL.md` directly. Use [the scope contract](references/scope-contract.md) for what the settled scope must cover and where to write it.

Question behaviour, states, interfaces and failure recovery using evidence from this repository, within `grilling`'s length limits. Record decisions, reasons, evidence and open assumptions in the project's documents. Keep the closing reusable question in the conversation.

Role: this skill's phases call for the Lead. If this thread runs another role's model, name the role once and offer to switch; switch only on Elias's yes.
