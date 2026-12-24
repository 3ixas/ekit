---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **agentHost: wait for provider catalog migration before restoring a session**
>
> * agentHost: wait for provider catalog migration before restoring a session
>
> On Agents Window startup after an update, a restored session could show a
> persistent "Couldn't open session / Session not found on backend" error even
> though the session existed and loaded fine after navigating away and back.
>
> `AgentService.listSessions()` waits for each provider's registration-time
> catalog migration via `_awaitInitialProviderMigration()`, but
> `restoreSession()` did not. A restored editor subscribes during startup and
> triggers `restoreSession()` while the provider's initial catalog migration is
> still in flight; the provider's `getChatMetadata()` returns `undefined`, and
> `_restoreSessionState()` threw a false `AHP_SESSION_NOT_FOUND` that the client
> baked into synthetic chat history until re-subscription.
>
> Give restore the same gate:
>
> - Extract `_awaitInitialProviderMigrationForProvider(provider)` (reusing the
>   existing compare-and-replace single-flight retry) and refactor the aggregate
>   `_awaitInitialProviderMigration()` to delegate to it.
> - In `_doRestoreSession`, after the early tombstone check, await the session
>   provider's initial migration, then re-check the tombstone before the
>   registry/metadata work so a session deleted during the (potentially long)
>   wait is not resurrected.
> - Classify the outcome truthfully: `_restoreSessionState` throws
>   `AHP_SESSION_NOT_FOUND` only when the catalog was ready (a genuine miss),
>   otherwise `JSON_RPC_INTERNAL_ERROR`, so a still-unavailable catalog is never
>   reported as a missing session.
>
> Adds regression tests covering: waits-for-migration, delete-during-wait,
> genuinely-missing-after-migration, unavailable-catalog-is-internal-error, and
> provider specificity.
>
> Fixes
>
> * agentHost: classify restore metadata miss from an authoritative signal
>
> Address PR review feedback on:
>
> - A metadata miss on restore is now treated as authoritative absence only
>   when the provider catalog was readable this run AND the registry has no
>   record of the session. A miss for a registered (known) session, or while
>   the catalog was unavailable, is reported as a transient internal error
>   rather than a

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
