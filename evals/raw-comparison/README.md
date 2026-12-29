# Raw model comparison

Runs the same realistic tasks with EKit's skills loaded and with no plugin, to find skills a new model no longer needs. It uses `claude plugin eval`, which also leaves out the shared instructions, personal settings and other plugins.

```sh
python3 evals/raw-comparison/run.py --model claude-opus-5-6 --case refund-export --runs 1 --output-dir <folder>
python3 evals/raw-comparison/run.py --model claude-opus-5-6 --output-dir <folder>
```

It needs a signed-in Claude Code and real model calls: cases × runs × 2 sessions, plus short judge calls. It never runs in CI. Ask before starting more than 15 sessions.

- `cases/`: the prompts. They never name a skill, so a run also shows whether the skill loads by itself. `van-loads` and `skill-pick` are exceptions, because `hill-climb` waits to be asked for unless Elias has set a time limit, and `which-skill`, now part of `workflows`, did. The `polish-*` prompts name `ui-polish`, because they test its advice and not whether it loads. The `replay-*` prompts name `code-review`, because it didn't load by itself in 2 of 2 trial runs there. The `ios-*` and `apple-*` prompts name their skill too, because they test its advice.
- `fixtures/`: the starting files. `sync-explainer` is copied from this checkout when the round is staged, so keep one commit for a whole round.
- `checks/`: hidden pass marks, written before any run and never copied beside the fixtures during one. Score a finished folder with `checks/run-checks.sh <case> <folder>`. Checks marked FAIL on the untouched fixture are the ones the task should fix. `sync-explainer` is scored by its `graders/` instead. `plan-webhooks` starts unfinished, so its own `npm run check` fails until the task is done.
- `credit-packs` is a large job across payments, Postgres, API and release rules. A correct solution passes every check, so a miss is the run's, not the check's.
- A `-notes` case is the same task with the preferences in a short project file. Its run without EKit shows whether that file does the skill's job.
- `review-replies`, `reservation-tickets` and `night-handoff` give a job with traps in it: a wrong review comment, a word that already means something else, a session that says it committed when it didn't. The last two are writing, so their checks only find words. Read every miss before counting it, and mark `reservation-tickets` with `checks/reservation-tickets.md` too.
- `review-branch` without EKit can still use Claude Code's built-in `code-review`, so it compares the two.
- `review-slice` runs only where `git` works, so not on macOS. It reviews a staged ticket, beside someone else's unstaged edit. Read `subagents` in each run's record to see whether the reviewers got a fresh context.
- `retry-history` replays a small project's commits, and asks why a setting is what it is. The reasons sit in notes, a decision, a revert and a commit that says it changes nothing. One has no reason on record. `slot-key` is a one-line staged change whose breakage is in saved data, a shell script and summer time. Both need `git`, so not macOS.
- Each case's `tags` name its round. Name the cases with `--case` to run one round.
- `give-up-plot` builds one ticket and commits it, while the person's own edit sits unstaged in the same file. Its code checks read the commit, which a model check saves as `history.bundle`. `booking-plan` asks where 13 tickets stand, from an export where a closed ticket, armed auto-merge or a merge into the wrong branch only look finished. Neither runs on macOS, which blocks `git`.
- `issue-inbox` triages four reports: a real bug, a request refused before in other words, one that is already built, and one with too little to go on. `two-reviews` is a retro on a session with a gap in it and two reviews that repeat a finding. `strategy-notes` updates a strategy file that others also write in, from call notes that clash with an approved section. `van-loads` lowers a score within 12 runs, and is also marked on days that the run never sees.
- `replay-*` reviews a real merged change that shipped a bug, in its public repository. `change.json` names the two commits and `run.py` fetches them, so staging needs the network and the sessions don't. These 11 were hard for at least one version on 2026-12-24; the easy ones were dropped. The answer key is in `ekit-plans` at `plans/expert-alignment/code-review-test/`, and never goes in this folder. They only run when named.
- `effects-review` asks where seven UI effects fit in a small app, where some spots should get nothing. `first-release` is a final pass on a site with faults that only show when it runs. `open-look` starts an open design, where the house rule is to ask for examples and wait. `skill-pick` asks which EKit skill fits, so its run without EKit says nothing: use it only to compare versions of its method, now in `workflows`.
- `polish-*` are ten rough phone screens to refine. They only run when named, and need the browser that a model check installs, so run them there. `checks/polish.mjs` only finds lost numbers, words or controls, a sideways scroll and script errors: read each failure, because ½ for 0.5 isn't a loss. It says nothing about which screen looks better. For that, put two versions of a screen side by side, hide which is which, and have Gemini 4 Neon pick twice with the sides swapped. Use the same fonts as the run for the pictures, or text wraps where it never did. Two good versions are close, so ten screens can only show a large difference.
- `ios-*` and `apple-*` are iPhone and Watch jobs with no Mac: six tryouts, 22 test jobs and two guards. They only run when named, and are the only cases that can use the web. Have judges mark the answers from `checks/apple-platforms.md` with names hidden. `checks/apple-platforms.test.mjs` only finds words and lost files, and was wrong both ways in the tryouts.

Run every check against a finished folder only after all sessions end. The folders are kept by `--keep-temp`.

`run.py` stages everything in `/tmp/ekit-raw-comparison`, because a run can't read the home folder. Each run gets its own copy of the packages for the same reason.

Use Node 22 or later. Start each round with one case and one run, and confirm that both sessions could run `npm run check`.

`git` does not work in these runs on macOS: `/usr/bin/git` needs a cache folder that the sandbox blocks, and neither a changed `PATH` nor a `ZDOTDIR` startup file fixed it. Don't use this runner for skills that depend on `git`.

Start each new task with one screening pair. If the raw model passes everything, the task can't separate the sides, so drop it or make it harder. Then:

- **Leave the screening pair out of the scores.** The raw model may have missed something by chance, and keeping that run would favour EKit. Score only fresh runs of both sides.
- **Report every dropped task.** A task the raw model passes is evidence that it doesn't need the skill.
- **Write checks before any run.** If a check rejects a correct answer, fix it, score both sides again, and say so beside the result. Don't add a new check after reading the answers.

The macOS sandbox also refuses local servers, so `guest-files` can't run its own tests there. Give a new case tests that don't open a port.
