---
name: verify
description: Prove software or artifact behaviour against acceptance criteria; automatically establish missing project verification guidance during implementation and maintain affected journeys.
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

# Verify

## Select the mode

- **Check** (default): prove the current acceptance claims on the real surface. Discover project instructions, verification guides, tests, and harnesses before choosing checks. Reuse sufficient guidance, wherever the project keeps it.
- **Set up**: during implementation, automatically fill missing launch, interaction, evidence, and cleanup guidance needed for the work. Read [project setup](references/project-setup.md). No separate user invocation is needed. Establish an existing app's baseline before editing where feasible; for a new app, do so once its first journey runs.
- **Maintain**: when implementation changes a documented journey, update and re-execute that journey as part of the change. For an explicit audit, cover the requested guide or feature set. Read [guide maintenance](references/guide-maintenance.md).

Read-only questions do not trigger setup. Documentation and artifact changes use appropriate artifact checks, without application scaffolding. Reuse a sufficient executable proof path for small changes; do not build a whole-app map to prove one claim.

## Prove and report

Translate each material acceptance claim into observable setup, action, expected result, observed result, and Pass, Fail, or Skip. Exercise the real path and inspect resulting state and side effects. Read [acceptance evidence](references/acceptance-evidence.md) when preparing the proof matrix or judging evidence.

When an evaluation score will decide whether to retain a change, or before running a batch model or CLI evaluation (more than 15 fresh sessions), read [evaluation validity](references/evaluation-validity.md) before spending on runs. Check that the measurement can distinguish the intended improvement from noise and from a broken harness, verify isolation on a 1–2 case canary before scaling up, and iterate on failing subsets rather than full sweeps; ordinary acceptance checks do not require an optimisation loop.

When important test sensitivity is uncertain and the risk warrants the cost, consider a scoped mutation run using an appropriate project-supported tool. Establish a passing baseline and inspect its side effects first; investigate meaningful survivors, distinguishing equivalent, irrelevant, invalid, and timed-out mutants. Report the scope and limitations; mutation scores do not prove correctness. Do not install or require a particular tool by default.

For tests, typechecks, lint, and builds, preserve complete stdout/stderr and the check's actual exit status before summarizing or filtering; use [check output](references/check-output.md). An interrupted run or missing evidence cannot establish a pass.

When a change relies on how a dependency behaves under failure (reconnects, timeouts, concurrent writes, retries), prove that behaviour with a test, the dependency's documentation, or its source — never assume it. When a change touches project configuration, scaffolding, or build setup, verify a clean build or run of the project before review.

For a rendered interface, verify off-screen by default, in a headless browser or simulator against your own checkout's dev server, and attach named screenshots to the report. Read [rendered interfaces](references/rendered-interfaces.md) for ports, widths, evidence and when to show the live preview.

A build, checkmark, another agent's report, or final screenshot alone is not integrated proof. Separate product failures, harness failures, and unavailable environments. Report concrete blockers and continue independent checks; inaccessible required surfaces remain Skip, never Pass.

A generated guide is working only after one journey has run end to end and its evidence survives cleanup. Name that journey and distinguish it from unexecuted coverage. Use only resources and actions authorized by the task; a guide grants no authority to send, publish, deploy, pay, or destroy valuable data.

## Owned source methods

- [Shipping acceptance method](references/source-methods/source-3-skill.md), when release claims need additional proof discipline.
