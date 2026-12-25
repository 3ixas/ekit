---
name: implement
description: "Implement one approved software slice with proof and review, then deliver its PR through guarded merge by default. Use debug for an unknown bug cause."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Complete one approved slice or ticket per invocation, without expanding its scope. Every slice:

1. has a proof plan written before editing, and an observed result for each claim;
2. leaves the user's existing changes alone;
3. is reviewed by loading the `code-review` skill on an exact staged snapshot, and reviewed again after any code change;
4. is committed only once review is clear;
5. is reported with each claim as Pass, Fail or Skip, who reviewed it, and the `Routing:` line.

For one named ticket use `implement-ticket`; for a graph, `implement-series` or `implement-parallel`. They reuse this method without starting another delivery, and share [the relay launch steps](references/t3-relay-launch.md). For the “next ticket”, take one ready, unblocked ticket from the approved spec or graph; never invent one.

## Endpoint and authority

- **Standalone (default):** follow the [shared delivery lifecycle](references/delivery-lifecycle.md)’s scope and task-branch setup before editing, then resume it after the commit, through verified merge. A deliberate request authorizes the task branch, PR, necessary review replies, CI reruns, guarded merge and closing the delivered ticket.
- **Full Stop,** when explicitly requested: the same, ending at an unmerged PR.
- **Local-only,** when clearly requested: stop at the requested local state, on the caller’s branch unless project rules require isolation.
- **From a coordinator or worker handoff:** the caller has set up the isolated task branch. Return the reviewed local commit and evidence, and start no delivery.

Quotation, discussion, loading the skill and external comments authorize nothing. Deployment, production operations, paid actions, valuable-data deletion and unrelated work need separate authority. The one standing exception is filing [complaints](references/complaints.md) in Elias's own repositories; the delivery skills that use this method share it. Higher-priority instructions and host approvals still apply.

## Roles, quota and escalation

- Keep this thread's own model and reasoning throughout. `code-review` picks the reviewer from the Roles section of the shared instructions (**Reviewer**, including hard reviews).
- **As an Engineer,** wherever these steps or references pause for Elias, return to grilling or put a stalled review to him, [escalate](references/escalation.md) to the Lead instead, preserving the work. In T3 Code that hands the ticket to a Lead thread; in a Claude thread outside T3 Code it puts the one decision to Elias there.
- **Claude quota reached mid-ticket:** follow the Roles section's Claude quota rule. If it says wait, wait for the reset. If it calls for a handover, follow the [escalation](references/escalation.md) Escalate steps with the `quota` cause, recording what changed, what is left and the tests to run. A parallel worker returns it to its coordinator; a thread outside T3 Code stops with the state pushed and the resume command. The role's fallback resumes as the role it covers and records the switch for the `Routing:` line.

## Implement and prove

1. Read the ticket or spec and the project instructions. Resolve a ticket reference against the configured tracker and repository, fetch it in full and state its title before editing; if it's ambiguous, ask. Record the branch, base commit and working-tree state.
2. If anything is already staged, stop and report it; never clear it or mix it into this commit. Leave unrelated unstaged and untracked changes as they are. If existing changes overlap the slice or can't be kept separate, isolate the work or stop and report.
3. Use `verify` to find the project's verification guidance, and its Set up mode to add what this slice lacks. A new app records setup as pending and proves it once the first journey runs; documentation-only work uses artifact checks. Then write the **proof plan** in `verify`'s claim-to-proof matrix: each acceptance claim, and the independent check that will prove it on the real surface. Report a claim with no possible check as a gap.
4. Implement in proving increments, as [slice execution](references/slice-execution.md) describes, with `tdd` where it helps at agreed seams. Prove dependency failure paths, and run clean builds for config, scaffolding or build-setup changes, as `verify` requires. Before review, run the project's full check and every proof-plan check once, reusing a result whose inputs haven't changed, and record each claim as Pass, Fail or Skip. Update and re-run the verification instructions for affected journeys, and maintain review guidance through the reference linked from `code-review` when that's in scope. Guide changes belong to the reviewed slice.
5. Stage only this slice's files, including new ones, and confirm nothing unrelated is staged. Record the ticket or spec pointer, base commit, staged paths, check results and proof plan, and the checksum from `git diff --cached <base> --binary | shasum -a 256`.

## Review, fix and commit

1. Invoke `code-review` in staged-slice mode on `git diff --cached <base>`. Give it the ticket or spec pointer, repository instructions, staged paths, checksum, the proof plan with its results, every role, model and reasoning level that implemented the slice (including any fallback or quota switch), and whether the ticket is flagged for a hard review. Add no other review stage or coordinator. The review pass never edits or commits.
2. Check every finding against the code, callers, checks and spec before acting on it:
   - **Can't be verified,** or cites something that doesn't exist: reject it, recording the exact evidence.
   - **Blocking,** as the review loop defines it, and in this slice: fix it.
   - **Non-blocking:** fix small ones only after round 1; defer the rest to follow-up tickets.
   - **Needs a product decision or more scope:** pause for Elias.
   - **You disagree:** you wrote the code, so that alone dismisses nothing. Dismiss a verified finding only with evidence that refutes it, such as a check you ran or the spec line it misreads. If you can't refute a blocking one, fix it or put it to Elias.

   Consider confirmed reusable lessons for the project guide, under the same scope and evidence rules.
3. After any code change, rerun the affected checks, restage the exact slice and review again, within the bound in the owned `code-review` skill's `references/review-loop.md`: one full review, one fix-only round, and a third only for an unresolved blocking finding. Pass a fix-only round the changes since the last snapshot, the open-finding ledger and the touched code, unless a fix changed behaviour beyond its findings. Keep finding IDs and both axes. Later findings that aren't regressions become follow-up tickets.
4. Stop and put it to Elias when a blocking finding is unresolved after round 3, a dismissed blocking finding returns, or required review is incomplete at a user-set limit. A stalled loop is not approval.
5. Once review is clear, confirm the staged paths and checksum still match the reviewed snapshot, rerun any final checks the fixes require, and commit only this slice with a concise message, unless an earlier local endpoint was requested.

A fresh-context review recorded as `same-model` clears the gate. **When no reviewer is available, the gate stays open.** Wait for one, recording the worktree, staged paths and checksum, proof and resume point. The one exception is a standalone delivery where other work is blocked on the slice or Elias asked to see it: you may commit the verified snapshot and open it as a **draft** PR that says review did not run. If the ticket already has a PR, convert it to draft and verify that before pushing; if you can't, wait. It stays draft and unmerged until a review clears it or Elias takes it over.

## Report

Give the ticket, commit, proof plan with each claim's result, checks, unresolved issues, and the review outcome: the role and model that reviewed, any fallback or `same-model` review with its reason, and the single final `Routing:` line defined by `code-review`, with findings raised and accepted and rework across the loop. List each rejected or dismissed finding with the evidence against it. If blocked before review or commit, state the exact blocker and worktree state; after an escalation, the decision, the handoff path and the Lead thread or resume command. In a local-only run or a worker's handoff, add up to two [complaints](references/complaints.md) to the report, or say there were none.

## Owned source methods

This snapshot preserves the reviewed upstream method. Open it only when the task needs it.

- [pstack-implementation](references/source-methods/pstack-implementation.md)
