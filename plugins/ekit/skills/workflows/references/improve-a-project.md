# Look for improvements in a project

Nine checks that look across a whole project for waste nobody has reported. Run the one Elias names. If he names none, list the nine in a line each, recommend one or two for this project with the reason, and wait.

**Noticed a sign during other work?** At the end, suggest the one check that fits in a line, with what you saw: "CI took 14 minutes on each of the three pushes here. Want me to run the CI check?" Say it once in a thread, only for something this work showed you, and start nothing until he says yes.

## Rules for every check

1. **Look first.** Change nothing until he has picked from the list.
2. **Measure.** Give every finding a number from this project and the command or source behind it. Label an estimate as one.
3. **Try to prove it wrong.** Argue that each finding is needed or mistaken, checking config, entry points, build scripts, dynamic loading, docs and tests, not only imports. Give the medium and high-risk ones to one fresh agent with the same job. Drop what doesn't survive.
4. **Report one ranked list,** ten items at most: the gain, the risk (high, medium or low), the proof, what was dropped, and any real bug met on the way. If nothing is worth doing, say so and stop.
5. **Build only what he picks,** through `implement`: one focused pull request per win, reviewed as its real size and risk require, with before and after numbers taken the same way, and the check's name on the first line of its description. Picking one is the request for it, so it merges as `full-send` describes. Anything that changes how billing, sign-in or stored data works, or deletes data, waits for its own yes.
6. **Stop** at the agreed time, or after two passes in a row that find nothing.
7. **Agent history is private.** Before reading any, name the folders, dates and number of sessions, and wait for his yes. Read only this project's sessions, and client or NDA work only when its terms allow this provider. Report counts and short summaries. Transcript text, secrets and private names never go in a pull request, issue, test or public repository. Local history leaves out work done in cloud threads, so say what it misses.

## The checks

**Compute.** From agent history, find where work was held up by CPU, memory or too much running at once, and what in the code or way of working causes it. Rank by compute saved.

**Tool-call speed.** From agent history, add up the time spent waiting on builds, tests, installs, searches, servers and network calls. Rank by total time, not the slowest single call. For each, say what would make it faster or unnecessary. Run it with Compute when he wants both, because they read the same history.

**Performance.** Measure startup, rendering, network, database, memory and background work, then repeat under the worst realistic conditions: lots of data, a weak or lost connection, old hardware. On the busiest paths, look for async calls that wait for each other without needing to. Run them together only when neither uses the other's result, order doesn't matter, rate limits and connection pools can take it, and errors behave the same.

**Cost.** Look for chatty or over-fetching queries, results worth caching, oversized responses, excess logging and scheduled jobs with no reader. Check the real bills and usage, and say at once which you can't see. Give each saving as money a month or time a request.

**Code quality.** Read every source and test file, and say so if you couldn't. Look for tests with no way to fail, pass-through wrappers, comments that only restate the line below, compatibility code with no users left, guards against impossible states, and duplicated logic. Count each line once.

**Tests.** Measure the suite's time, CI time, and how often CI fails for no good reason, repeating the suite enough to show the flaky ones. Keep every test that caught a real mistake in the last 30 days. Sort the rest into keep, trim and delete, where delete means it has no way to fail, covers what the type checker or framework already guarantees, or only confirms that old code is absent. He approves the delete list before the pull request. Then break the code on purpose in a few places to show that the remaining tests notice, and undo each break before committing.

**CI.** Take each step's median time over recent successful runs, and work on the longest chain of steps. Consider parallel checks, sharing tests between machines by recorded time, caching, and running only the tests a change can affect. Before relying on affected tests, compare them with full runs on past changes, and keep a full run on the main branch. Give the time and money saved over 30 days. Use `ci` for every workflow change. A faster paid runner needs his yes: give its price and the access it wants.

**Issues and pull requests.** Read every open one in full against the current code, recent commits and closed items. Suggest closing what's fixed, duplicate, stale, out of scope or too small to matter, and leave alone anything a maintainer touched in the last 7 days. Before closing any, show the totals, 20 examples including the least certain, and 3 sample comments. Once he approves, check each for new activity just before closing it, and leave a short reason that says it was an automated pass and will be reopened if wrong. This summary replaces the ten-item list. Follow `triage` for labels, the comment's opening line and recording rejected requests in `.out-of-scope/`. End with the ones he should look at first.

**Evals from real failures.** From agent history, review comments and filed complaints, list the repeated agent mistakes that cost most. For up to three he picks, recreate each as a small test with the same instructions, skills and tools, using invented data, and show that it fails the way it really did before changing anything. Raising the score afterwards is a `hill-climb`, which needs his request or a time limit he has already set. A fault in EKit itself goes to `retro`.

Adapted from [Theo Browne's prompts](https://x.com/theo/status/2136193752117252340), with [Dylan's async check](https://x.com/_dylanga/status/2117099613022732412) and [Pontus Abrahamsson's CI ideas](https://x.com/pontusab/status/2121982070193058191).
