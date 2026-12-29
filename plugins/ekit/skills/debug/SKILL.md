---
name: debug
description: "Find and fix the cause of a bug or slowdown when the cause isn't known."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Debug

## Outcome

A reproduced failure, supported causal chain, focused correction, and evidence that the failure is gone.

## Method

1. Establish the environment, expected behaviour, and observed symptom. Capture a reproducer and its result; if reproduction is blocked, name the missing evidence rather than asserting a cause.
2. Localize with logs, data, history, and instrumentation. Write falsifiable hypotheses and test the riskiest fact; after repeated failed fixes, revisit the premise before trying another patch.
3. Correct the supported cause within scope. Re-run the reproducer, check relevant sibling cases, and report before/after evidence and remaining uncertainty.

For a suspected state or transition failure, use the state-machine investigation method: find the installed `app-audit` skill bundle and read its `state-machine-investigation.md` file in its references directory within the affected flow; this does not start a whole-app audit.

Read [references/causal-debugging.md](references/causal-debugging.md) for intermittent, multi-layer, production-only, or repeatedly misdiagnosed failures.

When the Lead can reproduce the failure but still cannot isolate the cause, ask a fresh **Principal** child for the diagnosis, its evidence and a verification plan, as the Roles section of the shared instructions sets out; the fix stays with the Lead or Engineer.

## Boundaries

Do not replace diagnosis with defensive guards or unrelated cleanup. State inaccessible evidence precisely.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [matt-diagnosing-bugs](references/source-methods/matt-diagnosing-bugs.md)
- [pstack-poteto-mode](references/source-methods/pstack-poteto-mode.md)
- [compound-debug](references/source-methods/compound-debug.md)
- [source-4-skill](references/source-methods/source-4-skill.md)

Role: this skill's phases call for the Lead. If this thread runs another role's model, name the role once and offer to switch; switch only on Elias's yes.
