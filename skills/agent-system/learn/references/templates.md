# Learning journey templates

Read the template for a file when its trigger in `SKILL.md` first creates it. Keep only sections that carry decisions or evidence, and keep each fact in one file. The skill map, exercise and session-log formats belong to Teach: see the installed Teach skill's `references/SKILL-MAP-FORMAT.md`, the Teach skill's `references/EXERCISE-FORMAT.md` and the Teach skill's `references/SESSIONS.md`.

## `STATE.md`

```md
# Journey state

- Lifecycle: planning / active / paused / completed / superseded
- Destination (provisional until the first route review): {one paragraph; once approved, a link to DESTINATION.md}
- Active track: [tracks/{track-id}/BRIEF.md](tracks/{track-id}/BRIEF.md)
- Next action: {one bounded step}
- Pending attempt: none / [{exercise}](tracks/{track-id}/teach/exercises/NNNN-name/) · {size} min · handed off {YYYY-MM-DD}
- Open decision: none / [link](OPEN-QUESTIONS.md)
- Resume: `Use learn to resume the journey in {absolute journey path}: {next action}`
```

## `tracks/{track-id}/BRIEF.md`

```md
# Track: {bounded capability}

- Outcome: {one observable capability}
- Why: {why this track matters for the destination}
- Target level: 4/5 (default) or 5/5
- Subskills (tracked in teach/SKILL-MAP.md):
  - {subskill} · procedure
  - {subskill} · concept
- Constraints: {time, access, preferences}
- Allowed support: {what may be consulted during practice}
- Practice context: {where the capability will be used}
- Evidence target: {what independent performance and the final mixed assessment look like}
- Status: proposed / active / blocked / complete / paused
```

## `REVIEW-QUEUE.md`

```md
# Review queue

Warm-up retrieval at session open. Ask due items without notes, then reschedule: after a clean unaided recall, roughly double the interval (1 → 3 → 7 → 14 → 30 → 60 days); after a miss, Teach repairs it in the sitting and applies its method's level rule, then reset the interval to 1 day.

| Item | Track / Subskill | Source | Last result | Interval | Next due |
|---|---|---|---|---|---|
| {prompt or exercise to recall} | {track-id / subskill, or unmapped} | {lesson, reference, or track link} | new / clean / assisted / missed | {days} | {YYYY-MM-DD} |
```

## `LEARNER.md`

```md
# Learner context

## Preferences and constraints
- {how to teach, session length, available practice}

## Support needs and misconceptions
- {only those relevant to the active or next track, linking the skill-map row or learning record}

## Self-reported knowledge
- {claims not yet shown; move to a skill-map row once a probe or check shows them}
```

## `SOURCES.md`

```md
# Sources

- [{source}]({url}) — {what it covers and when to use it}; verified {YYYY-MM-DD}

## Gaps
- {missing or disputed source area}
```

## `DESTINATION.md`

```md
# Destination: {outcome}

## Why
{The real-world reason this journey matters.}

## Independent outcome
{What Elias can do without the teaching workflow's help, and the observable actions that count.}

## Baseline and constraints
- {starting point, time, access, practice contexts}

## Capability areas
- {areas that may be needed}

## Out of scope
- {explicit boundary}
```

## `ROADMAP.md`

```md
# Roadmap

| Area | Status | Evidence or next decision |
|---|---|---|
| {area} | proposed / active / blocked / complete | {short note} |

- Active track: {track and bounded outcome}
- Next proposal: {track and rationale}
- Later hypotheses: {areas not yet planned}
```

## `REVIEWS.md`

```md
# Route reviews

## {YYYY-MM-DD} — {track or route}
- Evidence: {links to skill-map rows and EVIDENCE records}
- Decision: continue / split / contract / promote / pause / change destination
- Rationale: {why}
- Next: {bounded next action}
```

## `EVIDENCE/{YYYY-MM-DD}-{track-id}.md`

Written only for a capability claim.

```md
# Evidence: {track} — {date}

- Claim: {what Elias can now do independently}
- Checks: {links to the skill-map rows that support it}
- Conditions: {allowed support, novelty of the variants, sittings and gaps}
- External feedback: {who or what else assessed it, with a link; or none}
- Remaining gap: {unknown, misconception or prerequisite}
- Decision: {promote / continue / contract / pause}
```

## `OPEN-QUESTIONS.md`

```md
# Open questions

- {YYYY-MM-DD} {question} — raised by {session or file}; decide at {route review or date}
```

Remove a question when it is settled, recording the decision where it belongs.
