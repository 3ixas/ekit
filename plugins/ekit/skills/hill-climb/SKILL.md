---
name: hill-climb
description: "Work through a hard problem in measured rounds of experiments, when Elias asks or has set the work a time limit."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Hill Climb

Work an agreed outcome through to demonstrated completion and a defensible improvement, or to an explicit incomplete or inconclusive result, within the agreed allowance. Every climb:

1. may explore early, but starts its experiment rounds only once the outcome, scope, proof and allowance are ready, and any consequential agreement is confirmed;
2. saves the starting state and a baseline before the first edit;
3. tests one hypothesis per round against fixed checks, and records its patch, result and spend at once;
4. never exceeds a recorded limit without an extension from Elias.

## Prepare

Read [preparation and handoffs](references/preparation-and-handoffs.md). Accept a rough request. Investigate facts yourself, and use `grilling` for consequential unknowns, or `grill-with-docs` when software needs durable scope. Reuse agreement from an earlier Grilling or Wayfinder session.

Set observable acceptance checks and what must keep working. Reuse a credible evaluation, or build the smallest sufficient proof with `verify`; reproduce an unknown bug with the `workflows` skill's `references/bug.md`. A check may report behaviours passing or failing instead of a score. If evidence or a decision is unavailable, report the gap and the next step, and start no speculative fixes.

## Run the climb

1. **Bound the work.** Record the outcome, editable scope, every acceptance condition, the improvement target and the preservation checks. Climb only the difficult slice; ordinary work stays with its owner. Name the relevant alternatives, without a panel. Load `verify` and its evaluation-validity reference. For features, separate behaviour that's missing from behaviour that must not regress.
2. **Set the allowance.** Read [budget and evidence](references/budget-and-evidence.md). Agree a finite allowance of time, check executions and any paid calls. If nobody asked for the climb and it started under Elias's existing time limit, don't ask: work out how many checks fit in what's left, record it, and make no paid calls. Either way it covers everything from preparation to final confirmation and review. There's no fixed number of rounds. A thorough request earns more rounds and deeper proof, never a bigger allowance. Keep this thread's model and reasoning, with no standing council; confirmation review still follows `code-review`'s cross-role rule.
3. **Preserve the starting state.** Work in an isolated checkout or owned copy, and preserve unrelated work. Save the baseline artifact or diff, harness and environment identity, raw results and preservation checks, and confirm that the checks can detect the failure or improvement. If the baseline already meets the goals, report that without a token edit. Keep held-out answers away from the proposer where possible, and report the limits.
4. **Test one hypothesis.** State the evidence, mechanism and expected effect. Use that bug method for causes, `implement` for an authorised slice and `skill-authoring` for skills, all within this record and allowance: no nested climbs, separate round defaults or duplicate reviews.
   - Run the fixed acceptance and preservation checks. Keep only demonstrated progress with preservation passing, and record unmet requirements as incomplete.
   - Undo only this climb's own failed or inconclusive edits, checking for intervening work. Stop on a rollback conflict.
   - A changed harness, case set or metric needs review and a new comparable baseline, inside the same allowance.
5. **Decide** to continue, check in or stop, by the rules below. Start the next round from the best result so far.
6. **Confirm and finish.** Stop at the agreed outcome, when Elias ends it, on a failed preservation check Elias doesn't choose to continue past, or when the allowance is spent. Run the reserved independent confirmation through `verify`, with affected proof and `code-review` owned by the implementation caller, and keep the original baseline until it passes. A feature or fix is complete only when every required condition passes; a better score isn't enough. Failed or missing proof leaves it incomplete. Results you tuned on are no longer held-out. Claim the strongest result within the tested scope, never a global optimum.

## Continue or check in

Never pause after a fixed number of rounds, or ask permission for an in-scope step. Continue when the last round made demonstrated progress, or gave evidence for a clear in-scope next hypothesis, and the checks can judge the result.

Check in with Elias when:

- the result needs their judgement: taste, feel, product behaviour or a trade-off the checks can't settle;
- a consequential scope, approach or requirement decision appears;
- a round fails a preservation check: withdraw its owned edits and record it first;
- two rounds in a row made no useful progress, or the results are too noisy to separate: recommend a new direction, a new target or stopping;
- the allowance can't cover another round plus confirmation: propose an extension with its expected value, or finish;
- a milestone is worth seeing before more rounds build on it.

Keep a check-in short: the best result against the baseline, what changed and why, the evidence, one specific question and the proposed next rounds. Show the artifact when the review is about how it looks or feels to use. Record the answer as agreed input and resume without a new invocation. Never repeat a discarded idea without new evidence.

## State, report and authority

Keep one short local record of the goal, scope, proof, allowance, baseline, hypotheses and patches, results, unmet requirements, spend, check-in questions and answers, and resume state, linking raw evidence. Resume only after verifying the saved identities, that interrupted checks really finished, and the allowance left.

Report the baseline against the selected result, requirements met and unmet, alternatives tried, preservation and confirmation, rounds, check-ins, known cost and why it stopped. Separate injected, source-based and live proof. A spent budget is not success.

Without a request or an accepted recommendation, start a climb only inside a time limit Elias has already set for this work, and say so in a line. Its allowance is what's left of that limit, including confirmation and review, with no paid calls. That means a length of time or a stop time he gave for working on this. An estimate, a delivery deadline or the shared 2-hour default isn't one. With none, recommend it and wait; a recommendation alone doesn't start one. A request, an accepted recommendation or that limit authorises preparation; existing task authority governs execution and delivery. This skill adds no authority to publish, merge, activate candidates, buy compute, expose private data or delete valuable data. Use scoped patches and existing checks: no upstream runner, runner-controlled commits, broad resets or untracked-file cleanup. Pure taste critique stays with its owner unless a credible check can judge the outcome.
