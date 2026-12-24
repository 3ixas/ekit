---
name: to-tickets
description: Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker (edges as text in one file per ticket locally, or native blocking links on a real tracker).
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# To Tickets

Break a plan, spec, or conversation into a set of **tickets**: tracer-bullet vertical slices, each declaring the tickets that **block** it.

Read the repository's current tracker configuration and project instructions. If tracker details are unavailable, keep the artifact as a local draft and report what is missing.

## Process

### 1. Read

Read the plan or spec in full, with its comments, and the code, glossary and decision records in the area. Write tickets in the glossary's words.

### 2. Draft vertical slices

Each ticket cuts a narrow but complete path through every layer, can be shown or checked by itself, and fits one fresh context window. Put any clean-up that makes the change easier first.

Give each ticket its **blocking edges**: the other tickets that must complete before it can start. A ticket with no blockers can start immediately.

**Explanation pages.** When the plan or spec has an agreed explanation page, link it from every ticket that builds what it shows, naming the binding parts that ticket must match. The page is the build's reference for those parts only; rough parts are never the target.

Assign role and review tags only when a ticket needs more than the default bounded path in the Roles section of the shared instructions:

- Bounded tickets default to the **Engineer** and omit a role tag, including frontend and UI implementation. Tag `Role: Lead` when a ticket is the complex work the Roles section gives the Lead from the start.
- Default review is **Reviewer** and omits a review tag. Tag `Review: hard` when a ticket touches security or who may see or do what, payments, core architecture or migrations (the Roles section's hard review list), including on a `Role: Lead` ticket; `code-review` runs it as a hard review.

**Check-ins.** Where Elias should see the built work before more is built on it, cut a check-in ticket: what to look at and the question it answers. Apply the consequential test from the shared instructions to the work before it. If that work passes, tag `Check-in: blocking` and make it block only the tickets that build on that direction; independent tickets don't depend on it. Otherwise tag `Check-in: reminder` with no blocking edges. A check-in has no PR and no `ready-for-agent` label: no agent implements it. It is complete only when Elias's go is recorded on it.

**Wide refactors are the exception.** When one mechanical change would break callers across the codebase, sequence it as expand, migrate, contract: add the new form beside the old, move the callers in batches that each keep CI green, then delete the old form. When a batch can't stay green alone, use a shared integration branch that ends in an integrate-and-verify ticket.

### 3. Check with the user

Present the proposed breakdown as a numbered list. For each ticket, show:

- **Title**: short descriptive name
- **Blocked by**: which other tickets (if any) must complete first
- **Role / Review / Check-in** (only when non-default): `Role: Lead`, `Review: hard`, or `Check-in: blocking` / `Check-in: reminder`
- **What it delivers**: the end-to-end behaviour this ticket makes work

Ask whether the sizes and blocking edges look right. Iterate until Elias approves the breakdown, unless Elias said to go ahead without it.

### 4. Publish the tickets to the configured tracker

Publish the approved tickets. **How** depends on the repository tracker configuration; the tickets are the same either way, only the shape of the blocking edges changes. Use the most efficient supported tracker capability available on this host, preferring `gh`/`gh api` for structured GitHub state.

- **Local files** → write one file per ticket under `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order (blockers first). Each file's "Blocked by" lists the numbers/titles it depends on. Use the per-ticket file template below: one ticket per file, never a single combined file.
- **A real issue tracker (GitHub, Linear, …)** → publish one issue per ticket in dependency order (blockers first) so each ticket's blocking edges can reference real identifiers. Use the platform's native blocking relationship where available, omitting the body's `Blocked by` section; otherwise use that section to list blocking issues. When the source is an existing issue, make each ticket its native sub-issue where supported; otherwise link the parent in the body. Apply the `ready-for-agent` triage label to every ticket except a check-in, unless instructed otherwise; those tickets are agent-grabbable by construction.

Do not close or edit a parent issue or its existing fields. An authorized native sub-issue relationship is the only parent relationship change made here.

<local-ticket-template>

# <NN>: <Ticket title>

**What to build:** the end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

**Blocked by:** the numbers/titles of the tickets that gate this one, or "None (can start immediately)".

**Explanation page:** omit when none; otherwise link the agreed page and name the binding parts this ticket must match.

**Role:** omit for the default Engineer; set `Lead` for the complex work the Roles section gives the Lead.

**Review:** omit for default Reviewer; set `hard` for an area the Roles section lists for a hard review.

**Check-in:** omit for ordinary tickets; set `blocking` or `reminder` for a check-in.

**Status:** ready-for-agent (omit for a check-in)

- [ ] Acceptance criterion 1
- [ ] Acceptance criterion 2

</local-ticket-template>

<issue-template>

## Parent

Include only when the source was an existing issue and the tracker lacks native sub-issues; link the parent issue.

## Routing

Include only when non-default: `Role: Lead` and/or `Review: hard` on an implementation ticket, or `Check-in: blocking` / `Check-in: reminder` on a check-in.

## What to build

The end-to-end behaviour this ticket makes work, from the user's perspective, not layer-by-layer implementation.

## Explanation page

Include only when an agreed page shows this ticket's work: link it and name the binding parts this ticket must match.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Blocked by

Include this section only when the tracker lacks native blocking relationships. List each blocking ticket, or "None (can start immediately)".

</issue-template>

In either form, avoid specific file paths or code snippets: they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it and note briefly that it came from a prototype.


## Host note

Use the most efficient supported GitHub or issue-tracker capability available in the current host. Prefer `gh`/`gh api` for structured GitHub state, but use another supported capability when it is materially better or the CLI is unavailable. Keep drafts local when external mutation is not authorized or cannot be completed. For the exact `gh` commands and host-context authentication, read [GitHub CLI](references/github-cli.md).
