---
name: prototype
description: Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Prototype

A prototype is **throwaway code that answers a question**. The question decides the shape.

## Pick a branch

Before building, name the decision and the uncertainty the prototype must retire, and pick the cheapest form that can answer it; see [prototype experiments](references/prototype-experiments.md), which also covers comparing variants fairly.


Identify which question is being answered, using the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?"** → read [LOGIC.md](references/source-companions/LOGIC.md).
- **"What should this look like?"** → read [UI.md](references/source-companions/UI.md).
- **"What does this decision do, as Elias will see it?"** (a predict-then-reveal page for a grilling check) → read [explanation pages](references/explanation-pages.md). An agreed page is kept as the build's reference, not thrown away.

Read the branch file before building; it holds the method, and building from a summary skips it.

The logic and UI branches produce very different artifacts, so getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

## Rules for logic and UI prototypes

An explanation page follows its own reference instead: it is kept once agreed, and holds each outcome behind a reveal rather than surfacing the state up front.

1. **Throwaway from day one, and clearly marked as such.** A static HTML prototype lives in its dated design folder, as [UI.md](references/source-companions/UI.md) describes. Locate in-app prototype code close to where it will actually be used (next to the module or page it's prototyping for) so context is obvious, but name it so a casual reader can see it's a prototype, not production. For throwaway UI routes, obey whatever routing convention the project already uses; don't invent a new top-level structure.
2. **Trivial to run.** A static HTML prototype or logic demo is a single file that opens directly. An in-app UI prototype starts from one command in the project's task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. Either way, no thinking required to start it.
3. **No persistence by default.** State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on. If the question explicitly involves a database, hit a scratch DB or a local file with a clear "PROTOTYPE, wipe me" name.
4. **Skip the polish.** No tests, no error handling beyond what makes the prototype _runnable_, no abstractions. The point is to learn something fast.
5. **Surface the state.** After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.
6. **Capture it when done.** Record the verdict, evidence and remaining uncertainty. Carry the validated decision into production through the owning implementation workflow and current task scope. Where the prototype lives depends on its kind:
   - **Static direction files** (a UI file or a logic demo kept as design evidence) stay on main in their dated folder when a local commit is authorized, pruned after approval as the interface-design skill's `references/design-surfaces.md` describes.
   - **Code prototypes inside the app** are preserved as a **primary source** on a `prototype/*` branch, out of main, when a local commit is authorized.

   Leave an implementation-issue pointer only when that external write is authorized. Otherwise include the local path and handoff text in the response. Main keeps the validated decision and the cited static files, never throwaway app code.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [source-2-skill](references/source-methods/source-2-skill.md)
- [emil-prototype](references/source-methods/emil-prototype.md): a fixed picker harness for flipping between live UI variants and promoting the winner.
- [source-4-arena](references/source-methods/source-4-arena.md)
