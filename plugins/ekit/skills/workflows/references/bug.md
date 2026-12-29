# Fix a bug, or something slow

Find the cause before changing anything. Open-ended diagnosis runs on the **Lead**, as the Roles section sets out.

1. **See it fail.** Record the environment, what should happen and what does. Reproduce it, or measure it when it's slow, and keep the result. If you can't, say what evidence is missing rather than naming a cause.
2. **Find the cause.** Narrow it down with logs, data, history and temporary instrumentation. Write explanations that a test could prove wrong, and test the riskiest fact first. After two failed fixes, question the premise before trying a third. For a suspected fault in state or its transitions, use the `app-audit` skill's `references/state-machine-investigation.md` on the affected flow; that doesn't start a whole-app audit. For an intermittent, multi-layer, production-only or repeatedly misdiagnosed fault, read [causal debugging](causal-debugging.md).
3. **Fix the cause,** no wider, loading `implement` before the first edit. Don't stand in for diagnosis with defensive guards or unrelated cleanup. If the right behaviour is a choice, **stop and ask.**
4. **Prove it.** The same steps now pass, nearby cases too, and a test keeps it fixed. Report before and after, and what's still uncertain.
5. **Finish** `implement`'s review and delivery. If it reached real users, say what would have caught it sooner.

Asked only for the cause? Stop after step 2 and report it.

When the Lead can reproduce the failure but still can't isolate the cause, ask a fresh **Principal** child for the diagnosis, its evidence and a verification plan. The fix stays with the Lead or Engineer.

Two upstream methods are kept whole, for when a step above isn't enough: [Matt Pocock's diagnosing bugs](source-methods/matt-diagnosing-bugs.md) and [Compound Engineering's debug](source-methods/compound-debug.md).
