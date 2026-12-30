# Several tickets

For an identified, approved set of tickets, with one pull request each. Run them **in turn** unless Elias asks for them in parallel. A request for one ticket, or the next one, isn't a request for the set, and one ticket never implies a larger set.

A deliberate request authorizes, for each ticket in the set, everything `implement` authorizes for one, plus auto-merge and queue management for its pull request and the tracker updates that record completed tickets. Other tracker changes, apart from complaints, need separate authority, as does everything else `implement` lists. Full Stop leaves every pull request for Elias to merge.

**In a Claude Project, the coordinator runs the set.** It starts one thread per ticket: in turn, the next only after the previous merge is verified, or once the previous pull request is waiting for Elias and the next ticket doesn't depend on it; at once, one for each independent ticket, holding any that touch the same files or wait on another. Each merges once its gates pass, unless Elias said "full stop" or it's a merge that waits for his yes, as `full-send` lists. When they run at once, a thread never arms auto-merge: it updates from the target, repeats the affected checks and gate, and merges directly only if the target hasn't moved since; if it has, it repeats this. Then it confirms the merge commit's first parent is the target commit it tested on. If another merge slipped in between, it runs the full check on the merged target at once and reports any failure to Elias. A thread asked to run the whole set there reports the order, which tickets are independent and each one's readiness, and builds only a ticket it was given. Anywhere else, use the steps below.

## What counts as complete

- A ticket is complete on a verified merge that satisfies it, including its post-merge steps, even when someone else merged it. An open or queued pull request, armed auto-merge or a closed issue isn't enough. A pull request closed unmerged, or an unknown outcome, is a blocker.
- With Full Stop, hand over ready pull requests unmerged and carry on with safe independent tickets. Their dependants stay blocked until a merge is verified, including on a later run.
- A `Check-in: blocking` ticket is complete only when Elias's go is recorded on it. Never close it yourself or count a merged pull request as its completion. Put the built work to him when it's ready. Until he says go, start none of its dependants, and in a Claude Project the coordinator starts no thread for them; independent tickets carry on. A `Check-in: reminder` blocks nothing: tell him and carry on.
- **If a check-in shows the direction is wrong,** ask one question: how much of what's built still fits? If most does, cut new tickets with `to-tickets` and continue. If the core idea is wrong, stop the remaining tickets, write the lessons into the plan and decision records, keep the code on a branch as reference, and re-plan.

## In turn

1. **Read** the spec, all tickets, tracker configuration and repository instructions. Resolve the order and blocking links from live tracker state, or local ticket files when configured. Clarify an ambiguous set or a consequential dependency before acting.
2. **Select.** Refresh the state each time. Follow a stated order among ready tickets, otherwise a stable identifier order. Check existing pull requests and merged changes first, to avoid duplicate work.
3. **Choose who builds it** for each ticket afresh, as `implement` says. If Elias asked for another role **and** to stay in this thread, ask which one he wants. In T3 Code, relay a ticket whose role isn't this thread's, as [T3 relay](t3-relay.md) describes, unless he asked to stay here, this thread already owns the ticket through a fallback or an `Escalation:` handoff, or its launch failed with a confirmed `None found`.
4. **Deliver** it with `implement` from the freshly verified target branch, on a clean task branch or isolated worktree. Link the ticket with the configured closing mechanism, and reuse valid evidence for an existing pull request.
5. **Wait for the merge** when the endpoint is a verified merge. Keep one owner until GitHub confirms it, a real blocker occurs or the active waiting budget ends. Events may not include the merge, so even with auto-merge armed, read the pull request about every 30 seconds, with backoff and within rate limits, unless the host guarantees a merge wake. Yield for user input. A failed read isn't a merge.
6. **After the merge,** verify the commit and required post-merge activation, update the tracker, and refresh the target branch and the set. If activation or evidence is blocked, start no dependants. In T3 Code, relay the next ready ticket to a fresh thread, unless Elias asked to keep the run in one.

## At once

This thread is the coordinator. On the Mac, follow the shared instructions' limit on side-by-side work.

1. **Read the set** as above, then **separate the work.** Check ready tickets for shared contracts, files, generated assets, fixtures or changeable state. Run overlapping ones in turn, or agree a shared contract first; never settle a product decision by assumption.
2. **Give each independent ticket a fresh worker** with its own worktree, branch and base revision, the ticket and spec pointers, scope, endpoint and authority, the verification guide, and who owns which instances and data. Never share a writable checkout or instance. Set its role, reasoning and `runtimeMode` from the Roles section, never above your own mode. If isolation, delegation, role targeting or concurrency isn't available, run in turn or use the host's isolated worker, and report the limit.
3. **A failed launch or exhausted quota** follows the Roles section's Claude quota rule: hold the ticket when it says wait; otherwise retry that launch once on the role's fallback and report it. Other workers still try their own role's model first.
4. **Workers load `implement`** and return a reviewed local commit and evidence. They never merge. Set up missing verification guidance yourself, prevent competing guide changes, and inspect each worker's diff and proof instead of trusting a summary. Preserve other workers' changes and user data.
5. **An escalating worker** returns its handoff here and launches no thread. As the Lead, settle the decision or ask Elias, then continue the slice in the worker's preserved worktree, never a fresh one, which would lose uncommitted work. For a `quota` handoff, use a fresh child on the role's fallback in that worktree, as [escalation](escalation.md) describes. Pass every contributing model to `code-review`.
6. **Deliver each pull request** through the [delivery lifecycle](delivery-lifecycle.md), with one owner and watcher.
7. **Merge one at a time.** Before each merge, refresh the target and the pull request's head and base, integrate the latest target when needed, inspect the resulting diff, repeat affected proof and review after meaningful changes, and pass every current-head protection and approval gate. At most one may be armed for auto-merge or queued; confirm its merge, or disarm or remove it, before merging or admitting another. Never bypass protections or merge on stale evidence. Afterwards verify the commit, post-merge steps and tracker, reassess the rest, and refresh the set before starting unblocked tickets.

With Full Stop, turn off auto-merge and remove queue entries as the lifecycle requires, and start no dependant on an unmerged pull request. When only merge-blocked work remains, report it and resume after Elias merges.

## When something blocks, or the turn must end

- **Blocked ticket:** keep its branch, pull request, evidence and exact resume point, and ask for what it needs. Carry on with ready tickets that can be safely isolated from it. Never duplicate its pull request or watcher. Stop when the set is complete or nothing can safely proceed.
- **Continuing later:** arrange one temporary continuation, only with a facility the host really has and the task permits. It needs host-enforced serialization or an atomic ownership claim, so a wake can't race an active run; the pointers, endpoint, last verified head and base, evidence and blocker; and a fresh read of live state on waking, under the same gates, review record and deadlines. A per-turn waiting budget doesn't reset a run deadline, and Full Stop never gains merge authority. Claim it exists only once the host confirms it. Remove it when the set completes, Elias cancels, a deadline expires or a blocker needs him. On cancellation, report any armed auto-merge or queue state, and act on it only within the cancellation and existing authority.
- **With no such facility,** say the run has stopped and give the exact resume state. Auto-merge can't resume it. Claim no background monitoring.

## Report

For each ticket: its pull request and verified merge, or its waiting or blocked state with the next action, and whether auto-merge or a continuation is armed.
