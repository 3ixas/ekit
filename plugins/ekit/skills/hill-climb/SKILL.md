---
name: hill-climb
description: "Refine and thoroughly work through a difficult feature, bug fix or improvement through successive evidence-led rounds within an agreed allowance. Use when Elias requests Hill Climb or accepts a specific recommendation for it. A rough goal or missing evaluation starts preparation, not rejection or immediate looping. Recommend it when uncertainty, repeated failures or consequential trade-offs justify experiments; routine settled work stays with its existing owner."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Hill Climb

## Outcome

An agreed outcome worked through to demonstrated completion and a defensible improvement, or an explicit incomplete/inconclusive result within the agreed allowance.

## Prepare before climbing

Read [preparation and handoffs](references/preparation-and-handoffs.md). Accept a rough feature request, bug report or difficult destination. Investigate discoverable facts; use `grilling` to settle consequential unknowns about the outcome, success conditions, constraints and trade-offs. For software, use `grill-with-docs` when durable project scope is needed. Reuse agreement from an existing Grilling or Wayfinder session instead of asking again.

Establish observable acceptance checks and what must keep working. Reuse a credible evaluation or develop the smallest sufficient proof with `verify`; use `debug` to reproduce an unknown bug and investigate causes. An executable check may report required behaviours passing/failing rather than a numerical quality score. If evidence or a user decision is unavailable, report the precise gap and next step; do not start speculative fixes. Exploration may begin before the outcome is clear; the experiment loop begins only after the outcome, scope, proof and allowance are ready and any consequential agreement is confirmed.

## Run the climb

1. **Choose the bounded work.** Record the confirmed outcome, editable scope, complete acceptance conditions, useful improvement target and preservation checks. Select the difficult slice worth experimenting on; leave ordinary work with its owner. Name relevant alternative approaches and trade-offs without requiring a panel. Load `verify` and its evaluation-validity reference. For features, distinguish missing required behaviour from existing behaviour that must not regress.
2. **Set the allowance, not a round count.** Read [budget and evidence](references/budget-and-evidence.md). Agree a finite allowance in time, check executions and any paid calls, covering preparation, diagnosis, implementation, checks, retries and final confirmation/review. There is no fixed number of rounds: keep developing rounds while each one is grounded in evidence, the work is moving towards the outcome and the allowance holds. A thorough request warrants more rounds and deeper proof; it never lifts the allowance. Obtain an extension before exceeding a recorded limit. Keep this thread's model and reasoning for the climb, without a standing council (confirmation review still follows `code-review`'s cross-role rule).
3. **Preserve the starting state.** Use an isolated checkout or owned artifact copy. Save baseline artifact/diff, harness/environment identity, raw results and preservation checks. Confirm that checks can detect the relevant failure or improvement. If the baseline meets all agreed goals, report or confirm it without a token-filling edit. Preserve unrelated work. Keep held-out answers/traces outside the proposer's accessible context where possible and report isolation limits.
4. **Test one hypothesis.** State the evidence, proposed mechanism and expected effect. Use `debug` for causal diagnosis, `implement` for an authorised feature/fix slice, `performance` for efficiency and `skill-authoring` for skill changes. These supply the work within this one experiment record and allowance, not their own attempt or round defaults; do not start nested climbs or duplicate their review. Run the fixed acceptance and preservation checks on the resulting change. Retain only demonstrated useful progress with preservation checks passing; record any unmet requirements as incomplete. Undo only owned failed/inconclusive attempt edits, checking for intervening work. Stop on rollback conflict. Record patch, result and spend immediately. A changed harness, case set or metric needs review and a comparable baseline within the same remaining allowance.
5. **Decide after every round.** Continue, check in with Elias, or stop, using the rules below. Then begin the next round from the current best result.
6. **Confirm and finish honestly.** Stop at the agreed outcome, when Elias ends the climb, on a failed preservation check that Elias does not choose to continue past, or when the allowance is spent and no extension is given. Use the reserved broader/independent confirmation through `verify`, with affected proof and `code-review` owned by the implementation caller. Keep the original baseline until confirmation passes. All required acceptance conditions must pass to call a feature/fix complete; a better score or fewer failures is not enough. Failed/unavailable proof leaves the result incomplete. Do not tune from held-out results and still call them held-out. Describe the strongest demonstrated result within the tested scope; do not claim a global optimum.

## Rounds and review checkpoints

Continue without asking when the last round made demonstrated progress, or produced evidence for a clear in-scope next hypothesis, and the checks can judge the result. Do not pause after a fixed number of rounds or ask permission for in-scope steps.

Check in with Elias when:

- the result needs Elias's judgment: taste, feel, product behaviour or a trade-off that the checks cannot settle;
- a consequential scope, approach or requirement decision appears, including a materially different direction;
- a round fails a preservation check: withdraw its owned edits, record the failure and check in before another round;
- two successive rounds made no useful progress, or results are too noisy to separate: show what was tried and recommend a new direction, a change of target or stopping;
- the remaining allowance cannot cover another round plus confirmation: propose an extension with expected value, or finish;
- a milestone gives Elias something worth seeing before further rounds build on it.

A checkpoint is short: current best against baseline, what changed and why, the evidence, the specific question or review needed, and the proposed next rounds. Show the artifact itself when review is visual or experiential. Record the feedback as agreed input, then resume the climb without a new invocation. Never repeat a discarded idea without new evidence.

## State, report and authority

Keep one concise local record of the agreed goal, scope, proof, allowance, baseline, hypotheses/patches, results, remaining requirements, spend and resume state; link raw evidence. Record each checkpoint question and answer. Resume only after verifying saved identities, actual completion of interrupted checks and remaining allowance.

Report baseline versus selected result, completed and unmet requirements, alternatives tried, preservation/confirmation, rounds, checkpoints, available cost evidence and stop reason. Distinguish injected, source-based and live proof. Budget exhaustion is not success.

A recommendation does not start a climb. An explicit request or accepted recommendation authorises preparation; existing task authority governs execution and delivery. This skill adds no authority to publish, merge, activate candidates, buy compute, expose private data or delete valuable data. Use scoped patches and existing checks; no upstream runner, runner-controlled commits, broad resets or untracked-file cleanup. Pure taste critique stays with its existing owner unless a credible check can evaluate the agreed outcome.
