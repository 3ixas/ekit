---
name: prototype
description: "Build a throwaway version to see whether something works, feels right or looks right."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Prototype

A prototype is **throwaway code that answers a question**. The question decides its shape.

## Pick a branch

Write down the decision and the uncertainty to retire, at the top of the prototype, then pick the cheapest form that can answer it. [Prototype experiments](references/prototype-experiments.md) helps with that and with comparing variants fairly.

- **"Does this logic or state model feel right?"** → [LOGIC.md](references/source-companions/LOGIC.md).
- **"What should this look like?"** → [UI.md](references/source-companions/UI.md).
- **"What does this decision do, as Elias will see it?"** (a predict-then-reveal page for a grilling check) → [explanation pages](references/explanation-pages.md). That page follows its own guide instead of the rules below, and is kept once agreed as the build's reference.

Read the branch file before building; it holds the method. The wrong branch wastes the prototype, so ask when the question is ambiguous. If Elias can't be reached, match the surrounding code (a backend module means logic, a page or component means UI) and state the assumption at the top of the prototype.

## Rules for logic and UI prototypes

1. **Clearly throwaway.** A static HTML file lives in its dated design folder, as UI.md describes. In-app code sits beside what it's for, named so that nobody takes it for production. Throwaway routes follow the project's routing convention.
2. **Trivial to run.** A static page or logic demo is one file that opens directly. An in-app one starts with one command in the project's task runner.
3. **No saved data.** State lives in memory. If the question is about a database, use a scratch one or a local file named "PROTOTYPE, wipe me".
4. **No polish.** No tests, no abstractions, and only the error handling it needs to run.
5. **Show the state.** After every action or variant switch, show the full relevant state.
6. **Record the verdict,** the evidence and what's still uncertain, then carry the decision into production through the owning workflow and scope. When a local commit is authorized:
   - **static files kept as design evidence** stay on main in their dated folder, pruned after approval as the interface-design skill's `references/design-surfaces.md` describes;
   - **in-app prototype code** goes on a `prototype/*` branch, never main.

   Leave a pointer on the implementation issue only when that write is authorized. Otherwise give the local path and handoff text in your reply.

## Saved source methods

Open one only when the task needs it: a [fixed picker for flipping between live UI variants](references/source-methods/emil-prototype.md), the [source prototype method](references/source-methods/source-2-skill.md) or the [arena comparison](references/source-methods/source-4-arena.md).
