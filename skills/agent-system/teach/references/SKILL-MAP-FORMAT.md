# SKILL-MAP.md Format

`SKILL-MAP.md` lives at the teaching workspace root (in a journey's track, `tracks/<track-id>/teach/`). It is one of the files that exist before the first exercise. It holds the subskills and their levels, every counted check, and the live block. A check result lives only here; other files link to its row.

## Template

```md
# Skill map: {topic or track}

Target: 4/5 · Mission: {link to MISSION.md, or to the track BRIEF.md}

## Live
- Phase: placement / teaching / review / final assessment
- Focus: {subskill}
- Help level in use: {0–4}
- Toward next level: {for example "4: sittings 2026-12-05, 2026-12-08; needs one more, with a gap of a week or more"}

## Subskills
| Subskill | Kind | Level |
|---|---|---|
| {subskill} | procedure / concept | - / 0–3 / 4 provisional / 4 / 5 |

## Checks
| Date | Subskill | Check | Help | Confidence | Outcome | Attempt |
|---|---|---|---|---|---|---|
| {YYYY-MM-DD} | {subskill} | probe / taught / repair / unaided / unaided fresh / review / review fresh / final | 0–4 | low / medium / high | right / partly right / not yet / uncertain | {link to the output, test result or answer file} |
```

A standalone workspace (no journey, so no `STATE.md`) adds three lines to the live block, written at every boundary:

```md
- Next action: {one bounded step}
- Pending attempt: none / [{exercise}](exercises/NNNN-name/) · {size} min · handed off {YYYY-MM-DD}
- Resume: `Use teach to resume {topic} in {absolute workspace path}: {next action}`
```

## Rules

- **Kind** is the tag that chooses the entry mode ([SOCRATIC-METHOD.md](SOCRATIC-METHOD.md) Section 3).
- **One row per counted check.** Confidence is the learner's, given before feedback. The Check column says what kind of check it was, never how it went; the Outcome column holds the result. `repair` is the re-test after a miss in the same sitting (assisted, never counted toward level 4). `fresh` means the check used a variant the learner had not seen, whatever its outcome; only a `fresh` check with Help 0 and Outcome `right` counts toward a confirmed `4`. The Attempt link points at the attempt itself (their code, the test output, their words in `ANSWER.md`), never at a summary.
- **Levels change only by the rules** in [SOCRATIC-METHOD.md](SOCRATIC-METHOD.md) Section 6. Update the Subskills row in the same write as the check that changed it.
- **Keep the live block short and current.** Update it at every boundary.

## Rendering

On every level change and on `"show progress"`, render the map as compact ASCII with `█` (U+2588) and `░` (U+2591). Show overall progress across assessed subskills, the unassessed count, and the focus:

```text
Topic: <topic>                          overall: █████░░░░░ 53% (1 unassessed)
-----------------------------------------------------------------
subskill A   procedure  [████████░░]  4/5  confirmed
subskill B   concept    [████████░░]  4/5  provisional  <- focus
subskill C   procedure  [██░░░░░░░░]  1/5
subskill D   concept    [░░░░░░░░░░]  -/5  unassessed
-----------------------------------------------------------------
```
