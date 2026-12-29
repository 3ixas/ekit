---
name: to-tickets
description: "Break a plan or spec into tickets with their blocking links."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# To Tickets

Break a plan, spec or conversation into **tickets**: tracer-bullet vertical slices, each naming the tickets that **block** it.

## 1. Read

Read the plan or spec in full, with its comments, the project instructions, the tracker's configuration, and the code, glossary and decision records in the area. Write tickets in the glossary's words.

## 2. Draft vertical slices

Each ticket cuts a narrow but complete path through every layer, can be shown or checked by itself, and fits one fresh context window. Put any clean-up that makes the change easier first. A ticket's **blocking edges** are the tickets that must complete before it can start; one with none can start immediately.

**Explanation pages.** When the plan or spec has an agreed explanation page, link it from every ticket that builds what it shows, naming the binding parts that ticket must match. Rough parts are never the target.

**Tags,** only when a ticket needs more than the default in the Roles section of the shared instructions:

- `Role: Lead` for the complex work that section gives the Lead from the start. Otherwise the ticket is the **Engineer**'s, frontend included, and has no role tag.
- `Review: hard` for security or who may see or do what, payments, core architecture or migrations (that section's hard review list), including on a `Role: Lead` ticket. Otherwise the default **Reviewer** needs no tag.

**Check-ins.** Where Elias should see the built work before more is built on it, cut a check-in ticket: what to look at and the question it answers. Apply the shared instructions' consequential test to the work before it.

- If it passes, tag `Check-in: blocking` and make it block only the tickets that build on that direction.
- Otherwise tag `Check-in: reminder`, with no blocking edges.

No agent implements a check-in, so it has no PR and no `ready-for-agent` label. It is complete only when Elias's go is recorded on it.

**Wide refactors.** When one mechanical change would break callers across the codebase, sequence it as expand, migrate, contract: add the new form beside the old, move the callers in batches that each keep CI green, then delete the old form. When a batch can't stay green alone, use a shared integration branch that ends in an integrate-and-verify ticket.

## 3. Check with Elias

Show a numbered list. For each ticket: its title, what blocks it, any tags, and the end-to-end behaviour it delivers. Ask whether the sizes and blocking edges look right, and iterate until Elias approves, unless Elias said to go ahead without it.

## 4. Publish

Publish the approved tickets in dependency order, blockers first. Keep them as local drafts, and report what's missing, when the tracker's details are unavailable or writing to it isn't authorized or fails.

- **GitHub, Linear or another tracker:** one issue per ticket, using native blocking links where they exist. When the source is an existing issue, make each ticket its native sub-issue where supported. Label every ticket `ready-for-agent` except check-ins, unless told otherwise. Prefer `gh`/`gh api` for GitHub, by [GitHub CLI](references/github-cli.md); use another supported capability when it's materially better or the CLI is unavailable.
- **Local files:** one file per ticket, never a combined one, at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`.

Never close or edit a parent issue or its fields. An authorized native sub-issue link is the only change made to it.

### Ticket body

In an issue, each field is a `##` section. In a local file, start with `# <NN>: <Ticket title>`, write each field as `**Field:** text`, give each tag its own field (`**Role:**`, `**Review:**` or `**Check-in:**`), and add `**Status:** ready-for-agent` except on a check-in.

| Field | Include | Content |
|---|---|---|
| Parent | Issues only, when the source was an issue and there are no native sub-issues | A link to the parent |
| Routing | Only when a tag applies | `Role: Lead`, `Review: hard`, `Check-in: blocking` or `Check-in: reminder` |
| What to build | Always | The end-to-end behaviour from the user's perspective, not a list of layers |
| Explanation page | Only when an agreed page shows this work | The link, and the binding parts to match |
| Acceptance criteria | Always | `- [ ]` items |
| Blocked by | Always in a local file; in an issue, only without native blocking links | Each blocking ticket's number and title, or "None (can start immediately)" |

Leave out file paths and code snippets, which go stale fast. The exception is a snippet from a prototype that states a decision more precisely than prose can, such as a state machine, schema or type; say that it came from a prototype.

Role: this skill's phases call for the Lead. If this thread runs another role's model, name the role once and offer to switch; switch only on Elias's yes.
