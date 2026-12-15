---
name: debug
description: Diagnose and fix unexpected software behaviour through reproduction, causal evidence, root-cause correction, and regression proof. Use when the cause of a bug is not yet known.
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

# Debug

## Outcome

A reproduced failure, supported causal chain, focused correction, and evidence that the failure is gone.

## Method

1. Establish the environment, expected behaviour, and observed symptom. Capture a reproducer and its result; if reproduction is blocked, name the missing evidence rather than asserting a cause.
2. Localize with logs, data, history, and instrumentation. Write falsifiable hypotheses and test the riskiest fact; after repeated failed fixes, revisit the premise before trying another patch.
3. Correct the supported cause within scope. Re-run the reproducer, check relevant sibling cases, and report before/after evidence and remaining uncertainty.

For a suspected state or transition failure, use the state-machine investigation method: find the installed `app-audit` skill bundle and read its `state-machine-investigation.md` file in its references directory within the affected flow; this does not start a whole-app audit.

Read [references/causal-debugging.md](references/causal-debugging.md) for intermittent, multi-layer, production-only, or repeatedly misdiagnosed failures.

When the Lead can reproduce the failure but still cannot isolate the cause, ask a fresh **Principal** child at `high` for the diagnosis, its evidence and a verification plan, as the Roles section of the shared instructions sets out; the fix stays with the Lead or Engineer.

## Boundaries

Do not replace diagnosis with defensive guards or unrelated cleanup. State inaccessible evidence precisely.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [matt-diagnosing-bugs](references/source-methods/matt-diagnosing-bugs.md)
- [pstack-poteto-mode](references/source-methods/pstack-poteto-mode.md)
- [compound-debug](references/source-methods/compound-debug.md)
- [source-4-skill](references/source-methods/source-4-skill.md)
