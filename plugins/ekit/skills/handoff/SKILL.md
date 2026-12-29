---
name: handoff
description: "Write a handoff so that another agent can continue this work."
argument-hint: "What will the next session be used for?"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Handoff

Write a document that lets a fresh agent carry on without this conversation. If Elias said what the next session is for, shape it around that.

## Write it

- State the goal, the settled decisions, the authorized scope, where the work stands, the checks you observed, what blocks it, and the exact next action.
- Name the skills the next agent should load, under "Suggested skills".
- Link existing artifacts (specs, plans, ADRs, issues, commits, diffs) instead of repeating them. Don't rely on host-specific commands or hidden chat history.
- Leave out all sensitive information, such as API keys, passwords, confidential figures and personal details.
- An escalation handoff (`Escalation: <workflow>`) also has one standalone `Routing:` line naming its cause, in that workflow's format.

## Save it

Save it as `<project>/<YYYY-MM-DD-HHMM>-<topic>.md` in the handoff folder that the shared or project instructions name, or `~/.agents/handoffs/` when they name none. Never save it in the current workspace.

- `<project>` is the main checkout's directory name, the same from any worktree (`basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"`), or the current directory's name outside a repository. `<topic>` is a short kebab-case slug.
- Create the folder if needed. Never overwrite or delete an earlier handoff.
- When the folder is in a Git repository, pull first, commit only this file, push straight to the default branch and confirm the push, because other machines and cloud threads can't read it until then. If the push fails, say so.
- If the sandbox denies the folder, write to the temporary directory (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) and report both the failure and the path.

## Finish

End your reply with the path (absolute on the Mac; the pushed file's URL from a cloud thread) and the resume command in its own fenced block: `/pickup <path>` in Claude Code, `$pickup <path>` in Codex.

Then stop: Elias, or a Claude Project's coordinator, starts the next thread. Only in T3 Code, which means `delegate_task` is in this thread's tool list, follow [launching from T3 Code](references/t3-code.md).
