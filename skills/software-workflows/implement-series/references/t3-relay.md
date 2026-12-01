# T3 relay

In T3 Code, each ticket runs in its own thread on the role selected by the Roles section precedence (explicit user override → repository privacy eligibility, routing NDA/client/secret-heavy repos to **Senior Engineer** instead of Workhorse → ticket `Role:` tag → default **Workhorse**). When `implement-series` starts in a Lead thread (or a thread whose role does not match the first ready ticket) without a matching override or "stay in this thread", it relays the first ticket before implementing. After a ticket's merge is verified, the thread that delivered it writes a relay handoff, launches a fresh thread on the next ticket's role to pick it up, and stops. The new thread continues the same run from step 2. This keeps every ticket in a clean context and makes the thread list a record of the run.

## When it applies

Relay is the default when all of these hold:

- The host provides `t3_thread_launch` (T3 Code). Other hosts keep the in-thread loop unchanged.
- Elias has not asked to keep the run in one thread ("stay in this thread", "no relay").
- Either (a) this is the initial ready ticket in a thread whose role does not match the ticket's selected role (or a successor whose live-selected ticket requires a different role), or (b) the current ticket's merge is verified, its post-merge activation is complete, its tracker state is reconciled, and the graph and target branch are refreshed.
- At least one ticket is now ready. When the graph is complete, give the final run report here instead. When the remaining tickets are all blocked, report the blocker and resume state as step 5 describes; do not launch a thread just to wait.

With Full Stop, nothing merges, so no post-merge relay fires; an initial role-selection relay from a Lead thread still applies so the first ticket runs on its selected role.

A deliberate Implement Series request in T3 is Elias's request for these new threads. It authorizes every relay in that run, including writing each relay handoff, launching each successor thread and settling the predecessor, without separate approval per relay. It grants the successor no authority beyond the original request.

## Relay handoff contract

A relay handoff is an ordinary `handoff` document whose first line is exactly `Relay: implement-series`. Name it `<YYYY-MM-DD-HHMM>-series-<graph-slug>-<ticket>.md` and include:

- the spec, graph and tracker pointers, the target branch and the endpoint;
- the original request's authority, quoted briefly, and any user choices that shape the run (stated order, deadlines, waiting budget);
- the run id: the first thread's start time as `YYYYMMDDHHMM`, set once and carried unchanged by every relay;
- the run ledger: one row per completed ticket with its PR, verified merge commit and thread link, carried forward from the previous relay handoff plus this ticket;
- the run's role policy (per-ticket precedence by default — explicit user override → repository privacy eligibility → ticket `Role:` tag → Workhorse — or an explicit run-wide override such as Lead or Senior Engineer) and any fallback in use;
- the proposed next ticket, and any blocked tickets with their exact resume points;
- this thread's `threadId` and link as the predecessor;
- "Learned this run": repository facts the next thread would otherwise rediscover, such as a known flaky check, a slow test command or a sync quirk. Keep it short; link artifacts rather than copying them.

## Relay steps

1. Release this thread's hold on the run: detach its watchers on the merged PR (`unwatch_pull_request` when watched), and remove any step 6 scheduled continuation or wake for this run, verifying the removal. Record in the handoff any graph PR still armed for auto-merge or queued.
2. Write the relay handoff.
3. Launch the successor with `t3_thread_launch` in the same project and environment:
   - `title`: `Series: <graph> · <ticket>`;
   - `message`: ask it to use the `pickup` skill on the relay handoff's absolute path and continue Implement Series;
   - `workspaceStrategy`: `worktree` from the freshly fetched target (`origin/<target>` with `startFromOrigin: true`), on a new branch named for the ticket;
   - `clientRequestId`: `series-<graph-slug>-<run-id>-r<n>`, where `n` is the sequential relay count in this run (0 for an initial role relay, incrementing on each relay transition). It identifies this relay transition, not a ticket, so a successor that switches tickets never blocks a later relay; reuse it unchanged on any retry so a lost reply never creates a second thread;
   - `modelSelection` and `runtimeMode`: the proposed ticket's role, selected by the Roles section precedence (explicit user override for the run or ticket subject to privacy eligibility → repository privacy eligibility, routing NDA/client/secret-heavy repos to Senior Engineer → ticket `Role:` tag → default Workhorse), using the role table's instance, model, reasoning option and `runtimeMode` (never above the launching thread's own mode). Inherit the interaction mode.
4. On a confirmed launch, this thread takes no further action on the run. End with the successor's link, then the handoff path and resume command as the `handoff` skill requires, and settle this thread (`t3_thread_organize`, `action: "settle"`, no `threadId`).
5. On launch failure or lost reply:
   - For a transient error or lost reply (not exhausted quota), retry once with the **same** `clientRequestId`.
   - If that retry still fails, or the target provider reports exhausted quota, search for a thread with the successor's title created after the handoff (`t3_thread_search` or `t3_thread_list`):
     - **Found:** treat it as the successor and finish step 4.
     - **Unknown** (the search failed): stop with the exact resume state rather than launching a fallback or risking two owners.
     - **None found:** when launching a Workhorse or Senior Engineer, try that role's fallback from the role table once — appending `-fallback` to `clientRequestId` and noting the fallback in the launch message and report (never modifying the written handoff). If that fallback launch errors or its reply is lost, apply one same-key retry and the same title search above.
   - Only when launching (including fallback when applicable) still fails and the title search confirms **None found**: keep ownership of this ticket here (do not re-trigger relay for the same ticket), report the failed launch, do not settle this thread, and — provided this thread is privacy-eligible for the repository and the request was not a conflicting explicit role override — deliver this ticket directly in this thread (re-evaluating roles normally on the next ticket; the unused handoff stays as a record). If this thread is an ineligible Workhorse thread, or the request was an explicit override to a different role, stop and report the failure instead of implementing on an ineligible or wrong role.

## Escalation

A Workhorse or Senior Engineer that escalates its ticket (as the `implement` skill describes) hands run ownership to the Lead thread it launches. That Lead thread keeps ownership of the escalated ticket and delivers it here (without relaying it back out), then relays as above, carrying the run's role policy unchanged, so the next ticket starts on its selected implementing role per the Roles section precedence again. Record the escalation in the ledger row's thread column.

## Successor start

Before reading private handoff contents or querying private tracker, PR, or branch state in a **Workhorse** thread, verify repository privacy eligibility from the Roles section: an ineligible Workhorse thread stops immediately and reports the privacy exclusion rather than reading private state.

The successor's `pickup` reads the handoff from the path in its launch message. A relay handoff found only by searching the handoffs folder may be stale, so confirm it with Elias before acting on it.

1. Wait for the predecessor to finish its turn (`t3_thread_wait` on its `threadId`, bounded to a few minutes). The predecessor normally ends its turn just after launching, so a running predecessor at first read is expected, not a conflict.
2. Treat the run as owned elsewhere, stop and report both threads only when the predecessor is still working after the wait without having settled, or another thread is already working the same ticket for this run.
3. Re-read live tracker, PR and branch state and continue at step 2 of Implement Series without asking for confirmation. Prefer the proposed ticket when it is still ready (keeping ownership here if this thread was launched as that ticket's role-table fallback, provided it is privacy-eligible for the repository). If live state selects a different ticket, re-evaluate its implementing role per the Roles section precedence: if it still matches this thread's eligible role, rename the thread (`t3_thread_update`) and the still-unpushed branch to match before starting work; if it requires a different role (for example a `Role: Senior Engineer` ticket in a Workhorse thread), relay it to a fresh thread on that role instead of implementing on the wrong role. Stale handoff details never override live state.

## Final report

The thread that finds the graph complete reports the whole run from the ledger plus its own ticket: each ticket's PR, merge commit and thread, any ticket left blocked, and whether any auto-merge or continuation remains armed.
