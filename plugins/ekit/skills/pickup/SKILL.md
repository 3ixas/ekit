---
name: pickup
description: "Resume or take over a handoff, PR, branch or agent chat, checking its claims first. Also judge whether an aging PR is still useful."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Pickup

## Outcome

A validated resume plan followed by authorized continuation.

**Is it an aging PR that may no longer be useful, or one to modernize or rebase?** Follow [aging PRs](references/aging-pr.md) instead. Assessing is read-only; updating its branch needs Elias to ask.

## Find the handoff

Before opening a handoff or repository state in an NDA, client or secret-heavy repository, confirm this thread's provider is allowed there, as the Roles section sets out; if not, stop and report rather than reading it.

When given a PR, branch or chat instead of a handoff file, start with that source and read the [inherited-work guidance](references/inherited-pr.md); do not search for an unrelated local handoff. For a handoff file, look in this order and use the first match:

1. A path or URL given with the request.
2. The newest file for this project in the handoff folder the shared or project instructions name (pull first when it is a Git repository) and in `~/.agents/handoffs/<project>/`, the older home, where `<project>` is the main checkout's directory name, which is the same from any worktree (`basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"`), or the current directory's name outside a repository.
3. Legacy locations: files matching `*handoff*.md` (any case) in the OS temporary directory (`$TMPDIR`), newest first, whose file name contains the project name (with dots and spaces read as hyphens). A file that only mentions the project in its content is a candidate to show and confirm, never one to pick automatically.

A handoff whose first line is `Relay: <workflow>` comes from an authorized relay; `implement` defines the contract in its T3 relay reference. Older handoffs name `implement-ticket` or `implement-series`, which are now part of `implement`. When its path was given with the request, follow that workflow's successor-start rules and continue without asking for confirmation unless they find another active owner or live state contradicts the handoff. A relay handoff found only by searching may be stale: confirm it before acting.

A handoff whose first line is `Escalation: <workflow>` is an Engineer handing its ticket to the Lead; the `implement` skill's escalation reference defines the Lead side. When its path was given with the request, follow that Lead side without asking for confirmation: settle the decision or ask Elias when it is his, then resume the named workflow. When its `Routing:` line records `escalation=quota`, it is a quota handover instead: follow that reference's quota continuation, also without asking. One found only by searching may be stale: confirm it before acting.

Say which file you picked and its timestamp. If more than one recent candidate fits, list them and confirm which to use. If nothing is found, say so plainly and list every place you looked. Never start from scratch silently.

## Method

1. Read the selected source and its pointed evidence, then inspect current Git/worktree, issue, and test state relevant to the continuation.
2. Classify the inherited state as clean, diverged, incomplete, or stale. Preserve settled decisions and identify changed assumptions against the live evidence.
3. State the exact next action and continue within the existing authority when the direction remains valid. Done with reconciliation when each material discrepancy is resolved or raised as a concrete decision; continuation then follows the owning workflow.

## Boundaries

Do not repeat all discovery or trust stale checkmarks. Ask only when divergence materially changes direction or risk. Never delete or edit a handoff file.
