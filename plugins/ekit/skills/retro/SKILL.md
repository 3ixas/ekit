---
name: retro
description: "Review sessions for lessons, repeated faults, preferences and filed complaints, or update EKit for a new model."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Suggest evidence-backed improvements to future runs in three areas: the target repository's environment and workflow, EKit skills and shared instructions, and reusable user preferences. Every retro except a routing or complaint review:

- reads the `skill-authoring` skill's `references/writing-for-agents.md` before proposing anything;
- opens its report with exactly which sessions or sources it read, the window covered, and what was missing or partial, ahead of any candidate;
- numbers its candidates, and gives each one its evidence, change, `Scope:` (`repo-local`, `EKit` or `personal`) and destination;
- writes nothing lasting until the candidate is approved, with the exceptions in step 6.

Pick the branch first:

- **EKit retro:** skip step 3 and any repo-local boilerplate.
- **Learn from corrections, or prune preference guidance:** steps 1 and 2, then 5 to 7.
- **A model in the role table has a new version, or EKit is checked against a new model:** [new-model update](references/new-model-update.md) replaces steps 2 to 5.
- **Which model fills which role:** [routing review](references/routing-review.md) replaces all the steps.
- **Check the complaints agents filed,** weekly or when asked: [complaint review](references/complaint-review.md) replaces all the steps.
- **Time or compute wasted across one project's agent history, or turning repeated agent mistakes into tests:** the Tool-call speed, Compute or Evals check in the `workflows` skill's `references/improve-a-project.md` replaces all the steps. Follow its rules first, including asking before reading history.
- **Anything else:** every step.

## Steps

1. Read the `skill-authoring` skill's `references/writing-for-agents.md`.

2. Read the primary sources, defaulting to the current session. For several sessions or a periodic EKit retro, use the conversation history, thread reads, local transcripts or PR `Routing:` outcomes the host gives you. Read the named PRs' review findings when the request points at PRs.

3. Look for candidates in the repository's environment:

   - **Navigation:** the agent took long to find something, or files depend on each other invisibly. Would a pointer help?
   - **Automated checks:** a check could have caught the mistake. Read the repo's own check command and CI first, because an existing check that's unwired or broken is the finding. A repo where neither a pre-commit hook nor CI runs its lint, typecheck or tests is itself a finding.
   - **Repeated review findings:** the same finding in two or more PRs. Propose a lint rule, test or CI check instead of another written reminder, and cite each PR. If no deterministic check can catch it, say why and propose the narrowest reviewer rule.
   - **Coding standards:** the reviewer missed something. A **mechanical** violation (a syntax pattern, banned API, import shape or file location) always gets a deterministic check, in whichever form the repo makes cheapest. Keep `CODING_STANDARDS.md` for **judgement calls** no check could make. Remove or clarify rules too.
   - **Steering files:** repo-specific instructions in a large `AGENTS.md` that belong in coding standards or checks, and instructions that change nothing the agent does. Gaps in EKit's shared instructions belong in step 4.
   - **Tool economy:** an expensive call, or a token-hungry CLI or MCP.
   - **Information access:** something crucial wasn't available, such as dev server logs or read-only access to a service.
   - **Altitude:** the task was one instance of recurring work. Name the outcome an agent could own, the missing evidence or tools, the bounded authority it needs, and one concrete setup change. Keep authorised local diagnosis and fixes apart from release authority. A recommendation creates no monitoring, permissions or external action.

4. Inspect how **EKit** performed: routing and triggers, skill behaviour, handoffs, shared instructions, delegation friction and recurring gaps. When any friction appears, or an EKit retro was asked for, read [EKit and skill improvements](references/ekit-improvements.md) and inspect the source by its rules before proposing anything, so a missing rule isn't confused with one that's hard to find, conflicting, bloated or unsynced. If there's no finding, say so briefly.

5. When corrections or confirmed reusable choices appear, read [learning from corrections](references/learning-from-corrections.md) and include the preference candidates it supports, or use its pruning method when that was the request. If there's no reusable evidence, say so; never manufacture a rule.

6. Present the candidates in order of consequence: evidence, proposed change with files and sections, reason, scope (`repo-local`, `EKit` or `personal`) and destination, plus unresolved questions, conflicts and useful skipped items. In an EKit retro, number only EKit items; name any other observation in one line with why it's excluded, and draft no fix for it. Settle inferred reasons and scope conflicts, and confirm which proposals are approved, before anything is saved. Reuse approval already given. Asking for a retro authorizes recommendations only, not durable writes, EKit edits, issues, PRs or syncs. The exceptions are Elias's private taste note, as [learning from corrections](references/learning-from-corrections.md) says, and the complaints an EKit delivery files, as the `implement` skill's complaints reference says.

7. Apply only approved items, through their owners. EKit changes follow the worktree, issue and privacy rules in [EKit and skill improvements](references/ekit-improvements.md), through `skill-authoring`; never edit generated runtime copies. Personal writing context and personal knowledge go through the user's own writing and notes skills when installed; otherwise propose where to keep them. Show the diff and run any new check against the codebase. Report existing violations; don't fix application code or weaken enforcement as part of a retro. External actions need their own authority.

## Where a rule belongs

The implementing agent carries the most context: exploring, writing and debugging. The reviewer gets a focused diff, so coding standards are the reviewer's job.

- `CLAUDE.md` / `AGENTS.md` load into every agent's context. Use them sparingly, mostly for pointers.
- `CODING_STANDARDS.md` is read during review. Past 1,000 lines, point from it to docs.
- Docs are references other files point to. Look for an existing one first.
- Repo skills hold project workflows. Follow the `skill-authoring` skill's `references/writing-for-agents.md`; their descriptions load into every context.
- EKit (`skills/` and `config/AGENTS.md` in its canonical repository) is for defects in EKit, and for workflows or preferences backed by evidence from several projects.
