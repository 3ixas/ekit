---
name: code-review
description: "Review a branch, PR, or staged/working-tree diff from a fixed point along independent Standards and Spec axes. Automatically choose regular or deep structural review from the change; honour explicit regular, deep structural review, or thermonuclear review requests. Runs fresh-context reviewers (one combined, or two separate ones for a hard review) and reports each axis separately."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Review the diff between a fixed point and the current work on two axes, and report them apart:

- **Standards**: is the changed behaviour correct and safe for its callers, and does the code follow this repository's documented standards?
- **Spec**: does it do what the ticket or spec asked, and nothing else?

Every review, however small the diff:

1. runs in a fresh-context reviewer: **one** for a routine review, **two separate ones** (one per axis) for a hard review, in parallel unless the host's rules say one after the other;
2. edits nothing except the report itself, and commits nothing;
3. gives `Review depth: <regular or deep>, <reason from this change>`, then `## Standards` and `## Spec`, then the `Routing:` line. This holds in a file too.

**When another skill calls this one** (`implement` and its coordinators), it passes the fixed point, the staged paths or diff, the spec, the implementing role, model and level, whether the review is hard, any fix-only scope with its finding ledger, and the proof plan. Never ask the user then. Repeated reviews follow the [review loop](references/review-loop.md): return stable finding IDs and the reviewed snapshot. A standalone review is one pass.

## 1. Pin the diff

The fixed point is whatever the user named; if they named none, ask. Check first that it resolves and the diff isn't empty.

- **Clean checkout:** `git diff <fixed-point>...HEAD`, and the commit list.
- **Staged slice:** `git diff --cached <fixed-point>`, its `--name-status`, and `git status --short`. Unstaged and untracked work is not under review; say so if it touches the slice.
- **All local work:** `git diff <fixed-point>`, the status, and the full text of untracked files that belong to it.

## 2. Gather the sources

- **Spec:** the issue named in the commits, a path you were given, or a matching file under `docs/`, `specs/` or `.scratch/`. Fetch issues as `docs/agents/issue-tracker.md` says, or with `gh`. If you find none, ask, unless another skill called or nobody can answer; then skip that axis and report "no spec available".
- **Standards:** `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `REVIEW.md` and the project instructions, at the root and in the affected folders. When there is no `REVIEW.md`, or a lesson belongs in it, follow [review guidance](references/project-review-guidance.md).

## 3. Choose the depth

**Regular** is the default. Choose **deep** when the change moves responsibilities, state or coordination between layers, scatters one condition across several places, or could lose a lot of complexity, and when Elias asks for a "deep structural" or "thermonuclear" review. Size alone is no reason; security or performance concerns load their specialist skill as support. Deep adds [the structural method](references/deep-structural-review.md). The reviewer may go from regular to deep on new evidence, unless Elias or the caller fixed the depth; then recommend the deeper review instead. Never widen the scope without asking: name what stays unreviewed and give the exact `code-review` request that would cover it.

## 4. Start the reviewers

Pick the model from the Roles section of the shared instructions, without switching this thread. Track every model that wrote part of the slice, including fallbacks and escalations.

- **Implemented slice** (another skill called, or this thread or another agent thread built it): use the **Reviewer** in the Roles section's routine or hard order. Take the first available model that didn't write any of it; if there is none, the first available one that did, recorded as `same-model` with the reason, which still clears the gate. A capped model counts as unavailable: move on without waiting. The Principal, Fable and Sonnet never review. When nothing is available or no fresh context can start, say so, and the caller waits or hands the PR to Elias.
- **How to start one:** in T3 Code, `delegate_task` with the model, level and the Roles section's runtime mode, never above the caller's mode. In a local Claude thread outside T3 Code, follow [reviewers from a local Claude thread](references/local-claude-review.md). In a cloud thread, follow the cloud thread rules. Elsewhere, use the host's own subagent.
- **Later rounds:** a new reviewer each time, given the fix-only scope the caller passed: the changes, the open findings and the code they touch. When a fix changed behaviour beyond its findings, it reviews the whole slice.
- **Any other work:** keep the current role unless Elias names one.

Give each reviewer read-only instructions, the diff and the command that made it, the scope, its own sources, the depth and any limit on it, its brief below and the blocking rule. The Standards reviewer also gets the structural method: its text for a deep review, its path otherwise. The Spec reviewer also gets the PR body, the proof plan with its observed results and any agreed explanation page. Pass evidence, not the implementer's conclusions, and never one reviewer's findings to the other. A single reviewer writes the Standards report before it reads the spec.

**Standards brief.** Report every finding, worst first, with the file and line, the evidence, what goes wrong and the fix. End with the final depth and its reason, and anything you couldn't cover.

- Wrong behaviour, in the diff or what depends on it. Always check:
  - **Old inputs.** Trace through the new code everything that reached the changed lines before: existing callers, zero, empty and missing values, other accepted types and spellings, data an earlier version saved. A different result is a finding, even an apparent improvement, unless the PR asks for it.
  - **New outputs.** For each changed value, format, status or exception, open every place that parses, compares, matches, catches or clears it.
  - **Fixes.** Replay the original failure: is it gone or only rarer, and does a sibling path still fail?
- Broken documented rules: name the file and the rule.
- Shared or saved state, several processes, and input that can grow: check races, check-then-write, limits and repeated work against the real deployment.
- Structure: invented helpers where the repository has one, hidden ordering, needless flags or wrappers. Show the cost and a simpler shape that behaves the same. The repository's own rules win; a duplicate may be deliberate.
- Skip what the tooling already enforces.

**Spec brief.** Quote the spec line for each finding:

- Anything missing, partial or wrong, down to exact names, formats and edge cases.
- Anything added that wasn't asked for.
- With a proof plan: claims with no proof, a Fail or a Skip, and proof that doesn't test the claim, such as a test that checks its own mock.
- With an agreed explanation page: each difference from its binding parts, and whether the PR explains it. Differences from its rough parts, or extra polish, are not findings.

A finding is **blocking** only when it breaks the acceptance criteria, a real caller or a trust boundary, and names the input or state that fails. Everything else is optional and never changes a clear result.

## 5. Report

Give the reviewer's role and model, with any fallback or `same-model` reason, then the `Review depth:` line, then both reports as the reviewers wrote them. Never merge or rank findings across the axes. Separate blocking from optional. Report a role or model only when you've verified it. Close with one line that counts blocking and optional findings and names the worst on each axis, then any limit on what was covered, then this line by itself:

```text
Routing: implemented=<role>/<model>@<effort>[,<role>/<model>@<effort>…] reviewed=<role>/<model>@<effort>[,<role>/<model>@<effort>…][ (fallback: <reason>)][ (same-model: <reason>)] rounds=<n> findings=<raised>/<accepted> switches=<none|<summary>> principal=<none|<model>@<effort>×<uses>> rework=<none|<summary>>
```

Use exact model IDs, and list every implementing model and each reviewer in order. `switches` names any quota-driven change of model, such as `<model> weekly cap→<fallback>@<effort>`, `principal` counts uses, and `rework` says what accepted findings changed. A single pass writes `rounds=1`, `findings=<raised>/pending`, `rework=none`, and `implemented=unknown` if unknown. When a caller finishes its loop, it writes the one final line for the PR.

## Owned source methods

- [pstack-show-me-your-work](references/source-methods/pstack-show-me-your-work.md)
- [compound-code-review](references/source-methods/compound-code-review.md)
- [trailofbits-differential-review](references/source-methods/trailofbits-differential-review.md)
