# EKit Skill Catalogue

Generated: 2026-12-29 (the latest added or reviewed date among active skills; as fresh as the last EKit sync).
Active skills: 62

## Active skills

### software-workflows

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `app-audit` | automatic | either | 2026-10-27 | 2026-12-29 | Whole-app readiness check with fixes: before a first release or deploy, or before an initial build's PR. | `ci`, `verify` | No external side effects |
| `blast-radius` | supporting | either | 2026-10-27 | 2026-12-24 | What a change could break elsewhere, proved by running code. | `writing` | No external side effects |
| `code-review` | automatic | either | 2026-10-27 | 2026-12-29 | Review a branch, PR or diff with fresh reviewers, for standards and against the spec. Holds the model roles and review order. | `blast-radius` | No external side effects |
| `debug` | automatic | lead | 2026-10-27 | 2026-12-03 | Find and fix the cause of a bug or slowdown when the cause isn't known. | `app-audit`, `verify` | No external side effects |
| `defend` | automatic | either | 2026-10-27 | 2026-10-26 | Help Elias understand a software change well enough to defend it to a reviewer. | `how`, `why` | No external side effects |
| `dogfood` | explicit | either | 2026-10-27 | 2026-12-22 | On request: use a running product as a real person would, looking for problems beyond function. | `verify` | No external side effects |
| `domain-modeling` | supporting | either | 2026-10-27 | 2026-10-05 | Settle a codebase's terms and decisions in GLOSSARY.md and ADRs. | none | No external side effects |
| `full-send` | explicit | either | 2026-10-27 | 2026-12-29 | On request: take approved work to a merge ("full send") or to a PR ready for Elias to merge ("full stop"), or watch an open PR through checks and review. | `implement` | Full Send authorizes task-branch work, PR creation/updates, necessary review replies, up to two `friction` issues per delivery in Elias's own repositories, CI reruns, auto-merge/queue management, guarded merge after all gates pass, and closing the delivered ticket. Full Stop authorizes the same except merging: it only disables auto-merge or leaves the queue, and never merges. Watching a PR is read-only unless the task already authorizes fixes, pushes or replies; it never rebases, force-pushes, merges, enters a merge queue, enables auto-merge, or approves CI runs. Deployment, production operations, valuable-data deletion, paid actions, and unrelated services require separate authority. |
| `grill-with-docs` | automatic | lead | 2026-10-27 | 2026-12-23 | Settle what software should do through rounds of questions, and record the scope and decisions. | `domain-modeling`, `grilling` | No external side effects |
| `implement` | automatic | either | 2026-10-27 | 2026-12-29 | Build approved software work with proof, the right review and a PR: one change, one ticket, or a set of tickets in turn or at once. For an unknown bug, use debug. | `code-review`, `debug`, `handoff`, `pickup`, `pr`, `pr-feedback`, `retro`, `verify` | Authorizes each approved ticket's task branch, PR, necessary review replies, CI reruns, guarded merge, closing the delivered ticket, and up to two `friction` issues per delivery in Elias's own repositories by default; for an approved set, also auto-merge/queue management and completion tracker updates; in T3 Code, also the relay handoff, successor thread launch and settling of the predecessor (Full Stop and Claude Projects leave the PR for Elias; a local-only request stops locally); unrelated tracker changes, deployment, production operations, paid actions, valuable-data deletion, unrelated services and unrelated work require separate authority. |
| `modernize` | explicit | either | 2026-10-27 | 2026-10-26 | On request: reassess an aging PR, and rebase or update it only if it's still useful. | `code-review`, `pr-feedback`, `verify` | Assessment is read-only; a deliberate modernize/rebase request authorizes updating that task branch only (stopping if auto-merge or a merge queue is armed unless disabling them or Full Stop/Full Send is authorized), never merging, closing, changing the PR base, or rewriting product scope. |
| `pr` | automatic | either | 2026-10-27 | 2026-12-24 | Use when writing a PR body. | none | No external side effects |
| `pr-feedback` | automatic | either | 2026-10-27 | 2026-12-24 | Work through review comments already left on a PR. | `verify` | Evaluates PR comments and implements accepted local fixes; posts replies and resolves review threads only within existing task authority, keeping drafts otherwise. |
| `release` | explicit | either | 2026-10-27 | 2026-12-22 | On request: prepare or carry out a release, pull request, deployment or publication. Preparing doesn't authorise it. | `code-review`, `verify` | Executes only external release actions authorized in the current task; preparation and readiness never grant merge, deploy, publish, tag, or message authority. |
| `security-audit` | explicit | either | 2026-10-27 | 2026-12-22 | On request: a full, deliberate security audit of a repository, with verified findings. | `security` | No external side effects |
| `to-spec` | automatic | lead | 2026-10-27 | 2026-12-29 | Turn this conversation into a short spec on the issue tracker. Skip it when the work fits one session. | `domain-modeling` | Synthesizes the spec, confirms test seams, and publishes it to the configured issue tracker with the `ready-for-agent` label; keeps a local draft when external mutation is not authorized or tracker details are unavailable. |
| `to-tickets` | automatic | lead | 2026-10-27 | 2026-12-24 | Break a plan or spec into tickets with their blocking links. | `to-spec` | Publishes approved tickets and blocking or native sub-issue links to the configured tracker only after breakdown approval; never closes or edits a parent issue's fields, and keeps local drafts when external mutation is not authorized. |
| `triage` | automatic | lead | 2026-10-27 | 2026-12-24 | Sort issues and outside PRs: check they're real, recommend what to do and write briefs for agents. | `domain-modeling`, `grilling` | Recommends category and state transitions and waits for maintainer direction (or confirms quick overrides) before changing tracker labels, posting disclaimer-prefixed comments, or closing `wontfix` issues. |
| `verify` | automatic, supporting | either | 2026-10-27 | 2026-12-24 | Prove that software or a file does what was agreed, and set up a project's checks. | none | No external side effects |
| `wayfinder` | explicit | lead | 2026-10-27 | 2026-12-22 | On request: map decisions as tickets when the destination is known but the route isn't. | `domain-modeling`, `grilling`, `prototype`, `research` | Planning-only by default unless an effort's Notes explicitly carry execution into the map; creates, claims, comments on, updates, and closes map and decision issues on the configured tracker (keeping local drafts when external mutation is not authorized), without implementing deliverables or opening PRs for research branches. |

### engineering-specialists

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `ci` | automatic, supporting | either | 2026-10-27 | 2026-11-01 | Build, fix or review CI workflows, including a new repository's first one. | `security` | No external side effects |
| `ios` | supporting | either | 2026-10-27 | 2026-10-26 | Build, run, debug and profile iOS or SwiftUI apps with Xcode and the simulator. | `accessibility`, `apple-design`, `swift` | No external side effects |
| `observability` | automatic, supporting | either | 2026-10-27 | 2026-10-26 | Logs, metrics, traces, alerts and runbooks for something running in production. | none | No external side effects |
| `payments` | supporting | either | 2026-10-27 | 2026-12-29 | Build or check payments and subscriptions: money, webhooks and idempotency. | `security` | No external side effects |
| `react` | supporting | either | 2026-10-27 | 2026-12-29 | Write or review React components, state, effects and performance. | none | No external side effects |
| `security` | automatic, supporting | either | 2026-10-27 | 2026-10-26 | Threat-model, harden or review code that handles credentials, permissions, untrusted input or private data. | none | No external side effects |
| `supabase` | supporting | either | 2026-10-27 | 2026-12-29 | Supabase migrations, Auth, row-level security, Storage and Edge Functions. | `security` | Confirms project and local/remote target, previews mutations, and distinguishes direct database credential authority; never infers a production target from local configuration. |
| `swift` | supporting | either | 2026-10-27 | 2026-12-25 | Swift language, concurrency, testing and performance. | none | No external side effects |

### frontend-and-design

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `accessibility` | automatic, supporting | either | 2026-10-27 | 2026-12-25 | Build or audit accessible interfaces: semantics, keyboard, focus, forms, contrast and motion. | none | No external side effects |
| `apple-design` | supporting | either | 2026-10-27 | 2026-12-11 | Design or review interfaces for Apple platforms against the current guidelines. | `accessibility`, `interface-design` | No external side effects |
| `craft-review` | explicit | either | 2026-11-01 | 2026-12-29 | On request: diagnose why a working web interface feels unfinished, without changing it. | `accessibility`, `debug`, `interface-design`, `motion`, `ui-polish`, `verify` | No external side effects |
| `interface-design` | automatic | either | 2026-10-27 | 2026-12-29 | Design a new interface or visual direction, or redesign one, from references to an approved direction. | `accessibility`, `grilling`, `implement`, `verify` | Never authorizes external writes, paid actions, or private-data disclosure on its own, except Elias's standing authority to save references he approved to a private Mobbin collection and, during design work, to create and update private artifacts, the project's design mirror and on-request Design canvases, and to keep his private taste note in 3ixas/ekit-plans current; sharing or publishing any design always needs his yes and the NDA/client provider check still applies (consequential visual decisions also require approval before implementation). |
| `libraries-dev` | supporting | either | 2026-10-27 | 2026-12-24 | Libraries.dev UI effects (animated borders, AI thinking states, voice glow, bot avatars): where they fit and how to use them. | none | No external side effects |
| `motion` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | Interface animation, gestures and transitions, and video or animation rendered from code. | `accessibility`, `interface-design` | No external side effects |
| `prototype` | automatic | either | 2026-10-27 | 2026-12-21 | Build a throwaway version to see whether something works, feels right or looks right. | `interface-design` | Never authorizes external writes, paid actions, or private-data disclosure on its own, except creating and updating private artifacts for explanation pages and design work; sharing any page beyond Elias needs his yes and the NDA/client provider check still applies. |
| `ui-polish` | automatic | either | 2026-10-27 | 2026-12-29 | Refine an existing interface: type, colour, spacing, states and copy. Also stress-test a screen or hunt small visual faults. | `accessibility`, `interface-design` | No external side effects |
| `user-research` | automatic | either | 2026-10-27 | 2026-12-29 | Plan or make sense of user interviews, usability tests and other user evidence. | none | No external side effects |

### research-and-decisions

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `compare` | automatic | either | 2026-10-27 | 2026-10-26 | Build several competing approaches equally far and judge them against one brief. | none | No external side effects |
| `hill-climb` | explicit | either | 2026-11-12 | 2026-12-29 | On request: work through a difficult problem in measured rounds of experiments within an agreed limit. | `code-review`, `compare`, `debug`, `grill-with-docs`, `grilling`, `implement`, `skill-authoring`, `verify` | No external side effects |
| `how` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | How something in a codebase works, or where new code should live. For the reasons behind it, use why. | none | No external side effects |
| `ideate` | automatic | either | 2026-10-27 | 2026-10-26 | Come up with ideas and present the strongest to pick from. Not for testing an idea he already has. | `grill-with-docs`, `grilling`, `obsidian`, `product-thinking`, `research` | No external side effects |
| `product-thinking` | automatic | either | 2026-10-27 | 2026-12-25 | Test whether a product idea is worth building: hard questions, a verdict and the cheapest test. | `grill-with-docs`, `grilling`, `obsidian`, `research` | No external side effects |
| `research` | automatic | either | 2026-10-27 | 2026-12-24 | Investigate a question in primary sources and answer it with citations. | none | No external side effects |
| `strategy` | automatic | either | 2026-10-27 | 2026-12-29 | Create or update STRATEGY.md: a project's purpose, principles, goal numbers and direction. | `grilling`, `research` | No external side effects |
| `why` | automatic, supporting | either | 2026-10-27 | 2026-12-24 | Why code or a decision is the way it is: history, rationale, regressions and thresholds. For how it runs, use how. | none | No external side effects |

### writing-and-artifacts

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `images` | automatic | either | 2026-10-27 | 2026-12-29 | Generate or edit images, then check the result against the brief. | none | No external side effects |
| `writing` | automatic | either | 2026-10-27 | 2026-11-12 | Draft, edit or review emails, essays, posts, docs and other prose, in Elias's voice when it's his. | none | No external side effects |
| `writing-for-agents` | supporting | either | 2026-10-27 | 2026-10-26 | Write or revise AGENTS.md, SKILL.md, prompts and other text that agents read. | none | No external side effects |

### knowledge-and-productivity

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `email-assistant` | explicit | either | 2026-10-27 | 2026-10-26 | On request: triage personal Gmail, with prepared replies and cleanup proposals. | none | Invocation authorizes Gmail reads, analysis, and chat proposals only, not Gmail mutations; sending requires approval of exact recipients and final content (saving a draft is separate from sending), and deletes, unsubscribes, filters, settings, or task/calendar writes require a separate explicit request. |
| `obsidian` | automatic | either | 2026-10-27 | 2026-12-11 | Find, write or update notes in the Obsidian vault, and review personal direction and focus. | none | A direct instruction to create or update a resolved note authorizes that scoped vault write; previews consequential structural changes first, and leaves task or Calendar mutations to separately authorized provider actions. |
| `planning` | explicit | either | 2026-10-27 | 2026-12-22 | On request: plan the week or tomorrow, or run the Sunday review, in Todoist. Not for ordinary task edits. | `grilling`, `obsidian` | Authorizes reads and planning discussion; Elias's decisions authorize the specific Todoist task, Things milestone and note changes; nothing in Things is ever deleted, while other deletion, completion, integrations, and messages require their own authority. |

### personal-workflows

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `dinner-decider` | automatic | either | 2026-10-27 | 2026-12-24 | Choose dinner for Elias and a companion, then give the exact recipe. | none | No external side effects |

### agent-system

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `grilling` | automatic | lead | 2026-10-27 | 2026-12-23 | Settle a plan, decision or idea outside software through rounds of questions. Also to stress-test his thinking. | none | No external side effects |
| `handoff` | automatic | either | 2026-10-27 | 2026-12-16 | Write a handoff so that another agent can continue this work. | none | No external side effects |
| `learn` | explicit | either | 2026-10-27 | 2026-12-22 | On request: a long learning journey over several topics, with tracks, records and route reviews. | `grilling`, `research`, `teach`, `verify` | No external side effects |
| `pickup` | automatic | either | 2026-10-27 | 2026-12-16 | Resume or take over a handoff, PR, branch or agent chat, checking its claims first. | `modernize`, `verify` | No external side effects |
| `retro` | automatic | either | 2026-10-27 | 2026-12-29 | Review sessions for lessons, repeated faults, preferences and filed complaints, or update EKit for a new model. | `obsidian`, `skill-authoring`, `skill-review`, `writing`, `writing-for-agents` | A Retro request authorizes recommendations only; durable writes, EKit edits, issues, PRs and syncs need approval of the specific item, except Elias's standing authority to keep his private taste note in 3ixas/ekit-plans current, and to comment on, label and close `friction` issues in his own repositories during a complaint review. |
| `skill-authoring` | automatic | either | 2026-10-27 | 2026-12-29 | Create or change an approved EKit skill: format, sources, invocation and tests. | `skill-review`, `verify`, `writing-for-agents` | No external side effects |
| `skill-review` | automatic | either | 2026-10-27 | 2026-12-24 | Decide whether a skill, repository or upstream update belongs in EKit, or an old skill should go. | none | No external side effects |
| `teach` | explicit | either | 2026-10-27 | 2026-12-22 | On request: be taught, quizzed or drilled on one topic until it sticks. Not for a quick explanation. | none | No external side effects |
| `wait-what` | automatic | either | 2026-10-27 | 2026-10-26 | The last message didn't land: explain it again, plainly. | none | No external side effects |
| `workflows` | automatic | either | 2026-12-29 | 2026-12-29 | Start here to build a product, feature or iPhone app, design an interface, fix a bug, speed something up, change live data, research a decision, market something, run a live product or change EKit. Also says which EKit skill to use, whether this thread has the right one, or what changed. | `accessibility`, `app-audit`, `apple-design`, `compare`, `debug`, `grill-with-docs`, `grilling`, `hill-climb`, `implement`, `interface-design`, `ios`, `learn`, `motion`, `observability`, `payments`, `planning`, `product-thinking`, `prototype`, `release`, `research`, `retro`, `skill-authoring`, `skill-review`, `strategy`, `swift`, `teach`, `to-spec`, `to-tickets`, `triage`, `ui-polish`, `user-research`, `verify`, `writing`, `writing-for-agents` | Picking a route authorises nothing; merging, publishing, spending, sending and deleting need Elias's yes, as the skill that does the step sets out. |

## Workflow paths

| Situation | Usual path |
|---|---|
| Build a web product or feature | `workflows` → `grill-with-docs` (agree it) → `prototype` (only what's uncertain) → rough running version → `implement` → `verify` → on Elias's yes, `release` |
| Design or redesign an interface | `workflows` → `interface-design` (references, directions, his pick) → stress it with `accessibility` → one real screen in the product → `implement` → `ui-polish` |
| Fix a bug or speed something up | `workflows` → `debug` → `implement` |
| Research a decision | `workflows` → `research` → when options need building, `compare` → Elias decides → record it |
| Change EKit | `workflows` → `retro` or `skill-review` → Elias approves the change → `skill-authoring` → `implement` → sync the Mac after his merge |
| Build an iPhone app | `workflows` → the web product and interface routes → `ios` on his phone early → live with it → outside testers → `release` |
| Market or sell something | `workflows` → `product-thinking` (one narrow buyer) → `user-research` → `writing` (one message, page and price) → first customers by hand → launch |
| Look after a live product or its data | `workflows` → `triage` (one weekly list) → `debug` or `implement` → `observability` |
| Test whether an idea is worth building | `product-thinking` → run the cheapest test → build, reshape or drop |
| Write something in Elias's voice | `writing` → he sends it |
| Learn a subject (`learn` when it takes several topics) | `teach` |
| Plan the week or tomorrow | `planning` → one yes to the whole plan |
