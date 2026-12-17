---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Write a handoff document summarising the current conversation so a fresh agent can continue the work.

Save it as `<project>/<YYYY-MM-DD-HHMM>-<topic>.md` in the **handoff folder**, not the current workspace. The shared or project instructions name that folder; when they name none, use `~/.agents/handoffs/`. When it sits in a Git repository, pull first, commit only this file, push straight to that repository's default branch, and confirm the push: another machine or a cloud thread can't read it until then. If the push fails, say so. `<project>` is the main checkout's directory name, which is the same from any worktree (`basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"`), or the current directory's name outside a repository. `<topic>` is a short kebab-case slug. Create the folder if needed, and never overwrite or delete an earlier handoff.

Include a "suggested skills" section naming which instructions the next agent should load through its available skill mechanism or read as files.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

For an escalation handoff (`Escalation: <workflow>`), include one standalone `Routing:` line naming its cause, using the escalating workflow's format.

End your reply with the path you wrote (absolute on the Mac; from a cloud thread, the pushed file's URL) and the exact resume command in its own fenced code block, so it can be copied in one go from this thread later: `/pickup <absolute-path>` in Claude Code, `$pickup <absolute-path>` in Codex.


## Host note

Every host uses the same handoff folder, so any of them can resume it. Keep the document self-contained: state the goal, settled decisions, authorized scope, current work state, observed checks, unresolved blockers, and exact next action, linking existing artifacts for detail. Do not rely on host-specific commands or hidden chat history. If writing fails because the sandbox denies the folder, say so, write to the OS temporary directory as a fallback (`$TMPDIR` when set, otherwise `/tmp` on Unix; `%TEMP%` on Windows), and report both the failure and the fallback path.

The next two paragraphs apply only when this thread runs in T3 Code, which means `delegate_task` is in its tool list (a Claude app or terminal thread can also see `t3_thread_launch`, through the T3 Code connector, and that doesn't count). In any other thread, stop after the reply above: Elias, or a Claude Project's coordinator, starts the next thread.

In T3 Code, when Elias approves a handoff and the file is written, open the pickup thread: call `t3_thread_launch` in the same project with a prompt that asks the new thread to use the pickup skill on the absolute path, then give Elias the thread. Launch at the project root unless the work belongs in a worktree or the caller names a workspace (worktree, base ref, branch). Do not launch it before the approval or when Elias asks to resume elsewhere. When an owning workflow that Elias deliberately requested already authorizes the handoff and launch, such as an Implement Series or Implement Ticket relay or an Engineer's escalation to the Lead, that request is the approval; follow the workflow's title, workspace, retry and reply rules for the launch.

In T3 Code, once the file is written, also settle this thread with `t3_thread_organize` (`action: "settle"`, no `threadId`) so the handoff stays its last message; T3 applies it at the end of the turn. Skip settling when Elias wants to keep working in this thread, when an owning workflow keeps ownership here after a failed launch, when an escalation stops for Elias without a confirmed Lead thread, or when writing failed and no handoff exists.
