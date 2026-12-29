---
name: why
description: "How code works, where new code should live, and why it or a decision is the way it is. Also helps Elias defend a change to a reviewer."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Why

## Pick the job

- **How something works, where new code should live, or what's wrong with an architecture:** follow [how](references/how.md) instead of the rest of this file.
- **Elias wants to understand a change well enough to defend it:** follow [defend](references/defend.md) instead.
- **Why it's this way:** the rest of this file. Find the problem that led to it, the choices turned down and the limits it had to fit.

The work changes nothing except the report, and neither do its helpers. The report takes **at most 700 words**, not counting Sources Consulted.

## Who investigates

The **Lead** at `high`, as the Roles section sets out, coordinating native subagents on this thread's model. In any other thread, do step 1 and any search whose tool only this thread can reach, then hand steps 2 and 3 to one fresh Lead child at `high` (in T3, `delegate_task`). It writes nothing, keeps its MCP access and starts its own investigators where its host allows. Give it the question, the anchor, this skill with its references, and your findings. If no child can start, run the steps here and say so.

## 1. Anchor the question in code

If the target is vague, state your best guess and carry on. Record the files and lines, symbols, commits that touched them (through renames), and the PR numbers and ticket IDs they mention. Read substantive PRs in full with `gh`, comments and reviews included. The latest commit may only have moved the code, so trace each part to the change that made it.

## 2. Search all seven kinds of evidence

Map each tool and MCP server here to the one kind it mainly holds: **source control**, **issue tracker**, **long documents**, **team chat**, **infrastructure monitoring**, **error tracking** or **product analytics**. The [playbooks](references/source-playbook.md) say what each is best for and how to search it.

- **One or two kinds to search:** do it in one pass, with the matching playbooks.
- **Three or more:** start one investigator for each kind, all in one message, never two kinds each. Give each [the investigator prompt](references/investigator-prompt.md), its one playbook adapted to the tool you have, the anchor and the question. They write nothing and keep their MCP access, so don't use a read-only mode that removes MCP tools.
- **Defensive code** (null checks, retries, timeouts, rate limits, feature flags, egress guards): look for [incident history](references/sources/incident-postmortem.md) in every kind too.

**Skip a kind only for a written reason:** no tool here reaches it, or it can't possibly apply. "Probably nothing there" isn't a reason. An unreachable repository, missing command or failed sign-in is a gap, not a search, and an empty result shows only that those queries found nothing. Stopping at source control is rare: only when one commit is the whole story, its PR gives the full answer and nothing else would add to it. Say so.

## 3. Weigh the findings

Weigh the findings yourself, by [how to state confidence](references/epistemics.md). Code isn't evidence of its own intent, and the user's guess is one hypothesis to test. Merge findings that cite the same item, and show both sides when sources disagree.

## 4. Check and present

The thread that presents the answer does this itself, even when a child wrote it. Open the source behind each claim the answer rests on and confirm that it says so, including tickets, documents and chats that only this thread can reach. Correct or drop what doesn't hold, and say so. Edit for clarity, but **never strengthen a claim's confidence**.

## Output format

Use this wherever the answer is written, including a file. Group claims that share a source, and leave out what doesn't bear on the question.

- **Answer.** A short paragraph: the reason, how sure you are, and whether the user's own guess holds.
- **What We Found.** Only what someone wrote down or several sources point to, each marked `[Direct]` or `[Supported]` and cited: commit, PR, ticket, URL or `file:line`.
- **What We Can Reasonably Infer.** Hedged, with the reasoning. Leave out when empty.
- **Competing Hypotheses.** Evidence for and against each. Leave out when the answer is clear.
- **What We Don't Know.** What nobody wrote down: each open question, what was searched, and who would probably know. An honest gap beats a likely story.
- **Sources Consulted.** All seven kinds: `- <Source>: <what was searched, and in which thread>. <what was found, "no relevant results", or "skipped" and the reason>.` Kinds with no tool here can share one line.

When the question comes before a change to this code, finish with what to **Preserve**, **Change** and **Avoid**, and the **Risk** of each.
