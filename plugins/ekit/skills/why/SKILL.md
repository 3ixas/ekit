---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Discovers available MCPs and queries each evidence category (source control, issue tracker, long-form docs, real-time chat, infrastructure observability, error tracking, product analytics warehouse) in parallel, then returns a cited read on decisions and tradeoffs. Use how for runtime behavior."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Why

Find out why code is the way it is: the problem that led to it, the choices that were turned down and the limits it had to fit. `how` covers what the code does.

Every answer:

1. searches **all seven kinds of evidence** below, or says why one wasn't searched;
2. cites every claim about intent, and keeps what the record says apart from what you infer;
3. names what nobody wrote down. An honest gap beats a likely story;
4. uses the output format below, wherever the answer is written, including a file.

## Who investigates

Investigation runs on the **Lead** at `high`, as the Roles section of the shared instructions sets out. In a Lead thread, coordinate the steps here with native subagents on this thread's model. Elsewhere, build the code anchor here, then run each investigator and the synthesizer as a fresh Lead child at `high` (in T3, `delegate_task`). An investigator whose tool only this thread can reach runs here instead; note in Sources Consulted where each ran. If no child can start, run the steps here on this thread's model and say so.

## 1. Anchor the question in code

If the target is vague, take your best guess from the conversation, say so in a line and carry on.

Record the files and lines, the symbols, the commits that touched them (through renames), and the PR numbers and ticket IDs those mention. Read the substantive PRs in full with `gh`, comments and reviews included. Every investigator gets this anchor.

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

Start one investigator for each kind that has a tool, all in one message. One investigator never covers two kinds. Each gets:

- [the investigator prompt](references/investigator-prompt.md);
- the one matching [source playbook](references/source-playbook.md), adapted to the tool you have;
- [incident history](references/sources/incident-postmortem.md) as well, when the code looks defensive: null checks, retries, timeouts, rate limits, feature flags, egress guards;
- the code anchor and the user's question.

They keep their MCP access and write nothing. Don't use a read-only mode that removes MCP tools.

**Skip a kind only for a written reason:** no tool here reaches it, which is a gap, or it can't possibly apply, such as error tracking for a build script. "Probably nothing there" isn't a reason: search, and report the empty result. An unreachable repository, missing command or failed sign-in is a gap too, not a search. An empty result shows only that those queries found nothing.

You may answer alone when one commit is the whole story, its PR gives the full answer and the other searches would add nothing. Say so. This is rare.

## 3. Bring it together

Start one synthesizer, with MCP access and no edits. It gets [the synthesizer prompt](references/synthesizer-prompt.md), [how to state confidence](references/epistemics.md), every finding, the empty and skipped kinds with reasons, the anchor and the question.

## 4. Check and present

Open the source behind each claim the answer rests on, and confirm that it says so. Existing isn't enough. That includes tickets, documents and chats only this thread can reach. Correct or drop what doesn't hold, and say so. Then present it. You may edit for clarity, but **never strengthen its confidence**.

## Output format

- **The Question.**
- **The Code in Question.** Files, lines and symbols, in a line or two.
- **What We Found.** Only claims that someone wrote down or that several sources point to, each marked `[Direct]` or `[Supported]` and cited: commit, PR, ticket, URL or `file:line`.
- **What We Can Reasonably Infer.** Hedged, with the reasoning shown. Leave it out when there's nothing.
- **Competing Hypotheses.** Evidence for and against each. Leave it out when the answer is clear.
- **What We Don't Know.** Each open question, and what was searched for it.
- **Sources Consulted.** One line for each of the seven kinds: `- <Source>: <what was searched>. <what was found, "no relevant results", or "skipped" and the reason>.`
- **Confidence Summary.** One or two sentences.

When the question comes before a change to this code, finish with what to **Preserve**, **Change** and **Avoid**, and the **Risk** of each.

## Easy to get wrong

- Code isn't evidence of its own intent. "It checks for null to handle null" is what it does, not why.
- The user's own guess is one hypothesis. Check it like any other.
- The latest commit may only have moved the code. Trace each part of the current shape to the change that made it.
- When two sources disagree, show both.
