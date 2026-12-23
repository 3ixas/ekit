# Raw model comparison

Runs the same realistic tasks with EKit's skills loaded and with no plugin, to find skills a new model no longer needs. It uses `claude plugin eval`, which also leaves out the shared instructions, personal settings and other plugins.

```sh
python3 evals/raw-comparison/run.py --model claude-opus-5-6 --case refund-export --runs 1 --output-dir <folder>
python3 evals/raw-comparison/run.py --model claude-opus-5-6 --output-dir <folder>
```

It needs a signed-in Claude Code and real model calls: cases × runs × 2 sessions, plus short judge calls. It never runs in CI. Ask before starting more than 15 sessions.

- `cases/`: the prompts. They never name a skill, so a run also shows whether the skill loads by itself.
- `fixtures/`: the starting files. `sync-explainer` is copied from this checkout when the round is staged, so keep one commit for a whole round.
- `checks/`: hidden pass marks, written before any run and never copied beside the fixtures during one. Score a finished folder with `checks/run-checks.sh <case> <folder>`. Checks marked FAIL on the untouched fixture are the ones the task should fix. `sync-explainer` is scored by its `graders/` instead.

Run every check against a finished folder only after all sessions end. The folders are kept by `--keep-temp`.

`run.py` stages everything in `/tmp/ekit-raw-comparison`, because a run can't read the home folder. Each run gets its own copy of the packages for the same reason.

Use Node 22 or later. On macOS, put `/Library/Developer/CommandLineTools/usr/bin` early on the `PATH`, because the `git` shim in `/usr/bin` fails inside the sandbox. Start each round with one case and one run, and confirm that both sessions could run `npm run check` and `git status`.
