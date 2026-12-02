# Teach and Learn integration

`learn` is the journey coordinator. `teach` is the bounded teaching method. This is the single handoff contract between them.

## Learn → Teach

Every handoff supplies:

- the journey and track IDs;
- the destination and the track's bounded outcome;
- the learner's current baseline, known misconceptions, constraints, and allowed support;
- the relevant high-trust sources and unresolved source gaps;
- the absolute or clearly resolved Teach workspace path;
- the evidence that would demonstrate independent capability;
- the specific next request for this teaching boundary.

Before the first lesson, Learn creates the track Teach workspace and writes its `MISSION.md` from the agreed brief using Teach's mission format: why this bounded track matters, observable success, constraints, and out-of-scope edges. The journey root's `MISSION.md` remains the broader why. If an existing track mission differs materially from the brief, reconcile it with Elias before changing either contract.

Within an active Learn session, read the installed Teach skill and follow its method with all relative teaching paths resolved from the supplied track workspace, regardless of the agent's initial current directory. The explicit Learn request authorizes this supporting handoff; do not wait for another `$teach` command. No subagent is required. If teaching continues in another session, give that session the absolute Teach workspace path and `BRIEF.md` path; start by reading both and the existing Teach records. A standalone Teach request continues to use its own current teaching workspace.

Teach may refine the next lesson, exercise, source reading, or feedback loop. It must keep the track outcome and workspace boundary visible and must not redesign the wider roadmap.

## Attempts, pedagogy, and evidence mapping

The installed `teach` skill's `references/SOCRATIC-METHOD.md` is the single source of truth for diagnostic placement, the 0–5/`unassessed` mastery rubric, the 0–4 assistance ladder, strict Socratic evaluation rules, spaced-review demotion, final mixed assessment, and session commands. Inside a Learn track, Teach runs that protocol in workspace mode — using `BRIEF.md`'s agreed subskills for a single initial placement (and reusing `SKILL-MAP.md` on resume) — plus these Learn evidence rules:

- **Exercises** live in `exercises/NNNN-<dash-case-name>/` inside the Teach workspace. Each has a short spec, a check Elias runs himself when the skill allows it (for code, a test file run from the terminal), his original attempt preserved beside any corrections, and the highest assistance rung used. Check actual output rather than self-report; link lessons to their exercises.
- **Evidence boundary:** Only rung-0 attempts under the track brief's allowed-support conditions — across 2+ independent checks including at least one unprompted recall (never cued or immediate post-explanation recall) — qualify for Level 4 independence in `EVIDENCE/`. Rungs 1–4 and immediate post-explanation fresh-angle re-tests stay recorded as assisted practice.

## Teach → Learn

At a meaningful boundary, Teach returns:

- the updated 0–5/`unassessed` subskill map (`SKILL-MAP.md`), highlighting promotions, review-triggered demotions, and remaining weakest areas;
- what Elias can now do independently, with the concrete rung-0 evidence across checks (and final mixed integrative assessment result when every subskill meets target level);
- what was practised with assistance and the highest assistance rung used per attempt;
- links to the actual attempts or artifacts, their conditions, recall type, and the source of any external feedback;
- misconceptions, uncertainty, and blocked prerequisites;
- lesson, reference, asset, and learning-record paths created;
- a bounded next-step recommendation and any request to change the track brief.

Do not return a lesson count, time total, or score as a capability claim. If no independent evidence exists, say so.

## Promotion and route changes

`learn` records the return in `EVIDENCE/`, updates `LEARNER.md` from supported claims (including any review-triggered regressions), and decides whether the track continues, splits, contracts, pauses, or is promoted. Link each demonstrated learner claim to evidence; keep self-reported knowledge and uncertain inferences labelled. Track promotion requires every track subskill assessed and at target level (`4/5` default; `5/5` if requested), the independent evidence named in the track brief, and a passing **final mixed integrative assessment** covering all track subskills plus at least one integrative problem. Journey completion additionally requires a passing **destination-level mixed integrative assessment** across tracks recorded in `EVIDENCE/`. A proposed destination or route change that affects other tracks returns to the user for approval before the roadmap changes.

If the learner is stuck, prefer a smaller prerequisite, a different explanation, or a new practice context. Do not create a second active track to hide the gap.

## Boundaries

Teach owns the lesson method and the track's learning artifacts. Learn owns the destination, roadmap, active-track state, evidence, and route reviews. The journey workspace is the only durable learner state. Missing handoff context is an explicit stop condition, not permission to invent a parallel contract.
