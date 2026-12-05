# Sessions

Read this at the start of every workspace session, before any message that hands work to Elias, and at a deliberate close. It is the single home of the session flow for standalone `teach` workspaces and `learn` journeys. `learn` adds only the journey-level steps (destination, approval, route reviews) in its own `SKILL.md`. Quick drill has no session files and keeps its own shape.

**State file** below means the journey's `STATE.md` in a `learn` journey, and the live block of `SKILL-MAP.md` in a standalone workspace ([SKILL-MAP-FORMAT.md](SKILL-MAP-FORMAT.md)). Either way it holds the next action, any pending attempt and a paste-ready resume line.

## First sitting

A new topic or journey contains real practice in its first sitting.

1. **Cap setup** at about three questions, then one confirmation from Elias; no other approval turns. Standalone, the questions give a one-paragraph mission and he confirms it with the workspace path. A journey's setup is in `learn`'s `SKILL.md`.
2. **Create only the first files** in the skill's file table (`teach`'s `SKILL.md`, or `learn`'s journey files). Every other file waits for its trigger.
3. **Verify only the sources the first exercise needs.** Wider source research waits (see Deferred work).
4. **Start practice:** list the subskills with their tags, probe only the first one (1–3 quick probes), teach it in this sitting using its entry mode, and end with at least one checked attempt after the teaching. A probe on its own does not count as practice started.

## Live first, hand-offs earned

- The first checked attempt in a track or workspace happens in the conversation.
- After one live attempt, work may be handed off to do offline. The hand-off states its size in minutes, and the state file records it as the pending attempt **before** the message that hands it over.
- On return, ask when he started, when he finished and what support he used (notes, docs, AI, other people), and his confidence. Then grade it as a counted check by the method. Where it is wrong, treat the attempt as still open: he diagnoses first and help rises from a nudge, so no explanation comes before a nudge has been tried; the debrief comes when the attempt closes.

## Boundaries

Write state when a boundary happens: a check counted, a level change, a new focus subskill, a hand-off. Always write it before a message that hands work to Elias, so any message can be the last one. Then the next session can resume from the files alone.

- **One home per fact.** A check result lives in its skill-map row. The state file holds only the next action, the pending attempt and the resume line. Nothing restates another file.
- **Enrol what was taught.** When a subskill gets its first checked attempt after teaching, add it to the journey's `REVIEW-QUEUE.md` in the same write: one row naming the owning track and subskill, last result `new`, interval 1 day, due the next day.
- **Write means commit** in a Git workspace; otherwise it means the files only.

## Open

1. Read the state file and `SKILL-MAP.md` (in a journey, also the due rows of `REVIEW-QUEUE.md`).
2. If the last session has no session-log line, add one now with `no close`.
3. Reply with at most three lines of recap and, in the same reply, one retrieval question (a due review item, or the last focus subskill). If a pending attempt exists, ask about it first instead.
4. After a gap of about two weeks or more, re-probe the last focus subskill before anything new, and take at most three review items.
5. Propose one bounded plan for the time Elias has.

## Deliberate close

A close adds only three things, because state is already written at each boundary:

1. **His recap, from memory:** "Without scrolling up, what were the main ideas today?" Never the tutor's summary.
2. **The session-log line**, including his answer to the friction question: "Did anything get in the way today?"
3. **One next-session task** he may schedule himself. No reminders.

## Deferred work

Wider source research (and, in a journey, the roadmap draft) is agent work that takes no learner turns. Do them inside the turn that hands off or closes, or at the next open. Nothing runs in the background.

## Session log

`SESSION-LOG.md` sits at the workspace root (the journey root in `learn`). It is created at the first close, or at the first open that finds a session without a line. It is permanent: one line per session, newest last.

```md
- {YYYY-MM-DD} · gap {days since last session} · {Elias's minutes} min · {closed / handed off / no close} · friction: {his answer, or none asked}
```
