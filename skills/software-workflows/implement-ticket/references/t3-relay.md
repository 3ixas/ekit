# T3 relay

In T3 Code, when `implement-ticket` starts in a Lead thread, the Lead confirms the ticket is ready, checks repository privacy eligibility and selects the ticket's implementing role per the Roles section precedence (explicit user override → Senior Engineer when Workhorse is ineligible for NDA/client/secret-heavy repos → ticket `Role:` tag → default **Workhorse**), writes a relay handoff, launches a fresh worktree thread on that role to deliver it, and settles. The Lead thread does not implement the ticket.

## When it applies

Relay to a fresh implementing thread is the default when all of these hold:

- The host provides `t3_thread_launch` (T3 Code) and the current thread is running as the **Lead**.
- Elias has not explicitly asked for the Lead (per the Roles section of the shared instructions) and has not asked to keep the work in this thread ("stay in this thread", "no relay").
- The Lead is not resuming a Workhorse or Senior Engineer's `Escalation:` handoff; an escalated ticket is delivered by the Lead thread that received it.
- The ticket is resolved from live tracker state, its scope and endpoint are established, and its readiness is verified: every blocker has a verified merge satisfying it (an open or queued PR, armed auto-merge or closed issue alone is not proof), no open product ambiguity blocks it, and existing PRs and branches have been checked to avoid duplicate work. If blocked, ambiguous or already delivered, report that here and do not launch a thread.

When the current thread is privacy-eligible for the repository and is already running as the ticket's selected implementing role (`Workhorse` or `Senior Engineer`, including the launched successor or its role-table fallback for this ticket) and Elias did not ask for another role, when a Lead thread was explicitly asked for the Lead or to stay in-thread, or on hosts without `t3_thread_launch` (still refusing Workhorse in a privacy-ineligible repository), deliver the ticket directly in this thread. If this thread does not match the ticket's selected role (including a Workhorse thread in a privacy-ineligible repository, or an explicit override to **Lead** or **Senior Engineer** from another role's thread), do not silently implement on the wrong role: launch a fresh worktree thread on the selected role using the same relay contract when `t3_thread_launch` is available, or report the mismatch/exclusion and ask before continuing.

A deliberate `implement-ticket` request in T3 is Elias's request for this successor thread. It authorizes writing the relay handoff, launching the worktree thread and settling the predecessor thread without separate approval. It grants the successor no authority beyond the original request.

## Relay handoff contract

A relay handoff is an ordinary `handoff` document saved to `~/.agents/handoffs/<project>/<YYYY-MM-DD-HHMM>-ticket-<ticket-slug>.md` whose first line is exactly `Relay: implement-ticket`. Include:

- the ticket reference/URL, title, spec/context pointers, target branch and selected endpoint (verified merge by default, Full Stop, or explicit local-only);
- the original request's authority, quoted briefly, and any user choices that shape delivery (deadlines, waiting budget, existing PR or branch when resuming);
- verified readiness evidence (blockers confirmed merged, existing PR check);
- the delivery role (`Workhorse`, `Senior Engineer`, or `Lead` when redirecting an explicit Lead request from a non-Lead thread);
- this thread's `threadId` and link as the predecessor;
- short repository notes the successor would otherwise rediscover (link artifacts rather than copying them);
- "Suggested skills": `pickup`, `implement-ticket`, `implement`, `code-review`, `pr`, `verify`.

## Relay steps

1. Write the relay handoff.
2. Launch the successor thread with `t3_thread_launch` in the same project and environment:
   - `title`: `Ticket: <ticket>` (ticket identifier and short title);
   - `message`: ask it to use the `pickup` skill on the relay handoff's absolute path and deliver the ticket with `implement-ticket`;
   - `workspaceStrategy`: for a fresh ticket, `worktree` from the freshly fetched target (`origin/<target>` with `startFromOrigin: true`) on a new branch named for the ticket. When resuming an existing unmerged ticket branch, pass that branch ref (`startFromOrigin: false`, or its pushed remote ref) only if no other checkout holds unpushed local work on it; if unpushed local edits exist elsewhere, stay in that checkout or report it instead of stranding them;
   - `clientRequestId`: `ticket-<ticket-slug>-<YYYYMMDDHHMM>`, set once for this handoff and reused unchanged on any retry of the same launch so a lost reply never creates a second thread;
   - `modelSelection` and `runtimeMode`: the delivery role selected by the Roles section precedence (`Workhorse` at `high` by default when the repository is eligible, `Senior Engineer` at `high` when requested, tagged, or required by privacy eligibility, or `Lead` at `medium` when redirecting an explicit Lead request), using the role table's instance, model, reasoning option and `runtimeMode` (never above the launching thread's own mode). Inherit the interaction mode.
3. On a confirmed launch, this thread takes no further implementation action on the ticket. End with the successor thread's link, then the handoff path and resume command as the `handoff` skill requires, and settle this thread (`t3_thread_organize`, `action: "settle"`, no `threadId`).
4. On launch failure or lost reply:
   - For a transient error or lost reply (not exhausted quota), retry once with the **same** `clientRequestId`.
   - If that retry still fails, or the target provider reports exhausted quota, search for a thread with the successor's title created after the handoff (`t3_thread_search` or `t3_thread_list`):
     - **Found:** treat it as the successor and finish step 3.
     - **Unknown** (the search failed): stop with the exact resume state rather than launching a fallback or risking two owners.
     - **None found:** when launching a Workhorse or Senior Engineer, try that role's fallback from the role table once—appending `-fallback` to `clientRequestId` and noting the fallback in the launch message and report (never modifying the written handoff). If that fallback launch errors or its reply is lost, apply one same-key retry and the same title search above.
   - Only when launching (including fallback when applicable) still fails and the title search confirms **None found**: keep ownership here, report the failed launch, do not settle this thread, and — **only when this thread is privacy-eligible for the repository** and the request was not an explicit role override from a different role's thread — deliver the ticket directly in this thread (leaving the unused handoff as a record). If this thread is a Workhorse thread in a privacy-ineligible repository, or if the request was an explicit role override from a different role's thread, report the failed launch (and privacy exclusion if applicable) and stop rather than implementing on an ineligible or wrong role.

## Successor start

Before reading private handoff contents or querying private tracker, PR, or branch state in a **Workhorse** thread, verify repository privacy eligibility from the Roles section: an ineligible Workhorse thread stops immediately and reports the privacy exclusion rather than reading private state.

The successor's `pickup` reads the handoff from the path in its launch message. A relay handoff found only by searching the handoffs folder may be stale, so confirm it with Elias before acting on it.

1. Wait for the predecessor thread to finish its turn (`t3_thread_wait` on its `threadId`, bounded to a few minutes). The predecessor normally ends its turn just after launching, so a running predecessor at first read is expected, not a conflict.
2. Treat the ticket as owned elsewhere, stop and report both threads only when the predecessor is still working after the wait without having settled, or another thread is already working this ticket.
3. Re-read live tracker, PR and branch state. If the ticket is still ready, deliver it directly with `implement-ticket` (without launching another thread) under the recorded endpoint and authority. If live state shows the ticket is now blocked, ambiguous or already delivered, report that instead of implementing. Stale handoff details never override live state.
