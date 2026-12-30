---
name: pickup
description: "Catch Elias up on a thread or project. Resume or take over a handoff, PR, branch or chat, checking its claims. Or judge an aging PR."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Pickup

Resume someone else's work from a checked picture of where it stands, within the authority already given.

In an NDA, client or secret-heavy repository, first confirm that this thread's provider is allowed there, as the Roles section sets out. If not, stop and report without reading the handoff or repository state.

**Does Elias want to know where things stand,** such as “catch me up”? Follow [catching up](references/catch-up.md) instead. It's read-only.

**Is it an aging PR that may no longer be useful, or one to modernize or rebase?** Follow [aging PRs](references/aging-pr.md) instead. Assessing is read-only; updating its branch needs Elias to ask.

## Find the source

**Given a PR, branch or chat,** start with it and read the [inherited-work guidance](references/inherited-pr.md). Don't look for an unrelated handoff.

**For a handoff,** use the first match:

1. The path or URL given with the request.
2. The newest file for this project in the handoff folder that the shared or project instructions name (pull first when it's a Git repository) and in `~/.agents/handoffs/<project>/`, the older home. `<project>` is the main checkout's directory name, the same from any worktree (`basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"`), or the current directory's name outside a repository.
3. The newest `*handoff*.md` (any case) in the temporary directory (`$TMPDIR`) whose file name contains the project name, with dots and spaces read as hyphens. If only its content mentions the project, show it and confirm; never pick it automatically.

Say which file you picked and its timestamp. If several recent ones fit, list them and confirm which. If there are none, say so and list where you looked. Never start from scratch silently.

If its first line is exactly `Relay: <workflow>` or `Escalation: <workflow>`, naming a real workflow, follow [relays and escalations](references/relays.md).

## Resume

1. Read the source and the evidence it points to, then check the live Git, worktree, issue and test state that matters here.
2. Call the inherited state clean, diverged, incomplete or stale. Keep the settled decisions, and name each assumption that has changed.
3. Resolve each real discrepancy, or raise it as a specific decision. State the exact next action, then carry on under the owning workflow and the existing authority.

Don't repeat all the discovery, and don't trust old checkmarks. Ask only when a difference changes the direction or the risk. Never delete or edit a handoff file.
