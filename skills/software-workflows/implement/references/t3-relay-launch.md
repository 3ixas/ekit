# T3 relay launch

The steps `implement-ticket` and `implement-series` share when a thread relays a ticket to a fresh T3 thread. Each skill's own T3 relay reference says when a relay applies, what its handoff holds and the launch's title, message, workspace and `clientRequestId`; this file owns the role selection, the confirmed-launch step, launch-failure recovery and the successor's ownership check.

## Role and mode

Set `modelSelection` and `runtimeMode` from the ticket's implementing role, selected by the Roles section precedence, using the role table's instance, model, reasoning option and `runtimeMode` (never above the launching thread's own mode). Inherit the interaction mode.

## Confirmed launch

On a confirmed launch, this thread takes no further action on the relayed work. End with the successor's link, then the handoff path and resume command as the `handoff` skill requires, and settle this thread (`t3_thread_organize`, `action: "settle"`, no `threadId`).

## Launch failure or lost reply

- For a transient error or lost reply (not exhausted quota), retry once with the **same** `clientRequestId`.
- If that retry still fails, or the target provider reports exhausted quota, search for a thread with the successor's title created after the handoff (`t3_thread_search` or `t3_thread_list`):
  - **Found:** treat it as the successor and finish the confirmed-launch step.
  - **Unknown** (the search failed): stop with the exact resume state rather than launching a fallback or risking two owners.
  - **None found:** apply the Roles section's Claude quota rule first: when it says to wait, keep the relay, do not settle this thread, and report the reset time and resume command instead of falling back. Otherwise try the selected role's fallback from the role table once, acting as the Engineer or the Lead, appending `-fallback` to `clientRequestId` and noting the fallback in the launch message and report (never modifying the written handoff). If that fallback launch errors or its reply is lost, apply one same-key retry and the same title search above.
- Only when launching (including fallback when applicable) still fails and the title search confirms **None found**: keep ownership of this ticket here and do not relay the same ticket again, report the failed launch, do not settle this thread, and, provided this thread runs an implementing role (Lead or Engineer) and the request was not a conflicting explicit role override from a different role's thread, deliver this ticket directly in this thread (the unused handoff stays as a record). Otherwise stop and report the failure rather than implementing on the wrong role.

## Successor ownership check

1. Wait for the predecessor to finish its turn (`t3_thread_wait` on its `threadId`, bounded to a few minutes). The predecessor normally ends its turn just after launching, so a running predecessor at first read is expected, not a conflict.
2. Treat the work as owned elsewhere, stop and report both threads only when the predecessor is still working after the wait without having settled, or another thread is already working the same ticket.
