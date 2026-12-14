# T3 relay

In T3 Code, when `implement-ticket` starts in a Lead thread, the Lead confirms the ticket is ready, selects the ticket's implementing role per the Roles section precedence, writes a relay handoff, launches a fresh worktree thread on that role to deliver it, and settles. The Lead thread does not implement the ticket.

## When it applies

Relay to a fresh implementing thread is the default when all of these hold:

- The host provides `t3_thread_launch` (T3 Code) and the current thread is running as the **Lead**.
- The selected role (per the Roles section precedence) is not the Lead, and Elias has not asked to keep the work in this thread ("stay in this thread", "no relay").
- The Lead is not resuming an Engineer's `Escalation:` handoff; an escalated ticket is delivered by the Lead thread that received it.
- The ticket is resolved from live tracker state, its scope and endpoint are established, and its readiness is verified: every blocker has a verified merge satisfying it (an open or queued PR, armed auto-merge or closed issue alone is not proof), no open product ambiguity blocks it, and existing PRs and branches have been checked to avoid duplicate work. If blocked, ambiguous or already delivered, report that here and do not launch a thread.

Under a Hub (the Lead's brief names one), do not relay, launch an `Escalation:` or `Quota:` thread, or settle: follow the shared instructions' rule for a Lead under a Hub, delegate the ticket to a fresh-context worker on the selected role in its own worktree (`delegate_task` with `isolation: "worktree"`), and keep the PR here through guarded merge. The brief's "stay in this thread" means this delegation, not implementing in the Lead thread.

When the current thread is already running as the ticket's selected implementing role (`Engineer` or `Lead`, including the launched successor or its role-table fallback for this ticket) and Elias did not ask for another role, when a Lead thread was explicitly asked for the Lead or to stay in-thread, or on hosts without `t3_thread_launch`, deliver the ticket directly in this thread. If this thread does not match the ticket's selected role (for example an explicit override to **Lead** or **Engineer** from another role's thread), do not silently implement on the wrong role: launch a fresh worktree thread on the selected role using the same relay contract when `t3_thread_launch` is available, or report the mismatch and ask before continuing.

A deliberate `implement-ticket` request in T3 is Elias's request for this successor thread. It authorizes writing the relay handoff, launching the worktree thread and settling the predecessor thread without separate approval. It grants the successor no authority beyond the original request.

## Relay handoff contract

A relay handoff is an ordinary `handoff` document saved to `~/.agents/handoffs/<project>/<YYYY-MM-DD-HHMM>-ticket-<ticket-slug>.md` whose first line is exactly `Relay: implement-ticket`. Include:

- the ticket reference/URL, title, spec/context pointers, target branch and selected endpoint (verified merge by default, Full Stop, or explicit local-only);
- the original request's authority, quoted briefly, and any user choices that shape delivery (deadlines, waiting budget, existing PR or branch when resuming);
- verified readiness evidence (blockers confirmed merged, existing PR check);
- the delivery role selected once by the Roles section precedence, used for both the handoff and the launch;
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
   - `modelSelection` and `runtimeMode`: as the owned `implement` skill's `references/t3-relay-launch.md` sets them.
3. On a confirmed launch, or on launch failure or a lost reply, follow that reference's confirmed-launch and launch-failure steps.

## Successor start

The successor's `pickup` reads the handoff from the path in its launch message. A relay handoff found only by searching the handoffs folder may be stale, so confirm it with Elias before acting on it.

1. Run the successor ownership check in the owned `implement` skill's `references/t3-relay-launch.md`.
2. Re-read live tracker, PR and branch state. If the ticket is still ready, deliver it directly with `implement-ticket` (without launching another thread) under the recorded endpoint and authority. If live state shows the ticket is now blocked, ambiguous or already delivered, report that instead of implementing. Stale handoff details never override live state.
