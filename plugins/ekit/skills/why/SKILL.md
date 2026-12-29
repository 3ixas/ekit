---
name: why
description: "How code works, where new code should live, and why it or a decision is the way it is: history, rationale, regressions and thresholds. Also helps Elias defend a change to a reviewer."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Why

## Pick the job

- **How something works, where new code should live, or what's wrong with an architecture:** follow [how](references/how.md) instead of the rest of this file.
- **Elias wants to understand a change well enough to defend it:** follow [defend](references/defend.md) instead of the rest of this file.
- **Why it's this way:** the rest of this file.

Find out why code is the way it is: the problem that led to it, the choices that were turned down and the limits it had to fit.

Every answer:

1. searches **all seven kinds of evidence** below, or says why one wasn't searched;
2. cites every claim about intent, and keeps what the record says apart from what you infer;
3. names what nobody wrote down. An honest gap beats a likely story;
4. opens with the answer, then uses the output format below, wherever it's written, including a file;
5. takes **at most 700 words**, not counting Sources Consulted. Group claims that share a source, and leave out what doesn't bear on the question.

The work changes nothing except the report. That covers every child and investigator.

## Who investigates

Investigation runs on the **Lead** at `high`, as the Roles section of the shared instructions sets out. In a Lead thread, coordinate the steps here with native subagents on this thread's model. Elsewhere, build the code anchor here, then hand steps 2 and 3 to one fresh Lead child at `high` (in T3, `delegate_task`), which writes nothing, keeps its MCP access and starts its own investigators where its host allows. Run any search whose tool only this thread can reach here first. Give the child the question, the anchor, this skill and its references, and those findings. Note in Sources Consulted where each search ran. If no child can start, run the steps here on this thread's model and say so.

## 1. Anchor the question in code

If the target is vague, take your best guess from the conversation, say so in a line and carry on.

Record the files and lines, the symbols, the commits that touched them (through renames), and the PR numbers and ticket IDs those mention. Read any substantive PRs in full with `gh`, comments and reviews included. Every investigator gets this anchor.

## 2. Search every kind of evidence

List the tools and MCP servers this host has, and map each to the one kind it mainly holds:

| Evidence | Examples | Best for |
|---|---|---|
| Source control | git, `gh`, comments, tests, decision records in the repository | Reasons given when the change was made or reviewed |
| Issue tracker | Linear, Jira, GitHub Issues | The customer, deadline or project behind it |
| Long documents | Notion, Confluence, Google Docs | Designs, rejected options, postmortems |
| Team chat | Slack, Discord, Teams | Decisions that never reached a document |
| Infrastructure monitoring | Datadog, Grafana, Honeycomb | Timeouts, retries, limits, and what was happening at the time |
| Error tracking | Sentry, Rollbar | The failures behind defensive code |
| Product analytics | Databricks, BigQuery, Snowflake | Flags, experiments, migrations, where a number came from |

**With one or two kinds to search,** do it in one pass, using [the playbooks](references/source-playbook.md) that match. **With three or more,** start one investigator for each, all in one message. One investigator never covers two kinds. Each gets:

- [the investigator prompt](references/investigator-prompt.md);
- the one matching [source playbook](references/source-playbook.md), adapted to the tool you have;
- the code anchor and the user's question.

They keep their MCP access and write nothing. Don't use a read-only mode that removes MCP tools.

When the code looks defensive (null checks, retries, timeouts, rate limits, feature flags, egress guards), look for [incident history](references/sources/incident-postmortem.md) in every kind as well.

**Skip a kind only for a written reason:** no tool here reaches it, which is a gap, or it can't possibly apply, such as error tracking for a build script. "Probably nothing there" isn't a reason: search, and report the empty result. An unreachable repository, missing command or failed sign-in is a gap too, not a search. An empty result shows only that those queries found nothing.

You may stop at source control when one commit is the whole story, its PR gives the full answer and the other searches would add nothing. Say so. This is rare.

## 3. Bring it together

Weigh the findings yourself, by [how to state confidence](references/epistemics.md). Merge findings that cite the same item, and check any citation you doubt. When two sources disagree, show both.

## 4. Check and present

Open the source behind each claim the answer rests on, and confirm that it says so. Existing isn't enough. That includes tickets, documents and chats only this thread can reach. Correct or drop what doesn't hold, and say so. Then present it. You may edit for clarity, but **never strengthen its confidence**.

## Output format

- **Answer.** First, in a short paragraph: the reason, how sure you are, and whether the user's own guess holds.
- **What We Found.** Only claims that someone wrote down or that several sources point to, each marked `[Direct]` or `[Supported]` and cited: commit, PR, ticket, URL or `file:line`.
- **What We Can Reasonably Infer.** Hedged, with the reasoning shown. Leave it out when there's nothing.
- **Competing Hypotheses.** Evidence for and against each. Leave it out when the answer is clear.
- **What We Don't Know.** Each open question, what was searched for it, and who would probably know.
- **Sources Consulted.** All seven kinds: `- <Source>: <what was searched>. <what was found, "no relevant results", or "skipped" and the reason>.` Kinds with no tool here can share one line.

When the question comes before a change to this code, finish with what to **Preserve**, **Change** and **Avoid**, and the **Risk** of each.

## Easy to get wrong

- Code isn't evidence of its own intent. "It checks for null to handle null" is what it does, not why.
- The user's own guess is one hypothesis. Check it like any other.
- The latest commit may only have moved the code. Trace each part of the current shape to the change that made it.
