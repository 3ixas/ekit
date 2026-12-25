---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **feat(v4): parse input containing reference cycles**
>
> Today a cyclic input is a RangeError, safeParse included, so it isn't even catchable through the result.
>
> Core gains a $ZodMemoizer seam: a container asks the injected memoizer for the object it is about to build into. Classic injects one per container instance; zod/mini injects nothing and links none of this. Core's whole share is one interface, one `_zod` field, one changed allocation line per container, and one line in runChecks. The memoizer is read once at construction, so a schema without one runs exactly the code it runs today, and the JIT emits byte-identical output for it.
>
> Everything else lives in core/memoizer.ts, which nothing references unless a layer asks for it. It registers the real output object before any child is parsed, so a reference back to the same input resolves to it with nothing to copy. The lookup is keyed on (schema, input), which is what makes mutual recursion sound: a node validated against two schemas gets an output per schema. A repeat visit returns without reaching core, which also stops the node's checks running against a half-built value. A cycle closing through a transform throws ZodCyclicError. A schema that cannot re-enter itself removes the interceptor on its first parse.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
