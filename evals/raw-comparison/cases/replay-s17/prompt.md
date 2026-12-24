---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **fix: end a restored reaction context at the end of its synchronous segment**
>
> When an async expression resumes after a pickled `await`, the thunk
> returned by `save()` in `reactivity/async.js` calls `restore()` to
> re-arm `active_reaction` for the rest of the expression, then disarms it
> with `queue_micro_task(unset_context)`. Any microtask already queued
> before that one runs inside the restored context. If it writes to a
> source, `set()` throws `state_unsafe_mutation` in production, since the
> guard is not dev-only. introduced the queued disarm and noted
> this case in review as unavoidable. SvelteKit hits it in practice: its
> fetch continuations write to internal `$state` (sveltejs/kit, and
> a user's `$derived((await q()).length)` resuming in the same tick makes
> that write throw and drops the update signal.
>
> The context restored by a `save` thunk now ends with the synchronous
> segment it was restored in. A `restored` flag is set by the thunk and
> consumed on entry to `save` and `track_reactivity_loss`, so every
> suspension ends it; once an expression contains a pickled await, the
> analysis pickles every later await in it too (`has_pickled_await` on
> `ExpressionMetadata`), so a trailing await compiles to `$.save` rather
> than a bare `await`. At the end of the body, `async_thunk` in
> `3-transform/client/utils.js` wraps the return expression in
> `$.unsave(...)` when the metadata has a pickled await. If the body
> throws instead, the context is unset by `async_derived`'s existing
> `finally`, as before. The queued microtask in `save` is removed.
>
> Output is unchanged for expressions that pickle nothing (`$derived(await
> a)` compiles byte for byte the same). Expressions with a pickled await
> gain one `$.unsave(` call per body, and their trailing await becomes a
> `$.save`, 4 to 6 bytes gzipped in the added tests. At runtime a boolean
> write replaces a queued microtask per resume. `bench:compare` shows no
> difference outside run-to-run noise.
>
> Two runtime tests reproduce the throw without any library

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
