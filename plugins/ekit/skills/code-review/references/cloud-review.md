# Reviews from a cloud thread

The reviewers run on Elias's Mac through the T3 Code connector. This is standing permission to use the connector for reviews, for second opinions as [the roles guide](roles.md) describes, and for the jobs in its Codex delegations table, and for nothing else.

1. Commit, push the branch and open the pull request as a draft. This replaces the review of staged changes, because the reviewer can only see what's pushed.
2. Find the repository's project with `t3_project_list`. Start the review there with `t3_thread_launch`: `runtimeMode` `full-access`, a new worktree from the pushed branch, and the first available model in the roles guide's review order, with its reasoning option set. A routine review is one thread. A hard review is two, Standards then Spec, one after the other; neither sees the other's findings.
3. Brief it as a fresh, read-only reviewer: the pull request link, exact commit, ticket, acceptance criteria and your proof. It must not edit, commit, push, comment or start threads.
4. Wait with `t3_thread_wait`, read the report with `t3_thread_read`, then settle that thread with `t3_thread_organize`. Check each finding against the code before acting on it.
5. After a fix, push and start a new review of the fix and the open findings only.
6. List every finding in the pull request, optional ones included, with what you did about each. Their number must match the raised count on the `Routing:` line. Check that line with this skill's `scripts/check_routing.py`, then mark the pull request ready.

If the Mac or the connector is unreachable, or the repository has no T3 project: do a routine review in a fresh-context subagent on Opus, set explicitly when this thread runs on Sonnet. Record it as a fallback with the reason, and as `same-model` too when Opus built any of the slice. A hard review waits: keep the draft, alert Elias, and schedule your own re-checks with `send_later`, each further apart (30 minutes, then 1, 2 and 4 hours). Start the review once T3 answers and the project is there, or when Elias says the Mac is awake. After the fourth failed re-check, stop and tell Elias what the review is waiting on.

A second opinion uses steps 2 and 4 with the roles guide's model and effort, and needs no push or pull request. Start the worktree from the pushed branch, or from the default branch when nothing is pushed, and put any unpushed changes in the brief. When the question doesn't need a repository, or the repository has no T3 project, launch with `scratch` and put all the evidence in the brief.

A Codex delegation runs the same way as steps 2 and 4, in a T3 thread with that table's model and effort, read-only for a browser check. For an image or a sound, brief it as the roles guide describes. For an image edit, push the original first and start the worktree from that branch. Tell the thread to commit the saved file to a new branch you name and push it; then fetch that branch and inspect the image, or the sound's format and length, here.

Codex's automatic review on GitHub is an extra check and doesn't replace this one.
