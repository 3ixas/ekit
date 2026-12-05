# Teach and Learn integration

Read this before handing a track to `teach` and before writing anything from Teach's return. `learn` is the journey coordinator; `teach` is the bounded teaching method. This is the single handoff contract between them.

## Learn → Teach

Every handoff supplies:

- the journey and track IDs;
- the absolute paths of the journey root, `STATE.md`, the track `BRIEF.md` and the Teach workspace `tracks/<track-id>/teach/`;
- `REVIEW-QUEUE.md`, `LEARNER.md` and `SOURCES.md` paths when they exist;
- the specific request for this teaching boundary.

The track `BRIEF.md` carries the mission, subskills with their tags, target level, constraints, allowed support and evidence target. There is no track `MISSION.md`. If the brief and what Elias now wants differ materially, reconcile them with him before changing either.

Within an active Learn session, read the installed Teach skill and follow it with every relative path resolved from the Teach workspace, whatever the agent's starting directory. The explicit Learn request authorizes this handoff; do not wait for another `teach` command. In a later session, start from the absolute paths in `STATE.md`'s resume line.

Teach may choose the next lesson, exercise, reading or check. It keeps the track outcome and workspace boundary visible and does not redesign the roadmap.

## The method and the session flow

The installed Teach skill's `references/SOCRATIC-METHOD.md` is the single source of placement, tags and entry modes, help levels, counted checks, levels including `4 provisional` and confirmed `4`, miss repair, freshness and the final mixed assessment. The Teach skill's `references/SESSIONS.md` is the single source of the session flow; inside a journey its state file is the journey `STATE.md`. Neither is restated here or in `learn`'s `SKILL.md`.

## One home per fact

| Fact | Lives in | Written by |
|---|---|---|
| A check result (help level, confidence, outcome, attempt link) | its row in the track `SKILL-MAP.md` | Teach |
| Subskill levels and the live block | the track `SKILL-MAP.md` | Teach |
| Next action, pending attempt, resume line | `STATE.md` | whoever reaches the boundary |
| A corrected misconception | the track `teach/learning-records/` | Teach |
| Learner preferences, support needs, open misconceptions | `LEARNER.md`, linking records and rows | Learn |
| A capability claim | `EVIDENCE/`, linking skill-map rows | Learn |
| A route decision | `REVIEWS.md` | Learn |

## Teach → Learn

At a meaningful boundary (a level change, a subskill closed, a stuck prerequisite, a request to change the brief), Teach returns pointers, not copies:

- which skill-map rows changed, which levels are confirmed and which provisional, and the weakest areas;
- learning records and lessons created;
- misconceptions, uncertainty and blocked prerequisites;
- one bounded next step, and any request to change the brief.

Never return a lesson count, time total, score, or Elias's or the tutor's sense of progress as a capability claim. If nothing has been shown independently, say so.

## Promotion and route changes

`learn` decides whether the track continues, splits, contracts, pauses or is promoted. Promotion needs the method's bar (every subskill at target, confirmed and fresh, plus a passing final mixed assessment) and the evidence named in the brief. A route or destination change that affects other tracks goes to Elias before the roadmap changes. If Elias is stuck, prefer a smaller prerequisite, another explanation or a new practice context; do not open a second active track to hide the gap.

## Boundaries

Teach owns the teaching method and the track's teaching artifacts. Learn owns the destination, roadmap, active track, evidence records and route reviews. The journey workspace is the only durable learner state. Missing handoff context is a stop condition, not permission to invent a parallel contract.
