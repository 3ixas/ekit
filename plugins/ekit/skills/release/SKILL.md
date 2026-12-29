---
name: release
description: "Prepare a release, deployment or publication. Carrying it out needs Elias's yes. Also logs, metrics, traces, alerts and runbooks for something live."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Loading this skill grants no additional action authority.

# Release

**Logs, metrics, alerts or runbooks for something live?** Follow [observability](references/observability.md). It releases nothing.

## Outcome

The intended revision reaches the authorized target with verified readiness and post-release evidence.

## Method

Resolve exact branch, commit, artifact, environment, and authority; use `gh pr`, `gh release`, or `gh api` for GitHub state with the exact repository; review diff and repository template; gather required checks and real-surface proof; assess migrations, security, [observability](references/observability.md), and rollback; execute only authorized external actions; re-read resulting state.

## Boundaries

Preparing needs no request: gather evidence and keep drafts local. Edit, commit or push only where the task already allows it. Readiness never grants merge, deploy, publish, tag, or message authority. Stop at the first unverified item in a release stack.

Prefer `gh`/`gh api` for structured GitHub release and PR operations; use another supported capability when it is materially better or the CLI is unavailable. Run it in a host/keyring-enabled context when the sandbox cannot see the macOS keyring; a sandbox-only invalid-token or connection result is not enough to declare the CLI unauthenticated. If no supported capability can perform the authorized operation, preserve prepared artifacts and report the exact blocker.

Write pull request bodies with the `pr` skill.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [source-2-skill](references/source-methods/source-2-skill.md)
