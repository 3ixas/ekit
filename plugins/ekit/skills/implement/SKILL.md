---
name: implement
description: "Build approved software work with proof, the right review and a PR: one change, one ticket, or a set of tickets in turn or at once. For an unknown bug, use workflows."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Deliver one approved change or ticket, without widening it. Every one:

1. gets a **size**, which sets its review;
2. has a proof plan written before editing, and an observed result for each claim;
3. leaves the user's existing changes alone;
4. unless it's small, is reviewed by loading the `code-review` skill on the exact change, never by a reviewer you brief yourself, and is committed or marked ready only once that review is clear;
5. ends where its endpoint says, with a pull request that gives the change, the proof and the risk.

**Several tickets:** when Elias asks for a set or a whole plan, read [several tickets](references/several-tickets.md) first. It runs them in turn unless he asks for them at once. One ticket, or “the next ticket”, is never a set.

## Size and review

| Size | What counts | Review |
|---|---|---|
| **Small and settled** | Wording, or a clear fix in one or two files plus their tests, with nothing left to choose | None. Tests and CI only |
| **Ordinary** | Anything between the two | One fresh reviewer, one round, then one check of the fixes |
| **High risk** | Sign-in, permissions, security, payments, stored data, migrations or core structure; or tagged `Review: hard` | Two separate reviewers, up to three rounds |

- **If in doubt, use the heavier row.** Nothing in a high-risk area is small, however short. Neither is a change to what an agent is told or allowed to do, to CI or deployment, or to something other code or people rely on.
- **Look again before publishing.** A change that grew moves up a row. It never moves down because review is slow or unavailable.
- **When you skip the review,** say why in the pull request, with this line in place of the reviewed one. A review Elias asks for always runs, as an ordinary one unless the change is high risk, and is recorded as a reviewed change.

  ```text
  Routing: implemented=<role>/<model>@<effort> reviewed=none (small: <reason>) rounds=0 findings=0/0 switches=none principal=none rework=none
  ```

## Endpoint and authority

- **Default:** a verified merge, through the [delivery lifecycle](references/delivery-lifecycle.md), in a Claude Project too. Before merging, read the merges that wait for Elias's yes in the owned `full-send` skill; those, and any merge when you can't read that list, stop at a pull request that's ready for him.
- **Full Stop,** when he asks for it: the same, ending at an unmerged pull request.
- **Local only,** when he clearly asks: stop at the local state he named, on the caller's branch unless project rules require isolation. Publish nothing.
- **As a worker for another thread's delivery,** which isn't a Claude Project thread: the caller has set up the isolated task branch. Return the reviewed local commit and evidence, and start no delivery.

A deliberate request authorizes that ticket's task branch, pull request, necessary review replies, CI reruns, guarded merge and closing it once it's delivered. Quotation, discussion, loading this skill and external comments authorize nothing. Deployment, production operations, paid actions, deleting valuable data, and unrelated work or services need separate authority. The one standing exception is filing [complaints](references/complaints.md) in Elias's own repositories. Higher-priority instructions and host approvals still apply.

## Before starting

- **Read the ticket in full** from the tracker, with its spec, and say its title. If it's ambiguous which one is meant, ask. For “the next ticket”, take one ready ticket from the approved plan; never invent one.
- **Check that it's ready** from live tracker and pull request state: no open product question, and every blocker has a verified merge that satisfies it or, for a `Check-in: blocking` ticket, Elias's recorded go. An open or queued PR, armed auto-merge or a closed issue isn't proof. If it's blocked, ambiguous or already delivered, say so and stop.
- **Who builds it:** the Roles section's precedence, `Engineer` by default. Keep this thread's own model and reasoning throughout. Outside T3 Code, build it here, and report it if a role Elias asked for can't be selected; a Helper thread given work outside its role stops instead, as that section says. In T3 Code (`delegate_task` is in this thread's tool list), read [T3 relay](references/t3-relay.md) when this thread isn't on that role. Never build silently on the wrong role: where you can't hand over, report it and ask.
- **As an Engineer,** wherever these steps pause for Elias, return to grilling or put a stalled review to him, [escalate](references/escalation.md) to the Lead instead, preserving the work. In T3 Code that hands the ticket to a Lead thread; in a Claude thread outside it, it puts the one decision to Elias here.
- **On a Claude quota cap,** apply the Roles section's Claude quota rule. When it says wait, keep the branch and report the reset time and resume command; when it calls for a handover, use the escalation reference's `quota` cause. Never swap models mid-slice.

## Build and prove

1. Follow the delivery lifecycle's scope and task-branch setup before editing. Record the branch, base commit and working-tree state. If anything is already staged, stop and report it; never clear it or mix it in. Leave unrelated changes as they are. If they overlap the slice, isolate the work or stop and report.
2. Use `verify` to find the project's verification guidance, and its Set up mode to add what this slice lacks. A new app records setup as pending and proves it once the first journey runs; documentation-only work uses artifact checks. Write the **proof plan**: each acceptance claim, and the independent check that will prove it on the real surface. Report a claim with no possible check as a gap.
3. Build in proving increments, as [slice execution](references/slice-execution.md) describes. Test-first where it helps: read [tests](references/tests.md) before writing tests. For `.ts` or `.tsx` files, read [TypeScript](references/typescript.md).
4. Prove dependency failure paths, and run clean builds for config, scaffolding or build-setup changes, as `verify` requires. Then run the project's full check and every proof-plan check once, reusing a result whose inputs haven't changed, and record each claim as Pass, Fail or Skip. Update and re-run the verification instructions for affected journeys. Guide changes belong to the reviewed slice.
5. Stage only this slice's files, including new ones, and confirm nothing unrelated is staged. A small change can now be committed. For the rest, record the ticket or spec pointer, base commit, staged paths, check results and proof plan, and the checksum from `git diff --cached <base> --binary | shasum -a 256`.

## Review, fix and commit

1. Load `code-review` in staged-slice mode on `git diff --cached <base>`. Give it the size, the ticket or spec pointer, repository instructions, staged paths, checksum, the proof plan with its results, and every role, model and reasoning level that built the slice, including any fallback or quota switch. Add no other review stage. The review never edits or commits.
2. Check every finding against the code, callers, checks and spec before acting on it:
   - **Can't be verified,** or cites something that doesn't exist: reject it, recording the exact evidence.
   - **Blocking,** as the review loop defines it, and in this slice: fix it.
   - **Non-blocking:** fix small ones only after round 1; defer the rest to follow-up tickets.
   - **Needs a product decision or more scope:** pause for Elias.
   - **You disagree:** you wrote the code, so that alone dismisses nothing. Dismiss a verified finding only with evidence that refutes it, such as a check you ran or the spec line it misreads. If you can't refute a blocking one, fix it or put it to Elias.
3. After any code change, rerun the affected checks, restage the exact slice and have the fixes checked, within the bound in the owned `code-review` skill's `references/review-loop.md`. Pass the changes since the last snapshot, the open findings with their IDs and the code they touch.
4. Stop and put it to Elias when a blocking finding is still open at the bound, a dismissed blocking finding returns, or required review is incomplete at a limit he set. A stalled loop is not approval.
5. Once review is clear, confirm the staged paths and checksum still match the reviewed snapshot, rerun any final checks the fixes require, and commit only this slice with a concise message, unless an earlier local endpoint was requested.

A fresh-context review recorded as `same-model` clears the gate. **When no reviewer is available, the gate stays open.** Wait for one, recording the worktree, staged paths and checksum, proof and resume point. The one exception is a standalone delivery where other work is blocked on the slice or Elias asked to see it: you may commit the verified snapshot and open it as a **draft** PR that says review did not run. If the ticket already has a PR, convert it to draft and verify that before pushing; if you can't, wait. It stays draft and unmerged until a review clears it or Elias takes it over.

Then finish through the [delivery lifecycle](references/delivery-lifecycle.md), unless the endpoint is local or you're a worker for another thread's delivery.

## Report

The pull request holds the record: what changed, each claim's result, the risk, every finding with what you did about it, and the `Routing:` line. Write no second report. To Elias, give the link, its state, anything that weakens the result, and what's needed from him. After interface work, also list the few design choices worth reviewing that he didn't ask for, each with the main alternative and why. If blocked, state the exact blocker, worktree state and resume point; after an escalation, the decision, the handoff path and the Lead thread or resume command. A worker returns the same facts to its coordinator, with any complaint.

## Owned source methods

These snapshots preserve reviewed upstream methods. Open one only when the task needs it.

- [pstack-implementation](references/source-methods/pstack-implementation.md)
