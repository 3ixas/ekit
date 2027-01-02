# A journey and its tracks

Read this before starting to teach a track, and before writing anything into the journey from it. **The journey** ([journeys](journeys.md)) coordinates; **the track** is taught by the skill's main file. This is the only contract between the two.

## Into a track

Have these ready each time:

- the journey and track IDs;
- the absolute paths of the journey root, `STATE.md`, the track `BRIEF.md` and the teaching workspace `tracks/<track-id>/teach/`;
- `REVIEW-QUEUE.md`, `LEARNER.md` and `SOURCES.md` paths when they exist;
- the specific request for this teaching boundary.

The track `BRIEF.md` carries the mission, subskills with their tags, target level, constraints, allowed support and evidence target. There is no track `MISSION.md`. If the brief and what the learner now wants differ materially, reconcile them with the learner before changing either.

Within an active journey, teach with every relative path resolved from the teaching workspace, whatever the agent's starting directory. The request for the journey covers this; do not wait for another one. In a later session, start from the absolute paths in `STATE.md`'s resume line.

The track's teaching may choose the next lesson, exercise, reading or check. It keeps the track outcome and workspace boundary visible and does not redesign the roadmap.

## The method and the session flow

[The teaching method](SOCRATIC-METHOD.md) is the single source of placement, tags and entry modes, help levels, counted checks, levels including `4 provisional` and confirmed `4`, miss repair, freshness and the final mixed assessment. [The session flow](SESSIONS.md) is the single source of how a session runs; inside a journey its state file is the journey `STATE.md`. Neither is restated here or in the journeys guide.

## One home per fact

| Fact | Lives in | Written by |
|---|---|---|
| A check result (help level, confidence, outcome, attempt link) | its row in the track `SKILL-MAP.md` | the track |
| Subskill levels and the live block | the track `SKILL-MAP.md` | the track |
| Next action, pending attempt, resume line | `STATE.md` | whoever reaches the boundary |
| A corrected misconception | the track `teach/learning-records/` | the track |
| Learner preferences, support needs, open misconceptions | `LEARNER.md`, linking records and rows | the journey |
| A capability claim | `EVIDENCE/`, linking skill-map rows | the journey |
| A route decision | `REVIEWS.md` | the journey |

## Back to the journey

At a meaningful boundary (a level change, a subskill closed, a stuck prerequisite, a request to change the brief), hand back pointers, not copies:

- which skill-map rows changed, which levels are confirmed and which provisional, and the weakest areas;
- learning records and lessons created;
- misconceptions, uncertainty and blocked prerequisites;
- one bounded next step, and any request to change the brief.

Never return a lesson count, time total, score, or the learner's or the tutor's sense of progress as a capability claim. If nothing has been shown independently, say so.

## Promotion and route changes

The journey decides whether the track continues, splits, contracts, pauses or is promoted. Promotion needs the method's bar (every subskill at target, confirmed and fresh, plus a passing final mixed assessment) and the evidence named in the brief. A route or destination change that affects other tracks goes to the learner before the roadmap changes. If the learner is stuck, prefer a smaller prerequisite, another explanation or a new practice context; do not open a second active track to hide the gap.

## Boundaries

The track owns its teaching files. The journey owns the destination, roadmap, active track, evidence records and route reviews. The journey workspace is the only durable learner state. Missing context is a stop condition, not permission to invent a parallel contract.
