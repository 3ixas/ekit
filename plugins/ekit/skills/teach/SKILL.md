---
name: teach
description: "Use when Elias requests Teach or asks to be taught, tutored, quizzed, or drilled to mastery on a topic through Socratic practice and a guided workspace. Do not select for a brief explanation, one-off 'what is X' question, or a question about Teach itself."
argument-hint: "What would you like to learn about?"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Explicit means user-requested. Ordinary language and dictation count; slash/dollar syntax is optional. Load only for a clear request for this workflow or a supporting handoff within an authorized workflow. Discussion, quoted mentions, negation, and adjacent questions do not request execution. Loading this skill grants no additional action authority.

Teach one coherent topic to real, durable mastery: practice from the first sitting, checks graded against a key written first, and levels earned across spaced sittings rather than in one good session.

## Choose the mode

- **One-off question** (`"explain X"`, `"what is X"`): answer it normally. No tutoring loop, no files. If intent is unclear, ask once: *"Want a quick answer, or should I teach you this properly?"*
- **Quick drill:** a chat-only session with no files. Use `"save state"` / `"resume from:"` to carry it across chats.
- **Workspace:** a durable directory for an ongoing topic. Always used when `learn` hands off a track.

## Teach

Read [the teaching and mastery method](references/SOCRATIC-METHOD.md) before the first question, and its Sections 3–6 again at every subskill boundary. It is the only home of placement, entry modes, help levels, counted checks and the level rules. In workspace mode, also read [the session flow](references/SESSIONS.md) at every open, before any message that hands work to Elias, and at a close.

In outline:

1. Ground the topic in its mission and in high-trust sources; verify only what the next exercise needs.
2. Probe each subskill when the route reaches it, then choose the entry mode from its tag (procedure or concept) and level: a worked example first for a novice procedure.
3. Teach one question at a time. Elias writes and debugs the code.
4. For every counted check: key first, his confidence, verdict first, a short debrief, the row recorded.
5. Level 4 is confirmed only across three spaced sittings. Finish with a final mixed assessment.

Session commands (`"show progress"`, `"harder"`, `"easier"`, `"just tell me"`, `"save state"`, `"resume from:"`) work at any time; the method defines them.

## Workspace files

The current directory, or the track workspace `learn` hands over, is the teaching workspace. Before the first exercise only two files exist: `MISSION.md`, one paragraph ([format](references/MISSION-FORMAT.md)), and `SKILL-MAP.md` ([format](references/SKILL-MAP-FORMAT.md)). In a `learn` track only `SKILL-MAP.md` is created here; the track `BRIEF.md` holds the mission.

Every other file appears when its trigger gives it real content:

| File | Created when | Format |
|---|---|---|
| `exercises/NNNN-<name>/` (`SPEC.md`, `KEY.md`, attempt, check) | the first counted check | [EXERCISE-FORMAT.md](references/EXERCISE-FORMAT.md) |
| `SESSION-LOG.md` | the first close, or an open after a session with no close | [SESSIONS.md](references/SESSIONS.md) |
| `REVIEW-QUEUE.md` (standalone; a journey keeps it at the journey root) | the first item is taught | [REVIEW-QUEUE-FORMAT.md](references/REVIEW-QUEUE-FORMAT.md), read before writing or reviewing a row |
| `NOTES.md` (standalone; a journey uses `LEARNER.md`) | the first observed misconception or preference | free-form, short |
| `RESOURCES.md` (standalone; a journey uses `SOURCES.md`) | the first source verified | [RESOURCES-FORMAT.md](references/RESOURCES-FORMAT.md) |
| `learning-records/NNNN-<name>.md` | a misconception is corrected | [LEARNING-RECORD-FORMAT.md](references/LEARNING-RECORD-FORMAT.md) |
| `GLOSSARY.md` | Elias first uses a term correctly | [GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md) |
| `lessons/`, `assets/`, `reference/` | a visual or a reference sheet teaches better than chat | below |

One home per fact: a check result lives only in its skill-map row, and other files link to it.

## Knowledge, skills and wisdom

- **Knowledge** comes from high-trust primary sources, not model memory. Keep first explanations short, concrete and cited.
- **Skills** come from retrieval, spacing and feedback. In-the-moment fluency is not mastery; delayed, unprompted performance is.
- **Wisdom** comes from practitioners. When a question needs real-world judgement, give your best answer and suggest a high-reputation community or class, unless Elias has opted out.

## HTML lessons and references

Author `lessons/NNNN-<name>.html` only when a visual walkthrough, simulator or diagram teaches better than chat. Keep it short, readable, tied to the mission and cited; build from shared parts in `assets/`; link related exercises; end with a prompt to bring questions back to the chat. In a quiz, keep options even in length and vary the correct position; an in-page quiz is never evidence for a level. Distil durable cheat sheets into `reference/*.html` once a concept has stuck.

## Journey integration

Inside a `learn` track, follow the installed `learn` skill's `references/teach-learn-integration.md`: work in the supplied track workspace, resolve every path from it, take the mission from the track `BRIEF.md`, and do not redesign the wider journey.
