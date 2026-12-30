# Reviewers from a local Claude thread

Use this in a Claude thread on Elias's Mac that runs outside T3 Code: the Claude app, Claude Code Desktop or a terminal. Such a thread has no `delegate_task`, but a session signed in to claude.ai has the T3 Code connector, whose tools end in `t3_thread_launch`, `t3_thread_wait`, `t3_thread_read`, `t3_thread_organize` and `t3_project_list`. Load them with the host's tool search if they aren't listed.

A thread inside T3 Code uses `delegate_task` instead. A cloud thread follows [reviews from a cloud thread](cloud-review.md).

The reviewer runs on the same Mac, so it can read your worktree and staged changes. Nothing needs to be pushed first.

1. **Save the evidence** outside the repository: the diff the skill captured, the exact command that produced it, and `git status --short`. Note the worktree's absolute path and the fixed point too. Leave the reviewed files alone until the review is back.
2. **Find the project** with `t3_project_list`, matching the repository's path or name, and keep its `projectId`.
3. **Start the reviewer** with `t3_thread_launch`:
   - `projectId`: the project from step 2;
   - `title`: `Review: <slice>`;
   - `modelSelection`: the instance, model and reasoning option the [roles guide](roles.md)'s review order gives, with the reasoning option always set, for example `{"instanceId": "antigravity", "model": "gemini-4-neon", "options": {"thought_level": "medium"}}`;
   - `runtimeMode`: `full-access`;
   - `workspaceStrategy`: `existing_worktree` with your worktree's path, or `root` when you work in the project's main checkout. Never `worktree`: a new checkout leaves out uncommitted changes.
   - `message`: the reviewer brief from the skill's "Start the reviewers" step, plus the saved files, worktree path and fixed point noted above. Say that it is a read-only review: no edits, staging, commits, pushes, comments or new threads.

   A routine review is one thread with both briefs. A hard review is two threads, run one after the other on this Mac; neither sees the other's findings.
4. **Wait** by calling `t3_thread_wait` again each time it times out, then read the whole report with `t3_thread_read`. If the thread is waiting for an approval or an answer, tell Elias and link it.
5. **Check that the review changed nothing:** rerun the same diff command and `git status --short`, and compare both with the saved copies.
6. **Settle the reviewer's thread** with `t3_thread_organize` once you have the report, so it doesn't stay in Elias's T3 inbox.

A re-review starts a new thread with the fix-only brief.

If a model is capped or unavailable, move to the next one in the review order. If the connector is missing or failing, T3 Code isn't running, or the repository has no T3 project, tell Elias what to fix. Then, for a routine review, go ahead in a fresh-context native subagent on Opus, set explicitly when this thread runs on Sonnet. Record it as a fallback with that reason, and as `same-model` too when Opus built any of the slice. A hard review waits for the T3 reviewers, with its PR kept as a draft, unless Elias says to go ahead without them.
