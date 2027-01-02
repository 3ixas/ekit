# MISSION.md Format

`MISSION.md` lives at the root of a standalone teaching workspace and exists before the first exercise. It records why the learner is learning the topic; every choice of what to teach next should trace back to it. In a journey's track there is no `MISSION.md`: the track `BRIEF.md` holds the mission.

## Template

```md
# Mission: {topic}

{One paragraph: the real-world outcome the learner wants, what they will be able to do when they have it, and any constraint or edge that bounds it.}
```

Write it from at most about three questions in the first sitting ([SESSIONS.md](SESSIONS.md)). Add these sections later, only when they carry a decision:

- `## Success looks like`: observable things they will be able to do.
- `## Constraints`: time, budget, preferences.
- `## Out of scope`: adjacent topics they do not want to chase now.

## Rules

- **One mission per workspace.** Two unrelated topics are two workspaces.
- **Concrete over abstract.** "Ship a Rust CLI to my team" beats "learn Rust". If they cannot say why, ask; do not write a vague mission.
- **Revise when the goal moves,** and confirm before changing an established mission.
- **Keep it short.** Past a screen, it has become a plan.
