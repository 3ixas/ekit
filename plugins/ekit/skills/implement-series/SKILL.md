---
name: implement-series
description: "Use when Elias requests Implement Series or asks to deliver an approved ticket graph sequentially or without specifying concurrency, one ticket at a time and one PR per ticket; use implement-parallel when concurrency is requested."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Implement Series

Deliver an identified, approved ticket graph one ticket at a time, with one PR each. Ordinary language selects this; a single-ticket or “next ticket” request doesn't. Dispatch no parallel implementers.

A deliberate request authorizes, for each ticket in the graph, task-branch work, PR creation and updates, necessary review replies, CI reruns, PR auto-merge and queue management, guarded merge unless Full Stop is requested, and the tracker updates that record completed tickets. Unrelated tracker changes, other than the lifecycle's complaints, deployment, production operations, valuable-data deletion, paid actions and unrelated services need separate authority. Higher-priority instructions and host approvals still apply.

In a Claude Project, the coordinator runs the series: it starts one thread per ticket, and the next only after the previous merge is verified. A thread asked to run the whole series there reports the order and each ticket's readiness for the coordinator, and implements only a ticket it was given. Anywhere else outside T3 Code, use the loop below.

## What counts as complete

- A ticket is ready only when all its blockers are verified complete. An open PR, queued merge, armed auto-merge or closed issue alone is not completion.
- A closed unmerged PR or unknown outcome is a blocker. If someone else merged the PR, verify that the merged revision satisfies the ticket and its post-merge steps.
- With Full Stop, hand off ready PRs unmerged and continue safe independent tickets. Their dependants stay blocked until a merge is verified, including on a later invocation.
- A `Check-in: blocking` ticket is complete only when Elias's go is recorded on it. Never close it yourself or count a merged PR as its completion. Put the built work to Elias when it becomes ready. Until he says go, start none of its dependants, and in a Claude Project the coordinator starts no thread for them; independent tickets carry on. A `Check-in: reminder` blocks nothing: tell Elias and carry on.

If a check-in shows the direction is wrong, ask Elias one question: how much of what's built still fits? If most does, cut new tickets with `to-tickets` and continue. If the core idea is wrong, stop the remaining tickets, write the lessons into the plan and decision records, keep the code on a branch as reference, and re-plan.

## The loop

1. **Read** the spec, all tickets, tracker configuration and repository instructions. Resolve the graph and its blocking edges from live tracker state, or local ticket files when configured, and record its boundary, order and outcomes. Never infer a larger graph from one ticket. Clarify an ambiguous graph or consequential dependency before acting.
2. **Select.** Refresh ticket and dependency state each time. Follow a stated order among ready tickets, otherwise a stable identifier order. Check existing PRs and merged changes first, to avoid duplicate work.
3. **Choose who implements it** by the Roles section precedence:
   - Elias asked for a role other than this thread's **and** to stay in this thread: stop and ask which one he wants.
   - In T3 Code, when this thread's role doesn't match: relay to a fresh thread on the selected role, as [T3 relay](references/t3-relay.md) describes. The exceptions are (a) Elias asked to stay in this thread, with no conflicting role; (b) this thread already owns the ticket through a role-table fallback or a Lead `Escalation:` handoff; (c) a relay launch for it, and any eligible fallback, already failed with confirmed `None found` and this thread kept ownership. In (b) and (c), select roles normally again on the next ticket.
   - Otherwise deliver it here.
4. **Deliver** from the freshly verified target branch, on a clean task branch or isolated worktree. Load the `implement` skill and follow its slice method, then the shared delivery lifecycle with the requested endpoint: verified merge by default, human merge for Full Stop. The lifecycle and `babysit-pr` own monitoring, feedback and every merge gate; never bypass a required approval or protection. Link the ticket with the configured closing mechanism. Reuse valid evidence for an existing PR.
5. **Wait for the merge,** when the endpoint is a verified merge. Keep one active owner until GitHub confirms the merge, a real blocker occurs or the active waiting budget ends. CI and review events may not include the merge, so even with auto-merge armed, keep the turn alive and read the PR state about every 30 seconds, with backoff and within rate limits, unless the host guarantees a merge wake. Yield for user input, and re-read the head, base, reviews and checks when relevant. A failed read is not a merge.
6. **After the merge,** verify the merged commit and required post-merge activation, update the tracker, and refresh the target branch and graph. If activation or completion evidence is blocked, start no dependants. In T3 Code, hand the next ready ticket to a fresh thread as [T3 relay](references/t3-relay.md) describes, unless Elias asked to keep the run in one thread.

**Blocked ticket:** preserve its branch, PR, evidence and exact resume point, and ask for what it needs. Carry on with ready tickets that can be safely isolated from it, and return when the blocker clears. Never duplicate its PR or watcher. Stop when the graph is complete or nothing can safely proceed.

## If the turn can't stay active

Arrange one temporary continuation for this run, only with a facility the host really has and the task permits. It needs:

- host-enforced serialization or an atomic ownership claim, so a wake can't race an active run or another wake; without that, create none;
- the graph or spec pointer, repository and PR, endpoint, last verified head and base, evidence and blocker;
- a fresh read of live state on waking, with the same ownership, merge gates, review-loop records and user-set deadlines. A per-turn waiting budget doesn't reset a run deadline, and Full Stop never gains merge authority.

Claim it exists only once the host confirms it. Remove it when the graph completes, the user cancels, a run deadline expires or a blocker needs the user. On cancellation, report any armed auto-merge or queue state, and act on it only within the cancellation and existing authority.

With no permitted facility, or if setup fails, report that the sequence has stopped and give the exact resume state; auto-merge can't resume it.

## Report

For each ticket: its verified merge and PR, or its waiting or blocked state, with evidence and next action, and whether auto-merge or a continuation is armed. Claim no background monitoring without a real host facility.
