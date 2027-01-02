# Sessions

Read this at the start of every workspace session, before any message that hands work to the learner, and at a deliberate close. It is the single home of the session flow for standalone workspaces and journeys. A journey adds only the journey-level steps (destination, approval, route reviews) from [journeys](journeys.md). Quick drill has no session files and keeps its own shape.

**State file** below means the journey's `STATE.md` in a journey, and the live block of `SKILL-MAP.md` in a standalone workspace ([SKILL-MAP-FORMAT.md](SKILL-MAP-FORMAT.md)). Either way it holds the next action, any pending attempt and a paste-ready resume line.

## First sitting

A new topic or journey contains real practice in its first sitting.

1. **Cap setup** at about three questions, then one confirmation from the learner; no other approval turns. Standalone, the questions give a one-paragraph mission and the learner confirms it with the workspace path. A journey's setup is in [journeys](journeys.md).
2. **Create only the first files:** standalone, the two that `teach`'s `SKILL.md` names above its file table; in a journey, the first row of the table in [journeys](journeys.md#journey-files). Every other file waits for its trigger.
3. **Verify only the sources the first exercise needs.** Wider source research waits (see Deferred work).
4. **Start practice:** list the subskills with their tags, probe only the first one (1–3 quick probes), teach it in this sitting using its entry mode, and end with at least one checked attempt after the teaching. A probe on its own does not count as practice started.

## Live first, hand-offs earned

- The first checked attempt in a track or workspace happens in the conversation.
- After one live attempt, work may be handed off to do offline. The hand-off states its size in minutes, and the state file records it as the pending attempt **before** the message that hands it over.
- On return, ask when the learner started, when they finished, what support they used (notes, docs, AI, other people) and how confident they are. Then grade it as a counted check by the method. Where it is wrong, treat the attempt as still open: the learner diagnoses first and help rises from a nudge, so no explanation comes before a nudge has been tried; the debrief comes when the attempt closes.

## Boundaries

Write state when a boundary happens: a check counted, a level change, a new focus subskill, a hand-off. Always write it before a message that hands work to the learner, so any message can be the last one. Then the next session can resume from the files alone.

- **One home per fact.** A check result lives in its skill-map row. The state file holds only the next action, the pending attempt and the resume line. Nothing restates another file.
- **Enrol what was taught.** When a subskill gets its first checked attempt after teaching, add one item family for it to `REVIEW-QUEUE.md` in the same write: the capability and how to vary it, as a `new` row by [REVIEW-QUEUE-FORMAT.md](REVIEW-QUEUE-FORMAT.md). The queue is at the workspace root standalone and at the journey root in a journey.
- **Write means commit** in a Git workspace; otherwise it means the files only.

## Open

1. Read the state file and `SKILL-MAP.md`. If `REVIEW-QUEUE.md` exists, take the warm-up from it with the bundled script's `due` command, or by hand, as [REVIEW-QUEUE-FORMAT.md](REVIEW-QUEUE-FORMAT.md) says: at most three due items, however long the gap. Never report how many are overdue or remain.
2. If the last session has no session-log line, add one now with `no close`.
3. Reply with at most three lines of recap and, in the same reply, one retrieval question. If a pending attempt exists, ask about it first instead. After a gap of about two weeks or more, the first question re-probes the last focus subskill. Otherwise it is the first warm-up item, or the last focus subskill when nothing is due.
4. Pose each warm-up item as a new variant of its family (for an exact-recall fact, a new cue). Each is a counted review check by the method: a miss is repaired in the sitting and follows the method's level rule, and a level 4 item whose review is overdue must still pass it before it counts for promotion. Then record the result in the queue, which only reschedules.
5. Propose one bounded plan for the time the learner has.

## Deliberate close

A close adds only three things, because state is already written at each boundary:

1. **The learner's recap, from memory:** "Without scrolling up, what were the main ideas today?" Never the tutor's summary.
2. **The session-log line**, including their answer to the friction question: "Did anything get in the way today?"
3. **One next-session task** they may schedule themselves. No reminders.

## Deferred work

Wider source research (and, in a journey, the roadmap draft) is agent work that takes no learner turns. Do them inside the turn that hands off or closes, or at the next open. Nothing runs in the background.

## Session log

`SESSION-LOG.md` sits at the workspace root (the journey root in a journey). It is created at the first close, or at the first open that finds a session without a line. It is permanent: one line per session, newest last.

```md
- {YYYY-MM-DD} · gap {days since last session} · {the learner's minutes} min · {closed / handed off / no close} · friction: {their answer, or none asked}
```
