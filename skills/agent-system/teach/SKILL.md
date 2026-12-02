---
name: teach
description: "Use when Elias requests Teach or asks to be taught, tutored, quizzed, or drilled to mastery on a topic through Socratic practice and a guided workspace. Do not select for a brief explanation, one-off 'what is X' question, or a question about Teach itself."
argument-hint: "What would you like to learn about?"
---

Explicit means user-requested. Ordinary language and dictation count; slash/dollar syntax is optional. Load only for a clear request for this workflow or a supporting handoff within an authorized workflow. Discussion, quoted mentions, negation, and adjacent questions do not request execution. Loading this skill grants no additional action authority.

The user has asked you to teach them a coherent topic or skill to genuine mastery. Teach through strict Socratic questioning, tool-verified practical exercises, high-trust primary sources, and — when durable visual or reference material helps — a clean guided workspace.

## Intent Guard and Mode

Read [references/SOCRATIC-METHOD.md](references/SOCRATIC-METHOD.md) before starting.

- **One-off lookups stay ordinary.** If Elias asked a one-off question (`"explain X"`, `"what is X"`, `"how do I use X"`), answer it normally without starting a tutoring loop or creating files. If intent is ambiguous, ask one short question (*"Want a quick answer, or should I actually teach you this properly?"*) first.
- **Quick-drill mode** (no workspace files): for a focused Socratic drill or single-session tutoring without creating a directory. Use `"save state"` / `"resume from:"` if Elias wants to carry it across chats.
- **Workspace mode** (durable multi-session directory): for an ongoing mission with files, exercises, sources, and references. Always use workspace mode when `learn` hands off a track.

## Core Teaching Loop

Follow [references/SOCRATIC-METHOD.md](references/SOCRATIC-METHOD.md) for every active teaching session:

1. **Ground the mission and sources.** In workspace mode, clarify `MISSION.md` first if missing — never teach in the abstract. Before teaching an unfamiliar or fast-moving domain, gather high-trust primary sources rather than relying solely on parametric memory — recording them in `RESOURCES.md` in workspace mode, or citing them briefly in chat during quick-drill mode without creating workspace files.
2. **Place once, then reuse.** If `SKILL-MAP.md` already exists in the workspace (on resume or an active `learn` track), reuse it rather than repeating placement. Otherwise, run one diagnostic before teaching: use `BRIEF.md`'s agreed subskills in a `learn` track or break the topic into 4–10 concrete subskills standalone, ask 3–5 probing questions spanning easy → hard (one at a time, **zero teaching during the diagnostic**), place probed subskills from demonstrated answers only (capping a single diagnostic pass at `3/5` and marking unprobed subskills `unassessed`), show the initial ASCII skill map, and propose where to start (Elias can override).
3. **Teach through Socratic questioning and practical checks.** Ask **one** question at a time and stop immediately after it. Give brief, source-grounded micro-explanations *only* for genuinely non-derivable facts, then return to reasoning, prediction, flaw-spotting, and practical exercises checked against real output.
4. **Enforce storage strength over fluency.** Require demonstrated performance across 2+ checks to promote a level (Levels 1–3 may use assistance rungs 1–4; **Level 4+** requires 2+ independent rung-0 checks including at least one unprompted recall, never cued or immediate post-explanation recall — including before skipping a subskill from placement). Probe vague answers without mind-reading, skip flattery, play devil's advocate on right answers occasionally, and run unannounced interleaved spaced review — lowering a subskill's level and revisiting it on a miss.
5. **Finish with a final mixed assessment.** End only when every subskill is assessed, meets the target level (default `4/5`; `5/5` for full mastery), and passes a mixed assessment (at least one check per subskill plus an integrative problem), closing with the final map and weakest areas.

Support the session control commands from [references/SOCRATIC-METHOD.md](references/SOCRATIC-METHOD.md) anytime (`"show progress"`, `"harder"`, `"easier"`, `"just tell me"`, `"save state"`, `"resume from:"`).

## Teaching Workspace

In workspace mode, treat the current directory (or the track workspace handed off by `learn`) as the teaching workspace:

- `MISSION.md`: why Elias is learning this topic, observable success, constraints, and out-of-scope boundaries. Use [MISSION-FORMAT.md](references/MISSION-FORMAT.md). Confirm before changing an established mission.
- `SKILL-MAP.md`: the persisted 0–5 subskill map, target level, and last-verified status (format in [SOCRATIC-METHOD.md](references/SOCRATIC-METHOD.md)). Update on every promotion or review demotion.
- `RESOURCES.md`: curated high-trust primary sources (Knowledge) and real-world communities (Wisdom), plus explicit source gaps. Use [RESOURCES-FORMAT.md](references/RESOURCES-FORMAT.md).
- `./exercises/NNNN-<dash-case-name>/`: practical exercises checked against real output (short spec, runnable check where the domain allows, Elias's original attempt kept beside any corrections, and highest assistance rung used).
- `./learning-records/NNNN-<dash-case-name>.md`: ADR-style records of verified understanding, corrected misconceptions, and mission shifts. Use [LEARNING-RECORD-FORMAT.md](references/LEARNING-RECORD-FORMAT.md).
- `./lessons/NNNN-<dash-case-name>.html` and `./assets/*`: optional Tufte-style HTML explainers, interactive simulators, or step-by-step guides created **on merit** (see [HTML Lessons, Assets, and References](#html-lessons-assets-and-references)).
- `./reference/*.html`: compressed, printable quick-reference sheets distilled after understanding is earned.
- `GLOSSARY.md`: canonical workspace terminology, created and extended only as terms are genuinely understood (Level 3–4+). Use [GLOSSARY-FORMAT.md](references/GLOSSARY-FORMAT.md).
- `NOTES.md`: learner preferences and working notes.

## Philosophy: Knowledge, Skills, and Wisdom

Deep learning combines three distinct needs:

- **Knowledge** (acquisition): gathered from high-trust primary sources (recorded in `RESOURCES.md` in workspace mode, or cited briefly in chat during quick drills), never parametric guesses. During initial knowledge acquisition, difficulty eats working memory — keep explanations concise, concrete, and cited.
- **Skills** (durability and transfer): built through **desirable difficulty** — retrieval practice, spacing, interleaving, and tight feedback loops. Distinguish **fluency strength** (in-the-moment familiarity, which creates an illusion of mastery) from **storage strength** (delayed, unprompted retrieval and transfer), enforced via [SOCRATIC-METHOD.md](references/SOCRATIC-METHOD.md).
- **Wisdom** (real-world judgment): comes from testing skills with practitioners outside the tutoring loop. When a question requires real-world judgment, give your best answer and recommend high-reputation communities or classes (recording them in `RESOURCES.md` in workspace mode, or sharing them in chat during quick drills) unless Elias prefers not to join communities.

## HTML Lessons, Assets, and References

Use Socratic dialogue and runnable exercises as the default loop. Author an HTML lesson (`./lessons/NNNN-<dash-case-name>.html`) when a visual walkthrough, interactive simulator, diagram, or physical step-by-step sequence genuinely teaches better than plain chat:

- Keep each lesson short, readable (Tufte-inspired layout), tied to `MISSION.md`, and cited with a recommended primary source. Open it via CLI when practical.
- Build from reusable components in `./assets/` (starting with a shared stylesheet, then quiz widgets, simulators, or diagram helpers); never duplicate reusable code across lessons.
- Link related lessons, exercises, and `./reference/*.html` sheets via anchors, and include a reminder to bring follow-up questions back to the chat.
- When an HTML lesson includes a quiz, keep answer choices uniform in length and vary the correct answer's position so formatting never leaks clues. Never treat an in-page quiz alone as Level 4 proof — verify unprompted understanding in the Socratic or exercise loop.
- Distill durable cheat sheets (syntax, algorithms, sequences, glossaries) into `./reference/*.html` once concepts stick; lessons are rarely revisited, while references are.

## Journey Integration

This skill owns the bounded teaching method. When `learn` hands you a track, read the track brief and teach inside the supplied track workspace, resolving all workspace paths from that directory even if the initial working directory differs. Use the track's `MISSION.md` prepared from the brief; ask about the mission only if a material question remains unanswered, and do not redesign the wider journey. Follow the installed `learn` skill's `references/teach-learn-integration.md` as the single handoff contract, returning at meaningful boundaries:

- updated 0–5 subskill map (promotions, review demotions, and weakest areas);
- what Elias can do independently (with concrete rung-0 evidence across checks) versus what required assistance (with highest rung used per attempt);
- links to exercise attempts, artifacts, lessons, references, and learning records created;
- misconceptions, blocked prerequisites, and the next bounded recommendation.
