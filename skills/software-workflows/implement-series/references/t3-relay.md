# T3 relay

In T3 Code, each ticket runs in its own thread on the role selected by the Roles section precedence. When `implement-series` starts in a Lead thread (or a thread whose role does not match the first ready ticket) without a matching override or "stay in this thread", it relays the first ticket before implementing. After a ticket's merge is verified, the thread that delivered it writes a relay handoff, launches a fresh thread on the next ticket's role to pick it up, and stops. The new thread continues the same run from step 2. This keeps every ticket in a clean context and makes the thread list a record of the run.

## When it applies

Relay is the default when all of these hold:

- This thread runs in T3 Code, which means `delegate_task` is in its tool list (a Claude app or terminal thread can also see `t3_thread_launch`, through the T3 Code connector, and that doesn't count). Other hosts don't relay.
- Elias has not asked to keep the run in one thread ("stay in this thread", "no relay").
- Either (a) this is the initial ready ticket in a thread whose role does not match the ticket's selected role (or a successor whose live-selected ticket requires a different role), or (b) the current ticket's merge is verified, its post-merge activation is complete, its tracker state is reconciled, and the graph and target branch are refreshed.
- At least one ticket is now ready. When the graph is complete, give the final run report here instead. When the remaining tickets are all blocked, report the blocker and resume state as “Blocked ticket” describes; do not launch a thread just to wait.

With Full Stop, nothing merges, so no post-merge relay fires; an initial role-selection relay from a Lead thread still applies so the first ticket runs on its selected role.

A deliberate Implement Series request in T3 is Elias's request for these new threads. It authorizes every relay in that run, including writing each relay handoff, launching each successor thread and settling the predecessor, without separate approval per relay. It grants the successor no authority beyond the original request.

## Relay handoff contract

A relay handoff is an ordinary `handoff` document whose first line is exactly `Relay: implement-series`. Name it `<YYYY-MM-DD-HHMM>-series-<graph-slug>-<ticket>.md` and include:

- the spec, graph and tracker pointers, the target branch and the endpoint;
- the original request's authority, quoted briefly, and any user choices that shape the run (stated order, deadlines, waiting budget);
- the run id: the first thread's start time as `YYYYMMDDHHMM`, set once and carried unchanged by every relay;
- the run ledger: one row per completed ticket with its PR, verified merge commit and thread link, carried forward from the previous relay handoff plus this ticket;
- the run's role policy (the Roles section's per-ticket precedence by default, or an explicit run-wide override such as Lead or Engineer) and any fallback in use;
- the proposed next ticket, and any blocked tickets with their exact resume points;
- this thread's `threadId` and link as the predecessor;
- "Learned this run": repository facts the next thread would otherwise rediscover, such as a known flaky check, a slow test command or a sync quirk. Keep it short; link artifacts rather than copying them.

## Relay steps

1. Release this thread's hold on the run: detach its watchers on the merged PR (`unwatch_pull_request` when watched), and remove any scheduled continuation or wake for this run, verifying the removal. Record in the handoff any graph PR still armed for auto-merge or queued.
2. Write the relay handoff.
3. Launch the successor with `t3_thread_launch` in the same project and environment:
   - `title`: `Series: <graph> · <ticket>`;
   - `message`: ask it to use the `pickup` skill on the relay handoff's absolute path and continue Implement Series;
   - `workspaceStrategy`: `worktree` from the freshly fetched target (`origin/<target>` with `startFromOrigin: true`), on a new branch named for the ticket;
   - `clientRequestId`: `series-<graph-slug>-<run-id>-r<n>`, where `n` is the sequential relay count in this run (0 for an initial role relay, incrementing on each relay transition). It identifies this relay transition, not a ticket, so a successor that switches tickets never blocks a later relay; reuse it unchanged on any retry so a lost reply never creates a second thread;
   - `modelSelection` and `runtimeMode`: as the owned `implement` skill's `references/t3-relay-launch.md` sets them for the proposed ticket's role.
4. On a confirmed launch, or on launch failure or a lost reply, follow that reference's confirmed-launch and launch-failure steps. A thread that keeps a ticket after a failed launch re-evaluates roles normally on the next ticket.

## Escalation

An Engineer that escalates its ticket (as the `implement` skill describes) hands run ownership to the Lead thread it launches. That Lead thread keeps ownership of the escalated ticket and delivers it here (without relaying it back out), then relays as above, carrying the run's role policy unchanged, so the next ticket starts on its selected implementing role per the Roles section precedence again. Record the escalation in the ledger row's thread column.

## Successor start

The successor's `pickup` reads the handoff from the path in its launch message. A relay handoff found only by searching the handoffs folder may be stale, so confirm it with Elias before acting on it.

1. Run the successor ownership check in the owned `implement` skill's `references/t3-relay-launch.md`, treating the whole run as owned elsewhere when it fails.
2. Re-read live tracker, PR and branch state and continue at step 2 of Implement Series without asking for confirmation. Prefer the proposed ticket when it is still ready (keeping ownership here if this thread was launched as that ticket's role-table fallback). If live state selects a different ticket, re-evaluate its implementing role per the Roles section precedence: if it still matches this thread's role, rename the thread (`t3_thread_update`) and the still-unpushed branch to match before starting work; if it requires a different role (for example a `Role: Lead` ticket in an Engineer thread), relay it to a fresh thread on that role instead of implementing on the wrong role. Stale handoff details never override live state.

## Final report

The thread that finds the graph complete reports the whole run from the ledger plus its own ticket: each ticket's PR, merge commit and thread, any ticket left blocked, and whether any auto-merge or continuation remains armed.
