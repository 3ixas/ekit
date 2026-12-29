# Launching from T3 Code

Only when this thread runs in T3 Code, which means `delegate_task` is in its tool list. A Claude app or terminal thread can also see `t3_thread_launch`, through the T3 Code connector, and that doesn't count.

## Open the pickup thread

When Elias approves a handoff and the file is written, call `t3_thread_launch` in the same project with a prompt that asks the new thread to use the pickup skill on the absolute path, then give Elias the thread. Set `modelSelection` using the Roles section for a new thread, even when the predecessor uses a legacy instance. Launch at the project root unless the work belongs in a worktree or the caller names a workspace (worktree, base ref, branch).

Do not launch it before the approval, or when Elias asks to resume elsewhere. When an owning workflow that Elias deliberately requested already authorizes the handoff and launch, such as an `implement` relay or an Engineer's escalation to the Lead, that request is the approval; follow the workflow's title, workspace, retry and reply rules for the launch.

## Settle this thread

Once the file is written, also settle this thread with `t3_thread_organize` (`action: "settle"`, no `threadId`) so the handoff stays its last message; T3 applies it at the end of the turn. Skip settling when:

- Elias wants to keep working in this thread;
- an owning workflow keeps ownership here after a failed launch;
- an escalation stops for Elias without a confirmed Lead thread;
- writing failed and no handoff exists.
