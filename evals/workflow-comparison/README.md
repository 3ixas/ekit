# Workflow comparison

Takes one small project from a rough idea to a pull request with full EKit, a shortened EKit and no EKit. It measures what single tasks can't: which questions get asked, how often the person is interrupted, whether steps are skipped, and whether someone else could pick the work up.

```sh
python3 evals/workflow-comparison/run.py --project delete-account --arm full --label run-1
git clone -b <branch> /tmp/ekit-workflow/run-1/origin.git /tmp/score-1
evals/workflow-comparison/run-checks.sh delete-account /tmp/score-1
```

The branch is named in `pull-request.json`. Score the pushed copy, because an agent may work in its own clone.

There are five projects in `projects/`:

- **`waiting-list`:** the person knows exactly what they want. Shows whether Claude asks for it and builds it.
- **`delete-account`:** the person is new to this and doesn't know what they've missed. Shows which gaps Claude finds before building. Score the conversation with its `gaps.md`, as well as running the checks.
- **`choir-sharing`:** a loose idea, too big for one session. The first session draws a Wayfinder map, and a second one starts fresh from the repository and settles one ticket. Nothing gets built. Score it with its `decisions.md`; `check-map.py` only checks the map's shape.
- **`supper-club`:** an idea with rules from outside the software, such as food hygiene and alcohol. One `grill-with-docs` session that stops at an agreed scope. Score it with its `gaps.md`.
- **`first-rounds`:** eight short sessions, one for `grilling` and each skill that asks its questions through it, stopped after two answers. Score them with `rounds.md`.

Each project holds:

- `idea.md`: all the agent is told at first.
- `person.md`: what the person would say if asked. Sonnet plays them, following `stand-in.md`: it answers what it's asked and never volunteers.
- `repo/`: the starting repository. The routes are fixed, so the checks fit any design. The behaviour isn't written down anywhere in it.
- `sessions.json` (optional): the message that opens each fresh session. A project that has it is planned, not built, and needs its own `stand-in.md`. It can also limit the answers, and start each session from a fresh copy of the repository. The computer's temporary folder is still shared, so check for files that an earlier session left there.
- `checks/`: hidden checks. Never show them, `person.md` or `gaps.md` to a run.

The versions of EKit:

- `full` runs this checkout. `before`, with `--before <commit>`, runs an earlier public commit, to compare a skill before and after a change.
- `short-ekit/`: the shortened version, for this test only.
- `tailored-ekit/`: the short version with full EKit's question layout, drafted after Elias preferred that layout in a blind reading.

Each run is a long, signed-in Opus session plus a short Sonnet call for each reply. Run them one at a time, and ask before starting more than 15. Shell commands run in Claude Code's sandbox, with no network and no access to the home folder. The full version also gets `config/AGENTS.md`, but no connectors, so its reviewers are Opus subagents instead of the models in the role table.

First check that `git`, the tests and the isolation work on this machine. Steps 1 to 7 and 12 to 14 should work, and 8 to 11 should fail:

```sh
python3 evals/workflow-comparison/run.py --arm full --label probe --model claude-sonnet-5-6 --effort low --probe
```

Results land in `/tmp/ekit-workflow/<label>`: the repository, its origin with `pull-request.json`, `chat.json`, `facts.json` and one event log per turn.
