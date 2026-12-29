# Activation manifest

`explicit` means user-requested in natural language or dictation; special command syntax is optional. Model loading remains enabled, and action permissions remain separate.

This is the reviewed source-to-runtime contract after the 2026-09-15 fidelity and harness migration. Only the **active** collection is projected into `~/.agents/skills`. Candidate and paused bundles remain source-owned but unavailable to normal routing.

- Active: **44** skills
- Candidates: **1** skill
- Paused: **5** skills

## Software Workflows

| Skill | Invocation | Origin |
|---|---|---|
| `app-audit` | automatic, explicit | original |
| `security-audit` | automatic, supporting, explicit | adapted |
| `pr` | automatic | adapted |
| `code-review` | automatic | adapted |
| `domain-modeling` | supporting | synthesized |
| `grill-with-docs` | automatic | adapted |
| `implement` | automatic | adapted |
| `full-send` | explicit | adapted |
| `release` | automatic, supporting, explicit | synthesized |
| `to-spec` | automatic | adapted |
| `to-tickets` | automatic | adapted |
| `triage` | automatic | synthesized |
| `verify` | automatic, supporting | synthesized |
| `wayfinder` | explicit | adapted |

## Engineering Specialists

| Skill | Invocation | Origin |
|---|---|---|
| `ci` | automatic, supporting | synthesized |
| `ios` | supporting | adapted |
| `payments` | supporting | adapted |
| `react` | supporting | synthesized |
| `supabase` | supporting | synthesized |

## Frontend And Design

| Skill | Invocation | Origin |
|---|---|---|
| `interface-design` | automatic | synthesized |
| `libraries-dev` | supporting | adapted |
| `motion` | automatic, supporting | synthesized |
| `prototype` | automatic | adapted |
| `ui-polish` | automatic, supporting, explicit | synthesized |

## Research And Decisions

| Skill | Invocation | Origin |
|---|---|---|
| `hill-climb` | explicit | synthesized |
| `ideate` | automatic | synthesized |
| `product-thinking` | automatic | synthesized |
| `research` | automatic | synthesized |
| `strategy` | automatic | adapted |
| `why` | automatic, supporting | adapted |

## Writing And Artifacts

| Skill | Invocation | Origin |
|---|---|---|
| `images` | automatic | adapted |
| `writing` | automatic | synthesized |

## Knowledge And Productivity

| Skill | Invocation | Origin |
|---|---|---|
| `email-assistant` | explicit | adapted |
| `obsidian` | automatic | adapted |
| `planning` | explicit | original |

## Personal Workflows

| Skill | Invocation | Origin |
|---|---|---|
| `dinner-decider` | automatic | original |

## Agent System

| Skill | Invocation | Origin |
|---|---|---|
| `grilling` | automatic | imported |
| `handoff` | automatic | adapted |
| `pickup` | automatic, explicit | synthesized |
| `retro` | automatic | adapted |
| `skill-authoring` | automatic, supporting | synthesized |
| `teach` | explicit | synthesized |
| `wait-what` | automatic | imported |
| `workflows` | automatic | original |

## Paused

| Group | Skill | Origin | Reason |
|---|---|---|---|
| research-and-decisions | `defuddle` | imported | Paused: executable absent and no observed use; source retained. |
| agent-system | `parallel` | adapted | Owned source retained for future use; excluded from runtime because it is a harness concern. |
| agent-system | `hub` | original | A Claude Project's coordinator replaced the pinned T3 thread on 2026-12-16. |
| knowledge-and-productivity | `todoist-project` | original | Paused when FlowSavvy owned tasks; Todoist does again since 2026-12-22, so it can be reconsidered. |
| knowledge-and-productivity | `flowsavvy` | original | Todoist owns tasks since 2026-12-22. |
| knowledge-and-productivity | `flowsavvy-project` | original | Todoist owns tasks since 2026-12-22. |
| knowledge-and-productivity | `flowsavvy-feature-request` | original | No observed use. |

## Removed on 29 December 2026

Twenty skills left the collection as the first step of making EKit smaller: `api-design`, `architecture`, `data-analysis`, `data-visualization`, `doc-review`, `documents`, `migration`, `nextjs`, `openai`, `pdf`, `performance`, `postgres`, `python`, `react-native`, `refactor`, `shadcn`, `slides`, `spreadsheets`, `to-questionnaire` and `vercel`.

Commit `19a00b23608c2eefc9b6c0e169f3a854a6f62788` is the last one with all of them. To bring one back, run `git checkout 19a00b2 -- skills/<group>/<id>`, restore its row here and in the group README, its entries in `docs/provenance/retained-sources.json` and any tool it names in `config/tools.json`, then rebuild the catalogue and plugin.

## Folded into another skill on 29 December 2026

| Skill | Now part of |
|---|---|
| `implement-ticket` | `implement` |
| `implement-series`, `implement-parallel` | `implement`, in its guide to several tickets |
| `tdd`, `typescript` | `implement`, in its tests and TypeScript guides |
| `babysit-pr` | `full-send` takes the request; the method is `implement`'s guide to watching a pull request |
| `full-stop` | `full-send` |

Commit `3c8ba95` is the last one with all of them.

A later batch the same day folded eighteen more:

| Skill | Now part of |
|---|---|
| `debug` | `workflows`, as its bug route |
| `blast-radius` | `code-review` |
| `security` | `security-audit`, as its focused work; the full audit still runs only on request |
| `pr-feedback` | `pr` |
| `modernize` | `pickup`, in its guide to aging pull requests, only on request |
| `dogfood` | `app-audit`, only on request |
| `observability` | `release` |
| `accessibility`, `craft-review` | `ui-polish`; the craft review runs only on request |
| `swift`, `apple-design` | `ios` |
| `user-research` | `product-thinking` |
| `compare` | `research` |
| `how`, `defend` | `why` |
| `learn` | `teach`, in its guide to journeys, only on request |
| `skill-review`, `writing-for-agents` | `skill-authoring` |

Commit `f9c1ce5` is the last one with all of them. Four general files that `user-research` carried, two copies of files that another skill still keeps, and two source snapshots that didn't belong to `debug` were dropped, and stay readable there.

## Candidate disposition

`design-control-loop` is a software-workflows candidate: retained source for an explicit scheduled agent loop, not an installed active workflow. Promote only through `skill-authoring` for an actual need. Paused and candidate owners remain outside every runtime projection. Current metadata and the maintained provenance inventory record sources and treatment; historical curation assessments remain private.
