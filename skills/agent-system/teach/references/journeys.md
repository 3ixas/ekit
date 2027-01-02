# Learning journeys

For a destination that needs several connected capabilities, when the learner asks for one. This guide coordinates the journey, and the skill's main file teaches each bounded track. Don't start a second way of teaching here.

## Check that it needs a journey

- One coherent capability with one observable outcome: teach it directly, without a journey.
- Several capabilities, topics or phases must combine to reach the destination: continue here.
- If the destination itself is unclear, settle it with a few questions, one at a time, before creating any files (with the `grilling` skill, when installed).

A destination is complete when the learner can independently perform the agreed outcome. Lessons, time, coverage and scores are activity, not proof.

## First sitting

The first sitting follows [the session flow](SESSIONS.md): capped setup, one confirmation, practice on the first subskill. In a journey, setup means:

1. **Workspace:** a separate private journey workspace, not a skills repository, a product or employer repository, GitHub issues or a calendar.
2. **About three questions** give a provisional destination paragraph (in `STATE.md`) and the first track's outcome (in its `BRIEF.md`).
3. **One confirmation** covers the destination paragraph, the track outcome and the workspace path.
4. **First files:** the first row of the table below. Then start teaching the first subskill.

Deferred work (wider sources, the roadmap draft) follows the session flow too.

## Journey files

Use [the journey templates](journey-templates.md). Each file appears only when its trigger gives it real content:

| File | Created when |
|---|---|
| `STATE.md`, track `BRIEF.md`, track `teach/SKILL-MAP.md` | the first sitting, before the first exercise |
| `REVIEW-QUEUE.md` | the first item is taught |
| `LEARNER.md` | the first misconception or preference is observed |
| `SOURCES.md` | the first source is verified |
| `EVIDENCE/{date}-{track-id}.md` | a capability claim is made |
| track `teach/learning-records/` | a misconception is corrected |
| `DESTINATION.md`, `ROADMAP.md`, `REVIEWS.md` | the first route review |
| `OPEN-QUESTIONS.md` | a decision is raised that cannot be settled in the session |
| `SESSION-LOG.md` | the first close, or an open after a session with no close |

One home per fact: a check result lives in its skill-map row; `STATE.md` holds only the destination paragraph until it is approved, the active track, the next action, any pending attempt, any open decision and the resume line; nothing restates another file.

## Run one track at a time

Keep exactly one primary track active. Other tracks may get brief review, not a parallel curriculum.

1. Write or update `tracks/<track-id>/BRIEF.md`: bounded outcome, why it matters, 4–10 tagged subskills, target level (default `4/5`; `5/5` if the learner asks for full mastery), constraints, allowed support, practice context and the evidence that would show independent capability.
2. Read [how a journey and its tracks fit together](journey-tracks.md), then teach with `tracks/<track-id>/teach/` as the working directory. The request for the journey covers this; no second request or subagent is needed.
3. [The teaching method](SOCRATIC-METHOD.md) owns placement, teaching, checks, levels and the skill map. This guide restates none of it.

Do not redesign the wider journey inside a teaching session. If the track is too large, split or contract it at a route review.

## Sessions

Every open, boundary and close follows [the session flow](SESSIONS.md), with the journey `STATE.md` as its state file. After a review miss, repair it in the sitting, apply the method's level rule, then reschedule the row by [the review queue format](REVIEW-QUEUE-FORMAT.md).

## Route reviews

The **first route review** comes when the first subskill reaches `4 provisional` or better and focus moves on, or at the third sitting, whichever is first. There, draft the full destination contract in `DESTINATION.md` (the outcome and why it matters, observable actions that count, baseline and constraints, capability areas, out of scope) for the learner to approve, draft `ROADMAP.md` (active track detailed, next track proposed, later tracks as hypotheses) and start `REVIEWS.md`.

At each later route review, decide from evidence whether to continue with a smaller next step, revisit a prerequisite or misconception, run the track's final mixed assessment and promote it, contract, replace or pause the track, propose the next track, or revise the destination. Promotion needs every subskill at the target level, confirmed and fresh, a passing final mixed assessment (both as the method defines them) and the evidence the brief names. Record the claim in `EVIDENCE/`, linking the skill-map rows rather than restating them.

The learner approves the destination contract, material route changes and major capability claims. The coordinator chooses routine lessons, exercises, reading and the next small step within those bounds.

## Boundaries

- The track's teaching owns its own files. The journey owns the destination, tracks, route decisions and evidence records.
- Nothing here needs another skill. Where `grilling`, `research` or `verify` is installed and fits, use it rather than restating its method.
- Learner state stays in the private journey workspace, never in a skills repository. Markdown is the canonical record: no database, scheduler, reminders or hidden state.
- If a track's brief or workspace is missing, stop at that boundary and report it. Do not invent a competing teaching process.

A journey is `planning`, `active`, `paused`, `completed` or `superseded`. Completion requires the destination contract met, a passing destination-level mixed assessment across tracks recorded in `EVIDENCE/`, and no open question that would change the claim.
