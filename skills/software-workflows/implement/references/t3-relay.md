# T3 relay

In T3 Code, a ticket runs in a thread on its own role. A thread that isn't on that role hands the ticket to a fresh one and stops. When a set runs in turn, the thread that delivered a ticket also hands the next one on, so each starts with a clean context.

## When it applies

Relay when all of these hold; otherwise deliver here.

- This thread runs in T3 Code, which means `delegate_task` is in its tool list. A Claude app or terminal thread can also see `t3_thread_launch` through the T3 Code connector, and that doesn't count.
- Either the ticket's role, by the Roles section precedence, isn't this thread's, or this is a run in turn whose current ticket is verified merged, with its post-merge activation done, tracker updated, and set and target branch refreshed.
- Elias hasn't asked to stay in this thread ("no relay"). If he asked for that and for a different role, ask which he wants.
- This thread doesn't already own the ticket through a role-table fallback, or by resuming an Engineer's `Escalation:` handoff.
- The ticket is ready, as `implement` defines it, and existing pull requests and branches have been checked. If it's blocked, ambiguous or already delivered, report that and launch nothing. Never launch a thread just to wait. When a set is complete, give the final report instead.

With Full Stop nothing merges, so only the first kind of relay happens.

A deliberate request to implement a ticket or a set in T3 Code is Elias's request for these threads. It authorizes writing each relay handoff, launching each successor and settling the predecessor, without separate approval. It gives the successor no authority beyond the original request.

## The handoff

An ordinary `handoff` document, saved where that skill says. Its first line is exactly `Relay: implement`. Name it `<YYYY-MM-DD-HHMM>-ticket-<ticket-slug>.md`, or `<YYYY-MM-DD-HHMM>-series-<graph-slug>-<ticket>.md` for a set. Include:

- the ticket, its title, the spec, set and tracker pointers, target branch and endpoint (verified merge, Full Stop or local-only);
- the original request's authority, quoted briefly, and any choices that shape the work, such as order, deadlines, waiting budget, or an existing pull request or branch;
- the evidence that it's ready;
- the role selected, used for both the handoff and the launch, and any fallback in use;
- this thread's `threadId` and link as the predecessor;
- short notes the successor would otherwise rediscover, such as a flaky check. Link artifacts rather than copying them;
- "Suggested skills": `pickup`, `implement`, `code-review`, `pr`, `verify`.

For a set, also: the run id, which is the first thread's start time as `YYYYMMDDHHMM` and never changes; a ledger with one row per completed ticket (pull request, verified merge commit, thread link, any escalation); the run's role policy; and any blocked tickets with their exact resume points.

## Launch

1. **Release this thread's hold,** on every relay: remove any scheduled continuation or wake for the ticket or run, and verify the removal. If it delivered a ticket, also detach its watcher on the merged pull request (`unwatch_pull_request`). Record any pull request of the set still armed or queued.
2. **Write the handoff.**
3. **Launch** with `t3_thread_launch` in the same project and environment:
   - `title`: `Ticket: <ticket>`, or `Series: <graph> · <ticket>`;
   - `message`: use the `pickup` skill on the handoff's absolute path, and deliver the ticket, or continue the set, with `implement`;
   - `workspaceStrategy`: `worktree` from the freshly fetched target (`origin/<target>` with `startFromOrigin: true`), on a new branch named for the ticket. To resume an unmerged ticket branch, pass that branch (`startFromOrigin: false`, or its pushed remote ref) only if no other checkout holds unpushed work on it; if one does, stay in that checkout or report it instead of stranding the work;
   - `clientRequestId`: `ticket-<ticket-slug>-<YYYYMMDDHHMM>`, or `series-<graph-slug>-<run-id>-r<n>`, where `n` counts the relays in the run from 0. Set it once and reuse it unchanged on any retry, so a lost reply never creates a second thread;
   - `modelSelection` and `runtimeMode`: the role table's instance, model, reasoning option and mode, never above this thread's own mode. Inherit the interaction mode.
4. **On a confirmed launch,** do nothing more on the relayed work. End with the successor's link, the handoff path and the resume command, and settle this thread (`t3_thread_organize`, `action: "settle"`, no `threadId`).

## If the launch fails or the reply is lost

- For a transient error or lost reply, not exhausted quota, retry once with the **same** `clientRequestId`.
- If that fails, or the provider reports exhausted quota, search for a thread with the successor's title created after the handoff (`t3_thread_search` or `t3_thread_list`):
  - **Found:** treat it as the successor and finish as on a confirmed launch.
  - **Unknown** (the search failed): stop with the exact resume state rather than risking two owners.
  - **None found:** apply the Roles section's Claude quota rule first. When it says to wait, keep the handoff, don't settle this thread, and report the reset time and resume command. Otherwise try the role's fallback from the role table once, acting as that role, with `-fallback` added to `clientRequestId`. Note the fallback in the launch message and report, never in the written handoff. If that errors or its reply is lost, allow one same-key retry and the same search.
- Only when launching still fails and the search confirms **None found**: keep the ticket here, don't relay it again, report the failure and don't settle this thread. If this thread runs an implementing role (Lead or Engineer) and Elias didn't explicitly ask for a different one, deliver the ticket here. Otherwise stop and report, rather than building on the wrong role. Choose roles normally again on the next ticket.

## The successor

`pickup` reads the handoff from the path in the launch message. One found only by searching the folder may be stale, so confirm it with Elias first.

1. **Wait for the predecessor's turn to end** (`t3_thread_wait` on its `threadId`, bounded to a few minutes). It normally ends just after launching, so finding it running at first isn't a conflict. Stop and report both threads only when it's still working after the wait without having settled, or another thread is already working the ticket or, for a set, the run.
2. **Re-read live tracker, pull request and branch state,** which always wins over the handoff.
   - **One ticket:** if it's still ready, deliver it here with `implement`, under the recorded endpoint and authority, launching no other thread. If it's now blocked, ambiguous or delivered, report that.
   - **A set:** carry on at “Select” in [several tickets](several-tickets.md) without asking. Prefer the proposed ticket if it's still ready. If live state picks another, choose its role again: if it's this thread's, rename the thread (`t3_thread_update`) and the unpushed branch first; if not, relay it.

An Engineer that [escalates](escalation.md) during a set hands the run to the Lead thread it launches. That thread delivers the escalated ticket itself, then relays as above with the role policy unchanged.

The thread that finds the set complete reports the whole run from the ledger plus its own ticket: each pull request, merge commit and thread, anything left blocked, and any auto-merge or continuation still armed.
