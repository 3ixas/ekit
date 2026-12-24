---
name: blast-radius
description: "Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running real code instead of writing it up. Use for 'blast radius of X', 'what could this break', or reviewing a small diff you don't trust."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Blast radius

Find what a change breaks somewhere else, before it ships. The reader can already list the callers. Look for the breakage that a symbol search won't show.

Every answer:

1. finds the one or two facts that the change's safety rests on, and proves them by running the real code. A writeup that sounds right proves nothing;
2. pastes the output of that run;
3. uses the report format below, wherever it's written, including a file;
4. takes **at most 500 words**, not counting code and output.

## How sure are you

Take each of those facts as far down this list as is cheap, and say where it stopped:

1. You said so.
2. You pointed at the line: a real `file:line`, or the library's own source.
3. You walked through the bad case step by step, and it can't happen.
4. You ran it: a script or test that calls the real code and fails if you're wrong.
5. You reproduced it in the running app.

Anything short of step 4 is **unproven**. Say so, and never round up.

## Steps

1. Read the change: the diff, every symbol it adds, changes or deletes, and what now behaves differently without the diff saying so. Pull any PR and commits, as `why` does for its code anchor.
2. Find the one fact it's safe because of, and spend your time there. If it holds, most of the scary cases go with it.
3. Look where a search stops: the source of the library you call, at its pinned version and with local patches; when things run; saved data, database columns, API responses and wire formats; other languages that read the same bytes; feature flags; code several steps downstream.
4. Prove the fact. Run the real code and paste what happened. If safety depends on how real data is spread, compare before and after on an authorised, representative sample, and report the sample, the total, who is affected and the limits. Made-up data doesn't stand in for production; without suitable data, the impact is unproven.
5. Give each risk an honest likelihood and cost. Cite a real `file:line`. A search that finds nothing is still an answer. Never invent a caller or an API.
6. For a large change, use independent reviewers when the host has them and the task allows delegation. Give each the same pinned change and question, then reconcile their evidence. Keep the run's model unless the user authorises another. If no independent review ran, say so.

## What to hand back

- **Verdict.** One line: safe, fix first, or don't ship.
- **What it does.** Including the part that isn't obvious.
- **The one fact it's safe because of.** The fact, the step you reached, and the proof, or "unproven". If running it showed the fact is false, say that.
- **Risks.** Only real ones: how it breaks, the `file:line`, how likely, how bad and how to check. Paste the proof for the ones that matter.
- **Cleared.** What you checked, and why it's fine.
- **Before you merge.** The cheapest test that catches the real bug, including the script you wrote.

Use the `writing` skill when the report needs an editorial pass. Remove private details before any authorised publication. This review doesn't authorise publishing.
