---
name: learn
description: "Use when Elias requests Learn or a sustained multi-capability learning journey with tracks, learner records, and route reviews. Do not select for a brief explanation or a standalone lesson."
argument-hint: "What larger learning destination are you working toward?"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Explicit means user-requested. Ordinary language and dictation count; slash/dollar syntax is optional. Load only for a clear request for this workflow or a supporting handoff within an authorized workflow. Discussion, quoted mentions, negation, and adjacent questions do not request execution. Loading this skill grants no additional action authority.

The user has invoked `learn` for a destination that needs several connected capabilities. Coordinate the journey; do not become a second teaching engine. `teach` teaches each bounded track.

## Choose the right owner

- One coherent capability with one observable outcome: use `teach` directly.
- Several capabilities, topics or phases must combine to reach the destination: continue with `learn`.
- If the destination itself is unclear, use `grilling` before creating any files.

A destination is complete when Elias can independently perform the agreed outcome. Lessons, time, coverage and scores are activity, not proof.

## First sitting

The first sitting follows Teach's session flow (the Teach skill's `references/SESSIONS.md`): capped setup, one confirmation, practice on the first subskill. In a journey, setup means:

1. **Workspace:** a separate private journey workspace, not this skills repository, a product or employer repository, GitHub issues or a calendar.
2. **About three questions** give a provisional destination paragraph (in `STATE.md`) and the first track's outcome (in its `BRIEF.md`).
3. **One confirmation** covers the destination paragraph, the track outcome and the workspace path.
4. **First files:** the first row of the table below. Then hand off to `teach` for the first subskill.

Deferred work (wider sources, the roadmap draft) follows Teach's session flow too.

## Journey files

Use [the journey templates](references/templates.md). Each file appears only when its trigger gives it real content:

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

1. Write or update `tracks/<track-id>/BRIEF.md`: bounded outcome, why it matters, 4–10 tagged subskills, target level (default `4/5`; `5/5` if Elias asks for full mastery), constraints, allowed support, practice context and the evidence that would show independent capability.
2. Read `references/teach-learn-integration.md`, then the installed Teach skill's `SKILL.md` and `references/` as files, and hand off with `tracks/<track-id>/teach/` as Teach's working directory. The active Learn request authorizes this supporting handoff; no second invocation or subagent is needed.
3. Teach owns placement, teaching, checks, levels and the skill map, by the installed Teach skill's `references/SOCRATIC-METHOD.md`. Learn restates none of it.

Do not redesign the wider journey inside a Teach session. If the track is too large, split or contract it at a route review.

## Sessions

Every open, boundary and close follows the Teach skill's `references/SESSIONS.md`, with the journey `STATE.md` as its state file. After a review miss, Teach repairs it in the sitting and applies the method's level rule; then it reschedules the row by the Teach skill's `references/REVIEW-QUEUE-FORMAT.md`.

## Route reviews

The **first route review** comes when the first subskill reaches `4 provisional` or better and focus moves on, or at the third sitting, whichever is first. There, draft the full destination contract in `DESTINATION.md` (the outcome and why it matters, observable actions that count, baseline and constraints, capability areas, out of scope) for Elias to approve, draft `ROADMAP.md` (active track detailed, next track proposed, later tracks as hypotheses) and start `REVIEWS.md`.

At each later route review, decide from evidence whether to continue with a smaller next step, revisit a prerequisite or misconception, run the track's final mixed assessment and promote it, contract, replace or pause the track, propose the next track, or revise the destination. Promotion needs every subskill at the target level, confirmed and fresh, a passing final mixed assessment (both as the method defines them) and the evidence the brief names. Record the claim in `EVIDENCE/`, linking the skill-map rows rather than restating them.

Elias approves the destination contract, material route changes and major capability claims. The coordinator chooses routine lessons, exercises, reading and the next small step within those bounds.

## Boundaries

- `teach` owns bounded teaching and the teaching artifacts. `learn` owns the destination, tracks, route decisions and evidence records.
- `grilling`, `research` and `verify` keep their own methods; invoke them when needed rather than restating them.
- Learner state stays in the private journey workspace, never in this skills repository. Markdown is the canonical record: no database, scheduler, reminders or hidden state.
- If the Teach handoff contract or workspace is missing, stop at that boundary and report it. Do not invent a competing teaching process.

A journey is `planning`, `active`, `paused`, `completed` or `superseded`. Completion requires the destination contract met, a passing destination-level mixed assessment across tracks recorded in `EVIDENCE/`, and no open question that would change the claim.
