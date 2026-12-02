# Learning journey templates

Use these as small starting points. Keep only sections that carry decisions or evidence.

## `MISSION.md`

```md
# Mission: {journey}

## Why
{The real-world reason this journey matters.}

## Constraints
- {time, access, preferences, or other boundaries}
```

## `DESTINATION.md`

```md
# Destination: {outcome}

## Independent outcome
{What Elias can do without the teaching workflow's help.}

## Evidence of completion
- {observable performance}

## Out of scope
- {explicit boundary}
```

## `ROADMAP.md`

```md
# Roadmap

## Capability areas
| Area | Status | Evidence or next decision |
|---|---|---|
| {area} | proposed / active / blocked / complete | {short note} |

## Horizon
- Active track: {track and bounded outcome}
- Next proposal: {track and rationale}
- Later hypotheses: {areas not yet planned}
```

## `STATE.md`

```md
# Journey state

- Lifecycle: planning / active / paused / completed / superseded
- Active track: {track-id or none}
- Last boundary: {date and short result}
- Next action: {one bounded action}
- Open decision: {none or link to OPEN-QUESTIONS.md}
```

## `LEARNER.md`

```md
# Learner context

## Known baseline
- {capability or prior knowledge — demonstrated with evidence link, or self-reported and unverified}

## Preferences and constraints
- {how to teach, available practice, support limits}

## Current support needs and misconceptions
- {only those relevant to the active or next track; link evidence when observed}
```

## `SOURCES.md`

```md
# Sources

- [{source}]({url}) — {what it covers and when to use it}

## Gaps
- {missing or disputed source area}
```

## `REVIEWS.md`

```md
# Route reviews

## {date} — {track or route}
- Evidence: {independent performance and assistance used}
- Decision: continue / split / contract / promote / pause / change destination
- Rationale: {why}
- Next: {bounded next action}
```

## `REVIEW-QUEUE.md`

```md
# Review queue

Warm-up retrieval at the start of each session (supplemented by unannounced mid-session probes). Pick the due items, ask without notes, then reschedule: after a clean unaided recall, roughly double the interval (1 → 3 → 7 → 14 → 30 → 60 days); after a miss, reset it to 1 day and — when `Track / Subskill` maps to a previously independent (`4/5+`) subskill — lower that subskill's level in the owning track's `SKILL-MAP.md` and note the regression in `LEARNER.md`. For legacy rows with no unambiguous subskill mapping, reset the interval to 1 day and log the regression in `LEARNER.md` without guessing an unrelated subskill to demote.

| Item | Track / Subskill | Source | Last result | Interval | Next due |
|---|---|---|---|---|---|
| {prompt or exercise to recall} | {track-id / subskill, or unmapped} | {lesson, reference, or track link} | new / clean / assisted / missed | {days} | {YYYY-MM-DD} |
```

## `tracks/{track-id}/BRIEF.md`

```md
# Track: {bounded capability}

- Destination: {link or short statement}
- Outcome: {one observable capability}
- Target mastery level: {4/5 independent (default) or 5/5 full mastery}
- Subskills: {4–10 concrete subskills, tracked in teach/SKILL-MAP.md}
- Baseline: {what is already demonstrated from the diagnostic}
- Prerequisites: {known gaps}
- Sources: {links or link to SOURCES.md}
- Practice context: {where the capability will be used}
- Evidence target: {what independent performance and final mixed assessment look like}
- Allowed support: {what may be consulted during practice}
- Status: proposed / active / blocked / complete / paused
```

## `EVIDENCE/{date}-{track-id}.md`

```md
# Evidence: {track} — {date}

- Outcome tested: {track outcome or subskills}
- Attempt or artifact: {link to the actual work or feedback, or a concise observation when no artifact exists}
- Conditions: {task and context, date, novelty where relevant, and allowed support}
- Recall type: {unprompted / cued / immediate post-explanation / mixed integrative}
- Independent result: {what Elias did at rung 0 across checks, or none yet}
- Assisted practice: {what was done and the highest assistance rung used, per the handoff contract}
- Subskill map update: {link to teach/SKILL-MAP.md; promotions, demotions, weakest areas}
- Feedback: {who or what assessed the result, with a link if external; or none}
- Remaining gap: {unknown, misconception, or prerequisite}
- Claim and decision: {what this evidence supports, what remains uncertain, and continue / promote / contract / pause}
- Next step: {one bounded action}
```
