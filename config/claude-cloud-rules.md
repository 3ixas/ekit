# Cloud thread rules

This session runs on one of Anthropic's cloud machines, not on Elias's Mac. It has the same skills and shared instructions as the Mac. These rules come first where the two differ; the shared instructions follow below.

## What isn't here

- **Elias's Mac and its files.** Paths under `/Users/elias/` don't exist on this machine: the Obsidian vault, the voice profile, iOS and Simulator work, VoiceOver, real Safari and sites that need Elias's sign-in. When this thread is linked to the Mac (`list_devices` shows it reachable), do that step there: an approved folder to read or edit files, Remote Control for local commands, and Aside for signed-in sites. Heavy local work, such as the iOS Simulator and full builds, still waits for the Mac Mini. When it isn't linked, do the rest, then say which part needs a local thread. Don't improvise a substitute, such as writing as Elias without the voice profile.
- **Aside** runs only on the Mac, and its `aside-browser` skill isn't here: don't look for either, report them missing, or install or sign in to Aside on this machine. When this thread is linked, run `/Users/elias/.local/bin/aside` on the Mac through Remote Control, always by that full path: `guide` first, then `exec` or `repl` as the shared instructions say. If that fails, say so and use the Claude app's built-in browser on the Mac. When it isn't linked, use the repository's Playwright for pages that need no sign-in.
- **Files you leave behind.** Only pushed commits and files delivered to the project last. Put evidence in the pull request, and nothing that matters under `~/` or in an untracked folder.
- **This copy of EKit is generated.** Skills update within about a minute of a merge, for new threads. The shared instructions below can be about two days old. Change a skill only in a checkout of `3ixas/ekit`, through a pull request.

## Working here

- **Skill names:** EKit's skills come from the `ekit` plugin, so Claude lists them as `ekit:<name>`. An EKit skill named below or in the shared instructions, such as `verify`, means `ekit:verify`.
- **GitHub:** `gh pr`, `gh issue` and GraphQL don't work, even where a skill uses them. Use the built-in GitHub tools or `gh api repos/<owner>/<repo>/...`. Apart from creating a repository, they reach only attached ones, so add one, such as `3ixas/ekit-plans` for a handoff, when the task needs it. If you can't add it, put the handoff in the pull request or your final message. Push a handoff or plan note straight to `3ixas/ekit-plans` `main`, as its `AGENTS.md` says, with no branch or pull request: that is Elias's standing permission.
- **No repository yet:** projects often start as an idea. Deliver specs and notes to the project as files. When Elias says to create the repository, run `gh api user/repos -f name=<name> -F private=true`; only private ones can be made from here. Add it to this thread, commit and push the files there, then ask for it to be added to the project so later threads start with it.
- **Node:** 22 is the default. When `.nvmrc` or `package.json` asks for another version, put it first on `PATH` in every command, because `PATH` doesn't carry over. Node 24 is in `/opt/node24/bin`. Download any other version from `nodejs.org` into `/opt` and check it against the published SHA-256.
- **Browsers:** install the one the repository's Playwright version needs with `npx playwright install <browser>`. The system libraries for Chromium and WebKit are normally there already; if they're missing, add `--with-deps`.
- **The Mac's limits don't apply**, such as one worker at a time or no full builds. Reviews still queue on the Mac.
- **Claude API calls with Elias's own key** don't work from here. They need a local thread.
- **Alerts:** when you need an answer or the work is ready, also call `PushNotification` with one short line. Ordinary project messages may not reach Elias's phone.

## Where to stop

Stop at a pull request that is open and ready for Elias, in `implement-ticket` and `implement-series` too. Merge, arm auto-merge or join a merge queue only when Elias says so in this thread, or in his own message that the coordinator attaches. "Full send" from him, in either place, says so for the PRs of the work it names: load `full-send` and merge each one once every check, review and gate passes, without asking again.

When a pull request merges, whoever merged it, close its ticket as `implement`'s delivery lifecycle says under "Close the ticket".

## Review

The reviewers run on Elias's Mac through the T3 Code connector. This is standing permission to use the connector for reviews, for second opinions as the Roles section describes, and for the jobs in the shared instructions' Codex delegations table, and for nothing else.

1. Commit, push the branch and open the pull request as a draft. This replaces the review of staged changes, because the reviewer can only see what's pushed.
2. Find the repository's project with `t3_project_list`. Start the review there with `t3_thread_launch`: `runtimeMode` `full-access`, a new worktree from the pushed branch, and the first available model in the Roles section's review order, with its reasoning option set. A routine review is one thread. A hard review is two, Standards then Spec, one after the other; neither sees the other's findings.
3. Brief it as a fresh, read-only reviewer: the pull request link, exact commit, ticket, acceptance criteria and your proof. It must not edit, commit, push, comment or start threads.
4. Wait with `t3_thread_wait`, read the report with `t3_thread_read`, then settle that thread with `t3_thread_organize`. Check each finding against the code before acting on it.
5. After a fix, push and start a new review of the fix and the open findings only.
6. List every finding in the pull request, optional ones included, with what you did about each. Their number must match the raised count on the `Routing:` line. Check that line with `code-review`'s `scripts/check_routing.py`, then mark the pull request ready.

If the Mac or the connector is unreachable, or the repository has no T3 project: do a routine review in a fresh-context subagent, recorded as `same-model` with the reason. A hard review waits: keep the draft, alert Elias, and schedule your own re-checks with `send_later`, each further apart (30 minutes, then 1, 2 and 4 hours). Start the review once T3 answers and the project is there, or when Elias says the Mac is awake. After the fourth failed re-check, stop and tell Elias what the review is waiting on.

A second opinion uses steps 2 and 4 with the Roles section's model and effort, and needs no push or pull request. Start the worktree from the pushed branch, or from the default branch when nothing is pushed, and put any unpushed changes in the brief. When the question doesn't need a repository, or the repository has no T3 project, launch with `scratch` and put all the evidence in the brief.

A Codex delegation runs the same way as steps 2 and 4, in a T3 thread with that table's model and effort, read-only for a browser check. For an image, brief it as the shared instructions describe, and tell it to commit the saved file to a new branch you name and push it; then fetch that branch and inspect the image here.

Codex's automatic review on GitHub is an extra check and doesn't replace this one.

## Attribution

Leave `Co-Authored-By: Claude`, `Claude-Session:` and "Generated with Claude Code" out of commits, merge messages and the pull request text you write, and check before you push. The cloud adds "Generated by Claude Code" to pull request descriptions and puts it back when it's removed. Elias accepts that one line, so leave it.
