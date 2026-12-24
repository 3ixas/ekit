---
name: research
description: Investigate a question against high-trust primary sources and answer it, saving the cited findings as a Markdown note when working in a repository. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Route the research as the Roles section of the shared instructions sets out. Research that ends in a decision runs on the **Lead** at `high`; a bounded repository lookup (trace a call path, locate files, gather primary evidence) can run as a fresh, read-only native subagent on the helper model that section names. For the web, follow the "Web research" section of the shared instructions, and use Aside only when the task needs an interactive or signed-in browser. When Elias asks for background research, run it as a fresh Lead child at `high` (in T3, `delegate_task`) so independent work can continue; for each claim a child's result rests on, open the cited source or lines and confirm they support it. If the chosen agent is unavailable, perform the same investigation directly and disclose that limitation. Escalate to the **Principal** only when the uncertainty still matters after this pass.

Pick the method for the kind of question from [research modes](references/research-modes.md): a current fact, a recommendation, repository or skill discovery, or recent practitioner evidence.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it. Use narrow searches and read the section you need, widening only when the first look misses. Where sources disagree, say so and show both.
2. Write the findings to a single Markdown file, citing each claim's source. For web research, require a **"Not covered or not verified"** section naming relevant angles, sources, or details the investigation did not cover or could not verify.
3. Inside a repository, save it where the repo already keeps such notes; match the existing convention, and if there is none, put it somewhere sensible. Outside a repository, return the findings instead of saving them.

When the agent finishes, read its findings before replying:

- For repository or documentation research, open the cited lines for each claim the answer or decision rests on and confirm they support what is claimed (a citation that merely exists is not enough); correct or drop any claim that does not hold, and say so.
- For web research, check the sources behind key claims and judge the result by how much relevant detail it covers — including the "Not covered or not verified" section — not only by whether the questions were answered.

Then reply with the answer in a few sentences, the confidence it deserves, and the note's path when one was saved. Outside a repository, offer to save the note.

## Owned source methods

These snapshots preserve the reviewed upstream methods. Open one only for a specific method the task needs; the owned steps above govern routing, authority, and completion. Upstream plugin paths and host instructions are historical context, not additional dependencies.

- [pstack-figure-it-out](references/source-methods/source-2-figure-it-out.md)
