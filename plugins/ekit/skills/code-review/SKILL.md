---
name: code-review
description: "Review a branch, PR, or staged/working-tree diff from a fixed point along independent Standards and Spec axes. Automatically choose regular or deep structural review from the change; honour explicit regular, deep structural review, or thermonuclear review requests. Runs fresh-context reviewers (one combined, or two in parallel for a hard review) and reports each axis separately."
---

> **Cloud thread rules.** This copy comes from the `ekit` plugin. When this session runs in a Claude cloud thread, these rules win over the text below:
>
> - **Names:** plugin skills are listed as `ekit:<name>`. When a step needs an owned skill you don't have, do that step from the instructions here and name the missing skill in your report. `ekit:implement` also handles one specified ticket; `implement-ticket` isn't installed.
> - **Load the skills a step names:** when a step uses `verify`, `code-review`, `debug` or `pr`, load the `ekit:` copy with the Skill tool, not the built-in skill of the same name. Do this even when the job looks small or the repository has no guidance to find.
> - **Roles:** the shared instructions and their Roles section aren't loaded here. Use the project instructions for roles and reviewers. If they name no reviewer, review in a fresh-context subagent and record it as `same-model` with the reason `cloud thread, no other reviewer configured`.
> - **T3 Code isn't this thread's host:** a connector may offer `t3_thread_launch` and similar tools, but they act on Elias's Mac. Use them only when Elias or the project instructions ask for it. Where the text says to relay, escalate or hand over to another thread, ask Elias in this thread instead.
> - **Endpoint:** stop at a pull request that is open and ready for Elias. Don't merge it, arm auto-merge or add it to a merge queue unless Elias asks for that in this project.
> - **Files:** only pushed commits and files delivered to the project last. Put evidence and handoffs in the pull request or your final message, not under `~/`.
> - **Review findings:** the reviewer's report disappears with the thread. In the pull request, list every finding, optional ones included, with one line on what it was and what you did about it. The number listed must match `findings=` in the `Routing:` line.
> - **No Claude credit:** Elias doesn't want tool attribution on commits or pull requests, and this replaces Claude Code's default lines. Leave `Co-Authored-By: Claude`, `Claude-Session:` and "Generated with Claude Code" or similar out of commit messages and the pull request. Check the commit messages before you push and the pull request body after you open it, and remove any that got in.

Two-axis review of the diff between the current checkout and a fixed point the user supplies:

- **Standards**: is the changed behaviour correct and compatible with its callers, and does the code conform to this repo's documented standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

Both axes run in fresh context and report separately. A routine review runs them in **one** fresh-context reviewer that writes the two reports apart; a hard review runs them as **two parallel** fresh-context reviewers so they don't pollute each other's context. This skill then aggregates their findings.

Read the repository tracker configuration. If `docs/agents/issue-tracker.md` is missing, use the most efficient supported tracker capability available on this host; prefer `gh`/`gh api` for structured GitHub state, and report when no tracker is configured.

**When another skill calls this one.** `implement`, `implement-parallel`, and other pipelines run this review unattended and pass the fixed point, the staged paths or diff, the spec pointer, the implementing role (`Engineer` or `Lead`), model and reasoning level when known, whether the ticket requires a hard review, whether this round is a fix-only round (with its scope and open-finding ledger), and, when they have one, a proof plan mapping each acceptance claim to a check with its observed result. In that mode never ask the user anything: use what was supplied, and if the spec is missing, skip the Spec axis and report "no spec available".

Review is read-only at either depth: report findings without editing or committing. The calling workflow owns fixes and re-review; depth does not grant wider implementation authority. `implement` and its ticket coordinators supply the exact slice under review. Judge the supplied scope without adding extra review stages or another coordinator; select the reviewer role per step 5 without switching the caller's thread.

For repeated implementation/delivery review, the caller uses [bounded review-loop controls](references/review-loop.md). Return stable finding IDs and the reviewed snapshot so later rounds can focus on changes and unresolved findings without losing either axis. A standalone review remains one read-only pass.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it. The fixed point may be the commit immediately before an uncommitted slice.

Resolve the fixed point with `git rev-parse <fixed-point>`. If the checkout is clean, capture `git diff <fixed-point>...HEAD` and `git log <fixed-point>..HEAD --oneline`. If the caller requests an exact staged-slice review, capture `git diff --cached <fixed-point>`, `git diff --cached --name-status <fixed-point>`, and `git status --short`; this includes staged new files and excludes unrelated unstaged work. If the user instead asks for all staged and unstaged work, capture `git diff <fixed-point>` and status, and read any untracked files that belong to the slice. An untracked file cannot be recovered from a diff, so require it to be staged as part of an exact slice or inspect its full contents explicitly. Do not silently review a moving branch or unrelated working-tree changes.

Before going further, confirm the fixed point resolves and the selected diff is non-empty. A bad ref or empty diff should fail here, not inside a reviewer.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the workflow in `docs/agents/issue-tracker.md`.
2. A path the user passed as an argument.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. If nothing is found, ask the user where the spec is. If they say there isn't one, the **Spec** axis will skip and report "no spec available".

### 3. Identify the standards sources

Search the repository for applicable standards sources, including `CODING_STANDARDS.md`, `CONTRIBUTING.md`, and `REVIEW.md` at the root and in affected directories. Read and pass every applicable source to the Standards reviewer; include other project instructions that govern the changed paths. `REVIEW.md` gives project-specific review guidance, subject to higher-priority instructions and the pinned review scope. Follow [review guidance](references/project-review-guidance.md) for missing guides and evidence-backed lessons; the review itself remains read-only.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.
- **Test the remedy too.** The suggested remedies are candidates, not automatic edits: preserve useful boundaries, independent concepts and intentional duplication when extraction or indirection would add coupling or change behaviour.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Select review depth

Inspect the pinned diff, relevant surrounding code and callers, and available requirements. Choose depth automatically unless the user or caller explicitly constrained it; unattended calls also choose automatically.

- **Regular** is the default for local, cohesive changes with straightforward structure and ownership.
- **Deep** is warranted by material changes to responsibilities, state modelling, or cross-layer coordination; related conditions scattered across multiple places; or a concrete opportunity to remove substantial complexity that needs investigation. Read [deep structural review](references/deep-structural-review.md) when selecting deep, including explicit "deep structural review" or "thermonuclear review" requests.
- File length and diff size alone do not select deep. Security or performance concerns load the relevant specialist when needed; those concerns alone do not require structural redesign.
- State "Review depth: regular/deep — <reason grounded in this change>" before the reports. Proceed within the requested review scope without asking permission. An explicit regular-only constraint wins; recommend a deeper follow-up if warranted.

The Standards reviewer may escalate regular to deep when new evidence warrants it, unless depth was explicitly constrained. It reads the linked reference and returns the revised depth and reason for the coordinator to report. Inspect adjacent code to support findings, but keep findings tied to the selected change. If useful investigation exceeds that scope, state what remains unreviewed and recommend a concrete invocation, such as `On the <branch> checkout, use code-review against <base> for a deep structural review including <broader area>`; do not silently expand the review.

At either depth, supplement the smell baseline with these structural checks:

- Avoidable branching, flags, or wrappers; unclear type contracts; responsibility leaking across layers; and duplication of canonical utilities. Show the practical cost and a concrete simpler shape before raising a finding.
- Trace hidden ordering, shared state and dependencies; check whether reachable invalid states or late validation can produce a concrete failure at a trust boundary. Assess folder layout and scattered changes by their actual maintenance cost, not by layer-first organisation alone. A wrapper may preserve a contract, policy or integration seam; size alone does not make a file incoherent.
- Complexity and duplication measurements are leads for investigation, not findings by themselves. Use existing project tools and thresholds when applicable; identify a concrete maintenance cost and remedy before recommending a change.
- Size, casts, and optionality are signals to investigate, not violations on their own. A file crossing 1,000 lines is not a blocker without a demonstrated problem or an applicable documented rule.
- Distinguish **demonstrated regressions** from **optional improvements**. A plausible alternative design alone does not block approval. Structural findings identify the affected file/hunk, evidence, consequence, and remedy. Keep concrete optional proposals separate from blocking findings and omit speculative or cosmetic advice.
- Check correctness of changed behaviour and its interaction with existing callers, including failures not covered by a written standard or the originating spec. Cite the changed code, relevant caller or invariant, and concrete consequence; do not invent requirements.

When a change affects shared state, persistence, background work or a potentially large input, establish the expected deployment and workload from project evidence before judging scale. Check whether process-local state, check-then-write sequences, unbounded growth or repeated per-item work can fail there. State any material assumption, tie findings to a concrete failure case, and keep hypothetical future scale separate from demonstrated regressions.

### 5. Spawn the reviewers

Select the reviewer role from the Roles section of the shared instructions without switching the caller's thread, recording the actual model in each contributing thread and tracking **every actual implementing model that contributed to the slice** (including the escalating model and the receiving Lead thread's actual model — whether the Lead's model or its fallback — on an escalated slice, or any fallback implementer) on every review round, so reviewer selection can prefer a model outside them:

- **Implemented slice** (invoked by `implement` or its coordinators, or reviewing changes implemented in the current thread): run the review on the **Reviewer**, using the model and level the Roles section's routine or hard review order gives, across Engineer and Lead slices, including Lead-resumed escalations and hard reviews. The Roles section's review independence rule defines a **hard review**; read a legacy `Review: Lead (hard review)` tag as `Review: hard`. Start each reviewer as a fresh-context child using the host's delegation mechanism (in T3 Code, `delegate_task` with the chosen provider, model, reasoning option, and the Roles section's runtime mode — never above the caller's mode, following the Roles section's approval notice when a child runs in an approval-asking mode — and read-only instructions; each re-review round starts fresh children rather than reusing an earlier child).
- **How many children:** a routine review starts **one** child carrying both the Standards and Spec briefs below and returning the two reports under separate headings. A hard review starts **two parallel** children, one per axis. Depth (regular or deep) does not change the count.
- **Reviewer order and fallback:** take the first available model in the Roles section's routine or hard review order, at the level it gives, whose actual model is not among the contributing implementing models. When every such candidate is unavailable, take the first available contributing one. A capped reviewer counts as unavailable: go straight to the next candidate without waiting. The Principal never reviews. Record any fallback and its reason, and record a review by a contributing model as `same-model` with its reason; it clears the review gate because it runs in a fresh context. When no candidate is available, or the host cannot start the reviewer in a fresh context, say so: the caller waits for a reviewer or puts the PR in Elias's hands.
- **Later rounds:** when the caller supplies a fix-only scope from [the review loop](references/review-loop.md) (the changes since the last reviewed snapshot, the open findings and the code those fixes touch), brief the reviewer with exactly that scope and the open-finding ledger instead of the whole slice.
- **Standalone review** of work not implemented in this run: keep the current role unless Elias asks for a specific role, and record which role reviewed.

Start each reviewer in a fresh context without the parent conversation or, for a hard review, the other reviewer’s findings. Give each the task, scope, authority, fixed revision and evidence listed below; do not pass the implementer’s conclusions as facts. Pass the captured diff from step 1 (inline or as a readable file path) alongside the diff command so read-only reviewers can inspect without unnecessary shell calls. If the host cannot provide fresh context, report that review independence is limited.

**Standards sub-agent prompt** should include:

- The captured diff (inline or readable path), exact diff command, working-tree status when relevant, and commit list. For a staged-slice review, use only the supplied staged paths and fixed point.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The selected depth, reason, any explicit depth constraint, and all step 4 structural checks and scope boundaries. For deep review, include the linked reference's contents; otherwise supply its path so the reviewer can read it if escalation is justified.
- When step 4's workload check applies, include the expected deployment and workload evidence or material assumptions, and its checks for process-local state, check-then-write races, unbounded growth and repeated per-item work. Keep hypothetical future scale separate from demonstrated regressions.
- The brief: "Report, per file/hunk where relevant, (a) incorrect changed behaviour or regressions, including impact on existing callers even without a violated standard or spec line; (b) violations of documented standards: cite the standard (file + rule); and (c) concrete baseline smells or structural problems — especially reinvented repo utilities and speculative helper or alias files: label the heuristic and quote the hunk. Give evidence, practical consequences and a concrete remedy. Distinguish documented violations, demonstrated regressions, and optional improvements; a documented repo standard overrides the baseline. Skip anything tooling enforces. Return final depth and reason, including any escalation. Keep the report under 400 words; prioritize material findings and state any coverage limit rather than silently omitting them."

**Spec sub-agent prompt** should include:

- The captured diff (inline or readable path), exact diff command, working-tree status when relevant, and commit list. For a staged-slice review, use only the supplied staged paths and fixed point.
- The path or fetched contents of the spec.
- The caller's proof plan with observed results, when supplied.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial, including exact field names, formats, signatures, and edge cases; (b) behaviour or files in the diff that weren't asked for (scope creep, unused alias/helper files); (c) requirements that look implemented but where the implementation looks wrong; (d) when a proof plan is supplied, acceptance claims with no proof, a Fail or Skip result, or proof that does not exercise the claim (a test that asserts its own mock, a check on the wrong surface, a build standing in for behaviour). Quote the spec line for each finding. Under 400 words."

A combined reviewer gets both prompts above, writes the Standards report before reading the spec, and returns the two reports separately. If the spec is missing, skip the Spec axis and note this in the final report.

### 6. Aggregate

State the reviewer role and model (and any fallback or `same-model` review with its reason), then the final depth and reason, and present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Within Standards, distinguish blocking findings from optional structural improvements; no optional suggestion changes an otherwise clear review outcome. Do **not** merge or rerank findings across axes, because the two axes are deliberately separate (see _Why two axes_). Report the actual reviewer role only when verified; name a same-model review as such and never present it as cross-model coverage.

End with a one-line summary: blocking findings and optional suggestions per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent. Preserve any scope limitations and concrete follow-up invocation in the report, including unattended calls; the calling workflow applies its existing scope-decision boundary.

Then end the report with one standalone `Routing:` line recording the routing outcome:

```text
Routing: implemented=<role>/<model>@<effort>[,<role>/<model>@<effort>…] reviewed=<role>/<model>@<effort>[,<role>/<model>@<effort>…][ (fallback: <reason>)][ (same-model: <reason>)] rounds=<n> findings=<raised>/<accepted> switches=<none|<summary>> principal=<none|<effort>×<uses>> rework=<none|<summary>>
```

Use the role table's exact model IDs. List every contributing implementing model, including fallbacks and escalations, and, when the reviewer changed between rounds, each distinct reviewer in round order; `switches` names any quota-driven switch (for example `<Lead's model> weekly cap→<its fallback>@<effort>` or `<Reviewer's model> five-hour cap→<Reviewer's fallback>@<effort>`, written with the role table's model IDs), `principal` counts Principal consultations by effort, and `rework` summarises what the accepted findings changed, or `none`. Because `code-review` is read-only, a standalone or per-round review pass emits `rounds=1`, `findings=<raised>/pending` and `rework=none` (with `implemented=unknown` when unknown). When a calling workflow (`implement` or delivery) finishes its review loop and publishes the review report on a PR, that caller owns writing the **single** final `Routing:` line with the review rounds, total findings raised and accepted across the loop, any quota-driven switches and any rework, so each PR carries one routing outcome.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [pstack-show-me-your-work](references/source-methods/pstack-show-me-your-work.md)
- [compound-code-review](references/source-methods/compound-code-review.md)
- [trailofbits-differential-review](references/source-methods/trailofbits-differential-review.md)
