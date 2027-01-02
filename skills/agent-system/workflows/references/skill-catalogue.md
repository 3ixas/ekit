# EKit Skill Catalogue

Generated: 2027-01-02 (the latest added or reviewed date among active skills; as fresh as the last EKit sync).
Active skills: 44

## Active skills

### software-workflows

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `app-audit` | automatic | either | 2026-10-27 | 2026-12-29 | Whole-app readiness check with fixes: before a first release or deploy, or before an initial build's PR. Also use the product as a real person would, looking for problems beyond function. | `ci`, `verify` | No external side effects |
| `code-review` | automatic | either | 2026-10-27 | 2026-12-30 | Review a branch, PR or diff with fresh reviewers, or prove what a change could break elsewhere. Holds the model roles and review order. | none | No external side effects |
| `domain-modeling` | supporting | either | 2026-10-27 | 2026-12-29 | Settle a codebase's terms and decisions in GLOSSARY.md and ADRs. | none | No external side effects |
| `full-send` | explicit | either | 2026-10-27 | 2026-12-30 | On request: take approved work to a merge ("full send") or to a PR ready for Elias to merge ("full stop"), or watch an open PR through checks and review. | `implement` | Full Send authorizes task-branch work, PR creation/updates, necessary review replies, up to two `friction` issues per delivery in Elias's own repositories, CI reruns, auto-merge/queue management, guarded merge after all gates pass, and closing the delivered ticket. A merge that goes live, changes how stored data, money or access works, can't be reverted, widens what agents may do, or skips a stop Elias was due waits for his yes. Full Stop authorizes the same except merging: it only disables auto-merge or leaves the queue, and never merges. Watching a PR is read-only unless the task already authorizes fixes, pushes or replies; it never rebases, force-pushes, merges, enters a merge queue, enables auto-merge, or approves CI runs. Deployment, production operations, valuable-data deletion, paid actions, and unrelated services require separate authority. |
| `grill-with-docs` | automatic | lead | 2026-10-27 | 2026-12-23 | Settle what software should do through rounds of questions, and record the scope and decisions. | `domain-modeling`, `grilling` | No external side effects |
| `implement` | automatic | either | 2026-10-27 | 2026-12-30 | Build approved software work with proof, the right review and a PR: one change, one ticket, or a set of tickets in turn or at once. For an unknown bug, use workflows. | `code-review`, `handoff`, `pickup`, `pr`, `retro`, `verify` | Authorizes each approved ticket's task branch, PR, necessary review replies, CI reruns, guarded merge, closing the delivered ticket, and up to two `friction` issues per delivery in Elias's own repositories by default; for an approved set, also auto-merge/queue management and completion tracker updates; in T3 Code, also the relay handoff, successor thread launch and settling of the predecessor (Full Stop, and the merges `full-send` lists as waiting for his yes, leave the PR for Elias; a local-only request stops locally); unrelated tracker changes, deployment, production operations, paid actions, valuable-data deletion, unrelated services and unrelated work require separate authority. |
| `pr` | automatic | either | 2026-10-27 | 2026-12-29 | Write a PR body, or work through review comments already left on a PR. | `verify` | Evaluates PR comments and implements accepted local fixes; posts replies and resolves review threads only within existing task authority, keeping drafts otherwise. |
| `release` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | Prepare a release, deployment or publication. Carrying it out needs Elias's yes. Also logs, metrics, traces, alerts and runbooks for something live. | `code-review`, `verify` | Executes only external release actions authorized in the current task; preparation and readiness never grant merge, deploy, publish, tag, or message authority. |
| `security-audit` | automatic, supporting, explicit | either | 2026-10-27 | 2026-12-29 | Threat-model, harden or review code that handles credentials, permissions, untrusted input or private data. On request: a full audit of a whole repository, with verified findings. | none | No external side effects |
| `to-spec` | automatic | lead | 2026-10-27 | 2026-12-29 | Turn this conversation into a short spec on the issue tracker. Skip it when the work fits one session. | `domain-modeling` | Synthesizes the spec, confirms test seams, and publishes it to the configured issue tracker with the `ready-for-agent` label; keeps a local draft when external mutation is not authorized or tracker details are unavailable. |
| `to-tickets` | automatic | lead | 2026-10-27 | 2026-12-29 | Break a plan or spec into tickets with their blocking links. | `to-spec` | Publishes approved tickets and blocking or native sub-issue links to the configured tracker only after breakdown approval; never closes or edits a parent issue's fields, and keeps local drafts when external mutation is not authorized. |
| `triage` | automatic | lead | 2026-10-27 | 2026-12-30 | Check and sort issues and outside PRs, and write briefs for agents. | `domain-modeling`, `grilling` | Recommends category and state transitions and waits for maintainer direction (or confirms quick overrides) before changing tracker labels, posting disclaimer-prefixed comments, or closing `wontfix` issues. |
| `verify` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | Prove that software or a file does what was agreed, and set up a project's checks. | none | No external side effects |
| `wayfinder` | automatic | lead | 2026-10-27 | 2026-12-29 | Map decisions as tickets when the destination is known but the route isn't, and it won't fit one session. | `domain-modeling`, `grilling`, `prototype`, `research` | Planning-only by default unless an effort's Notes explicitly carry execution into the map; unless Elias asked for a map, agrees the destination with him before creating any map or ticket, and treats a map that was only mentioned or come across as context; otherwise creates, claims, comments on, updates, and closes map and decision issues on the configured tracker (keeping local drafts when external mutation is not authorized), without implementing deliverables or opening PRs for research branches. |

### engineering-specialists

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `ci` | automatic, supporting | either | 2026-10-27 | 2026-12-30 | Build, fix or review CI workflows, including a new repository's first. | `security-audit` | No external side effects |
| `ios` | supporting | either | 2026-10-27 | 2026-12-29 | Design, build, run, debug and profile apps for Apple platforms: Swift, SwiftUI, Xcode and the simulator. | `interface-design`, `ui-polish` | No external side effects |
| `payments` | supporting | either | 2026-10-27 | 2026-12-29 | Build or check payments and subscriptions: money, webhooks and idempotency. | `security-audit` | No external side effects |
| `react` | supporting | either | 2026-10-27 | 2026-12-29 | Write or review React components, state, effects and performance. | none | No external side effects |
| `supabase` | supporting | either | 2026-10-27 | 2026-12-29 | Supabase migrations, Auth, row-level security, Storage and Edge Functions. | `security-audit` | Confirms project and local/remote target, previews mutations, and distinguishes direct database credential authority; never infers a production target from local configuration. |

### frontend-and-design

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `interface-design` | automatic | either | 2026-10-27 | 2026-12-29 | Design a new interface or visual direction, or redesign one, from references to an approved direction. | `grilling`, `implement`, `verify` | Never authorizes external writes, paid actions, or private-data disclosure on its own, except Elias's standing authority to save references he approved to a private Mobbin collection and, during design work, to create and update private artifacts, the project's design mirror and on-request Design canvases, and to keep his private taste note in 3ixas/ekit-plans current; sharing or publishing any design always needs his yes and the NDA/client provider check still applies (consequential visual decisions also require approval before implementation). |
| `libraries-dev` | supporting | either | 2026-10-27 | 2026-12-29 | Libraries.dev UI effects (animated borders, AI thinking states, voice glow, bot avatars). | none | No external side effects |
| `motion` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | Interface animation, gestures and transitions, and video or animation rendered from code. | `interface-design` | No external side effects |
| `prototype` | automatic | either | 2026-10-27 | 2026-12-29 | Build a throwaway version to see whether something works, feels right or looks right. | `interface-design` | Never authorizes external writes, paid actions, or private-data disclosure on its own, except creating and updating private artifacts for explanation pages and design work; sharing any page beyond Elias needs his yes and the NDA/client provider check still applies. |
| `ui-polish` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | Refine an interface's type, colour, spacing, states or copy. Make any interface accessible. Stress-test a screen or hunt small visual faults. Also diagnose why it feels unfinished, changing nothing. | `interface-design`, `motion`, `verify` | No external side effects |

### research-and-decisions

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `hill-climb` | automatic | either | 2026-11-12 | 2026-12-29 | Work through a hard problem in measured rounds of experiments, when Elias asks or has set the work a time limit. | `code-review`, `grill-with-docs`, `grilling`, `implement`, `research`, `skill-authoring`, `verify` | A climb Elias asked for or accepted runs within the allowance agreed with him. An unrequested one starts only inside a time limit he has already set for this work, counting confirmation and review, with no paid calls; without such a limit it is only recommended. Never exceeds the allowance without his extension, and adds no authority to publish, merge, spend or delete. |
| `ideate` | automatic | either | 2026-10-27 | 2026-10-26 | Come up with ideas and present the strongest to pick from. Not for testing an idea he already has. | `grill-with-docs`, `grilling`, `obsidian`, `product-thinking`, `research` | No external side effects |
| `product-thinking` | automatic | either | 2026-10-27 | 2026-12-29 | Test whether a product idea is worth building. Also plan or make sense of user interviews, usability tests and other user evidence. | `grill-with-docs`, `grilling`, `obsidian`, `research` | No external side effects |
| `research` | automatic | either | 2026-10-27 | 2026-12-29 | Answer a question from primary sources, with citations. Also build competing approaches and judge them against one brief. | none | No external side effects |
| `strategy` | automatic | either | 2026-10-27 | 2026-12-29 | Create or update STRATEGY.md: a project's purpose, principles, goal numbers and direction. | `grilling`, `research` | No external side effects |
| `why` | automatic, supporting | either | 2026-10-27 | 2026-12-29 | How code works, where new code should live, and why it or a decision is the way it is. Also helps Elias defend a change to a reviewer. | none | No external side effects |

### writing-and-artifacts

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `images` | automatic | either | 2026-10-27 | 2026-12-30 | Generate or edit images and check them against the brief. | none | No external side effects |
| `writing` | automatic | either | 2026-10-27 | 2026-12-29 | Draft, edit or review emails, essays, posts, docs and other prose, in Elias's voice when it's his. | none | No external side effects |

### knowledge-and-productivity

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `email-assistant` | explicit | either | 2026-10-27 | 2026-10-26 | On request: triage personal Gmail, with prepared replies and cleanup proposals. | none | Invocation authorizes Gmail reads, analysis, and chat proposals only, not Gmail mutations; sending requires approval of exact recipients and final content (saving a draft is separate from sending), and deletes, unsubscribes, filters, settings, or task/calendar writes require a separate explicit request. |
| `obsidian` | automatic | either | 2026-10-27 | 2026-12-11 | Find, write or update notes in the Obsidian vault, and review personal direction and focus. | none | A direct instruction to create or update a resolved note authorizes that scoped vault write; previews consequential structural changes first, and leaves task or Calendar mutations to separately authorized provider actions. |
| `planning` | explicit | either | 2026-10-27 | 2027-01-02 | On request: plan the week or tomorrow, or run the Sunday review, in FlowSavvy. Not for ordinary task edits. | `grilling`, `obsidian` | Authorizes reads and planning discussion; Elias's decisions authorize the specific FlowSavvy task, Things milestone and note changes; nothing in Things is ever deleted, while other deletion, completion, integrations, and messages require their own authority. |

### personal-workflows

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `dinner-decider` | automatic | either | 2026-10-27 | 2026-12-24 | Choose dinner for Elias and a companion, then give the exact recipe. | none | No external side effects |

### agent-system

| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |
|---|---|---|---|---|---|---|---|
| `grilling` | automatic | lead | 2026-10-27 | 2026-12-23 | Settle a plan, decision or idea outside software through rounds of questions. Also to stress-test his thinking. | none | No external side effects |
| `handoff` | automatic | either | 2026-10-27 | 2026-12-29 | Write a handoff so that another agent can continue this work. | none | No external side effects |
| `pickup` | automatic | either | 2026-10-27 | 2026-12-30 | Catch Elias up on a thread or project. Resume or take over a handoff, PR, branch or chat, checking its claims. Or judge an aging PR. | `code-review`, `pr`, `verify` | Catching up and assessment are read-only; a deliberate modernize/rebase request authorizes updating that task branch only (stopping if auto-merge or a merge queue is armed unless disabling them or Full Stop/Full Send is authorized), never merging, closing, changing the PR base, or rewriting product scope. |
| `retro` | automatic | either | 2026-10-27 | 2026-12-30 | Review sessions for lessons, repeated faults, preferences and filed complaints, or update EKit for a new model. | `obsidian`, `skill-authoring`, `writing` | A Retro request authorizes recommendations only; durable writes, EKit edits, issues, PRs and syncs need approval of the specific item, except Elias's standing authority to keep his private taste note in 3ixas/ekit-plans current, and to comment on, label and close `friction` issues in his own repositories during a complaint review. |
| `skill-authoring` | automatic, supporting | either | 2026-10-27 | 2026-12-30 | Create, change or judge an EKit skill. Also write or revise AGENTS.md, prompts and other text that agents read. | `verify` | No external side effects |
| `teach` | explicit | either | 2026-10-27 | 2026-12-29 | On request: be taught, quizzed or drilled until it sticks, on one topic or on a long journey over several. Not for a quick explanation. | `grilling`, `research`, `verify` | No external side effects |
| `wait-what` | automatic | either | 2026-10-27 | 2026-12-30 | The last message didn't land: explain it again, plainly. | none | No external side effects |
| `workflows` | automatic | either | 2026-12-29 | 2026-12-30 | Start here to build, design, market or run a product, fix a bug, speed up or improve a codebase, change live data, research a decision or change EKit. Also says which EKit skill fits, or what changed. | `app-audit`, `ci`, `grill-with-docs`, `grilling`, `hill-climb`, `implement`, `interface-design`, `ios`, `motion`, `payments`, `planning`, `product-thinking`, `prototype`, `release`, `research`, `retro`, `skill-authoring`, `strategy`, `teach`, `to-spec`, `to-tickets`, `triage`, `ui-polish`, `verify`, `writing` | Picking a route authorises nothing; publishing, spending, sending and deleting need Elias's yes, as the skill that does the step sets out. Work he asked for merges once its gates pass, except the merges `full-send` lists as waiting for his yes. |

## Workflow paths

| Situation | Usual path |
|---|---|
| Build a web product or feature | `workflows` → `grill-with-docs` (agree it) → `prototype` (only what's uncertain) → rough running version → `implement` → `verify` → on Elias's yes, `release` |
| Design or redesign an interface | `workflows` → `interface-design` (references, directions, his pick) → stress it: longest content, phone size, keyboard → one real screen in the product → `implement` → `ui-polish` |
| Fix a bug or speed something up | `workflows` → find the cause, with a check that shows it → `implement` |
| Look for improvements across a project | `workflows` → one check, a ranked list, his pick → `implement` |
| Research a decision | `workflows` → `research` → build the options when they need it → Elias decides → record it |
| Change EKit | `workflows` → `retro` for a complaint or a lesson → Elias approves the change → `skill-authoring` → `implement` → merge and sync the Mac |
| Build an iPhone app | `workflows` → the web product and interface routes → `ios` on his phone early → live with it → outside testers → `release` |
| Market or sell something | `workflows` → `product-thinking` (one narrow buyer, then talk to a few) → `writing` (one message, page and price) → first customers by hand → launch |
| Look after a live product or its data | `workflows` → `triage` (one weekly list) → `implement` (the bug route first when the cause is unknown) → check it live |
| Test whether an idea is worth building | `product-thinking` → run the cheapest test → build, reshape or drop |
| Write something in Elias's voice | `writing` → he sends it |
| Learn a subject | `teach` |
| Plan the week or tomorrow | `planning` → one yes to the whole plan |
