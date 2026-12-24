---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models; deepens or refreshes existing codebase research. Can critique architecture. Use why for motivation."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# How

Explain how existing code works, so that a senior engineer who is new to it could start working there. `why` covers the reasons behind it.

- **Explain** (default).
- **Critique**, when asked for architectural problems or improvements: explain first, then judge.
- **Refresh research**, when asked to deepen, verify or refresh an existing research document: follow [research refresh](references/research-refresh.md). An ordinary explanation edits no documents.

## Who explores

- **Open-ended questions** run on the **Lead** at `high`, as the Roles section of the shared instructions sets out. In a Lead thread, run the steps here, with native subagents on this thread's model.
- **Elsewhere,** settle what the question means here, then hand the exploring and explaining to one fresh, read-only Lead child at `high` (in T3, `delegate_task`). Give it the question, your reading of it, the repository path, this skill's method, the explorer prompt and the output format, and ask for `file:line` citations. It explores by itself, using explorers only for a complex question where its host allows, and they stay on its model.
- **A bounded question** (trace one call path, locate files, gather evidence) can go to one fresh, read-only native subagent on the helper model that section names.
- **Refresh, from another thread:** pick the document here (refresh step 1), then pass it and [research refresh](references/research-refresh.md) to the child, which does steps 2 and 3 and returns cited corrections.
- **Critics** follow their own model rule, below.

If no child can start, run the steps here and say so.

## Explain

1. **Settle the scope.** If the question is ambiguous, state your best reading and carry on. Don't ask.
2. **Explore, read-only.** Do it yourself in one pass for a single module or a narrow question, and when in doubt. For a subsystem across several files or services, start two to four explorers in one message, each with [the explorer prompt](references/explorer-prompt.md) and its own part of the system. Then combine their findings yourself, and check the code where they disagree.
3. **Check the citations.** For each claim that the explanation, a decision or an authorised edit rests on, open the cited lines and confirm that they say so. Existing isn't enough. Correct or drop what doesn't hold, and say so. If a child wrote the explanation, edit it only lightly.
4. **Present it.**

### Output format

Use the sections that the question needs:

- **Overview.** What it is, what it does and why it exists, in a paragraph or two.
- **Key Concepts.** The few types, services or ideas needed for the rest.
- **How It Works.** The flow, from trigger to result, in prose that names files and functions. Include code only when a point needs it, and a diagram only when it makes the flow clearer.
- **Where Things Live.** The files needed to start working here.
- **Gotchas.** What would trip someone up, and anything that couldn't be traced.

When Elias asks to be shown, or a flow, structure or change is clearer as a picture, answer with the smallest fitting view from [visual answers](references/visual-answers.md) instead.

## Critique

1. Run Explain in full.
2. Start at least two read-only critics in one message, each on a different model where the host allows, otherwise on the strongest available, at a higher effort when the architecture calls for it. Give each [the critic prompt](references/critic-prompt.md) with the explanation, the file paths and [the rubric](references/critique-rubric.md).
3. Judge their findings; don't just collect them. Check each against the code, then sort it: **Act on**, **Consider** (real, but the cost may not be worth it), **Noted** (valid, low priority) or **Dismissed** (wrong, missing context or taste).

Present the explanation first, so that it stands alone, then the verdict.
