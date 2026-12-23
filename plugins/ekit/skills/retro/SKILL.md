---
name: retro
description: "Review one or more sessions for environment, workflow, EKit skill and shared-instruction improvements, and reusable user preferences; learn from corrections or prune preference guidance; turn repeated review findings into checks; update EKit for a new model version. Use the relevant design, writing or engineering skill to change the work itself, or skill-review for external skill intake."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Suggest evidence-backed improvements to future runs across three areas: the target repository's environment and workflow, EKit skills and shared instructions, and reusable user preferences. A focused request to review sessions for EKit improvements runs the EKit branch directly without repo-local boilerplate; a focused request to learn from corrections or prune preference guidance runs that branch without a full environment review. When a model in the role table gets a new version, or the user asks to check EKit against a new model, follow [new-model update](references/new-model-update.md) instead of Steps 2 to 5, then present and apply through Steps 6 and 7. For a review of which model fills which role, follow [routing review](references/routing-review.md) instead of all the steps below.

## Steps

1. Load `writing-for-agents` through the host's available skill mechanism, or read its installed `SKILL.md`, for the instruction-writing method.

2. Read the primary sources for the specified session(s), defaulting to the current one. Use the host's available conversation history, thread list/reads, local transcripts, or PR `Routing:` outcomes when multiple sessions or a periodic EKit retro are requested and accessible, and the named PRs' review findings when the request points at PRs. Before proposing, state exact coverage: which sessions or sources were read (and the window covered when multi-session) and anything missing, partial, or inaccessible rather than claiming every turn or session was reviewed.

3. Look for repo-environment candidates in these categories (skip for a focused EKit-only retro or a focused correction/pruning request):

- **Navigation**: how easy was it for the agent to find the right files? Are there hidden dependencies between files? Would a **navigation pointer** make it easier? _Use when_ the session took a long time to find a piece of information.
- **Automated checks**: are there automated checks that could catch errors the agent made? Linting, typing, tests, filesystem linters? Read the repo's own check command first (its `package.json`/build-tool `lint`/`check` scripts, its CI workflow), so a check that already exists but sits unwired or silently broken is the finding, not a reinvention. A repo with no **guardrail** (no pre-commit hook and no CI job running its lint/typecheck/test command) is itself a finding: an un-linted repo is a standing missed opportunity, not a neutral default. _Use when_ the agent made a mistake an automated check could have caught, or the repo has no guardrail at all.
- **Repeated review findings**: when the same review finding recurs in two or more PRs, propose a lint rule, test or CI check that catches it instead of adding another written reminder to `AGENTS.md`, `CODING_STANDARDS.md` or a skill. Cite each PR. If no deterministic check can catch it, say why and propose the narrowest reviewer rule instead. Building the check needs the user's yes, like any other candidate. _Use when_ the PRs or review reports read show the same finding more than once.
- **Coding standards**: should the **reviewer agent** be given a new rule to enforce? Should an existing rule be removed or clarified? Classify the violation first: a **mechanical** one (a fixed syntactic pattern, a banned API, an import shape, a file-location rule) gets a deterministic check, full stop: a custom rule in the repo's own linter, a new pre-commit hook, or a new CI job, whichever the repo's language and existing guardrail make cheapest. Default to building the check over writing the rule. Reserve `CODING_STANDARDS.md` for genuine **judgement calls** (cross-file consistency, "matches the surrounding style," anything no guardrail could ever substitute for). _Use when_ the reviewer agent failed to catch a mistake.
- **Global AGENTS.md**: are there repo-specific steering instructions that should move out of `AGENTS.md` into coding standards or automated checks instead? _Use when_ the repo or global `AGENTS.md` is particularly large. (Gaps or conflicts in EKit's shared instructions belong in Step 4.)
- **Tool economy**: did the agent make expensive tool calls that could be streamlined? Is there any custom tooling (CLI's, MCP's) that is particularly token-inefficient? _Use when_ the agent made an expensive tool call.
- **No-ops**: look for instructions in steering files that don't modify the agent's behavior. _Use when_ the steering files are large and unwieldy.
- **Information access**: look for opportunities to increase the agent's access to information. Teeing dev server logs, readonly access to third-party services. _Use when_ a crucial piece of information was not available to the agent.
- **Altitude**: when this task is an instance of recurring work, name the recurring outcome an agent could own, the missing evidence or tools, the bounded authority needed, and the specific setup change that would reduce repeated human intervention. For example, keeping an app crash-free needs accessible crash reports, versions mapped to commits, and a reproducible environment; distinguish authorised local diagnosis and fixes from release authority. Recommend a concrete setup change using the session's evidence. A recommendation does not create monitoring, change permissions, or authorise external actions. _Use when_ the user handed the agent one instance of a recurring kind of work.

4. Inspect how **EKit and its skills** performed during the session(s) (routing and triggers, skill behaviour and workflow handoffs, shared instructions, role/delegation friction, and recurring capability gaps). Read [EKit and skill improvements](references/ekit-improvements.md) whenever any EKit friction appears or the user asks for an EKit retro, and follow its source-inspection rules before proposing changes so findings distinguish missing rules from undiscoverable, conflicting, bloated, or unsynced ones; if there is no EKit finding in a normal retro, say so briefly.

5. When corrections or confirmed reusable choices appear, read [learning from corrections](references/learning-from-corrections.md). Include evidence-backed preference candidates alongside environment and EKit findings (subject to Step 6's scope filter in a focused EKit retro). For a focused pruning request, use that reference's pruning method instead. If there is no reusable preference evidence, say so briefly; do not manufacture rules.

6. Present numbered candidates in order of consequence, with the evidence, proposed change (naming concrete files/sections), reason, scope (`repo-local`, `EKit`, or `personal`) and destination. In a focused EKit retro, limit numbered candidates to EKit items and keep skipped repo-local or personal items to a brief exclusion naming only the observation and why it falls outside EKit's scope — do not draft repo-local fixes or request repo-local edits. Include unresolved questions, conflicts and useful skipped items without empty sections. Before persistence, resolve inferred reasons and scope conflicts and confirm which concrete proposals are approved; reuse existing approval without asking again. Elias's private taste note is the one exception, as [learning from corrections](references/learning-from-corrections.md) says. Otherwise a Retro request alone authorizes recommendations, not durable writes, EKit edits, issue filing, PRs, or syncs.

7. Apply only approved items through their existing owners. For approved EKit changes, follow the worktree, issue, and privacy handoff rules in [EKit and skill improvements](references/ekit-improvements.md) through `skill-review` and `skill-authoring` — never edit generated runtime copies. Use `writing` for personal writing context and `obsidian` for personal knowledge. Show the resulting diff and check added guardrails against the codebase. Report existing violations; do not fix application code or silently weaken enforcement as part of preference capture. External actions still need their own authority.

## Reference

### Implementation vs Review

Remember that all work goes through two stages: implementation and review. The implementation agent has the most **context pressure**. They are responsible for exploration, writing code, and debugging failures.

The review agent receives a focused diff and usually has less implementation context to hold. It must still inspect the source and evidence needed to verify its findings; it often does not need to write code or debug.

This means that the review agent should be responsible for imposing coding standards, not the implementation agent.

### Files

You have access to several files in the repo and EKit:

- `CLAUDE.md`/`AGENTS.md`: these files are pushed to the context window of any agent working in this repo. They should be used incredibly sparingly, usually only for **navigation pointers** to other files.
- `CODING_STANDARDS.md`: this file is read during review, not implementation. Add **navigation pointers** to docs folders if the standards file gets more than 1,000 lines long.
- Docs: use docs as references files, pointed to by other files. Look for existing docs before writing new ones.
- Repo skills: use repo-local skills for project-specific workflows or references (since their description goes into the agent's context window). Follow `writing-for-agents`.
- EKit (`skills/` and `config/AGENTS.md` in the canonical EKit repository): use for defects in existing EKit skills/instructions and for cross-project workflows or preferences backed by cross-project evidence. Never edit generated runtime copies.
