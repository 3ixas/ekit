# EKit and skill improvements

Use when a reviewed session reveals friction in an EKit skill, routing decision, workflow handoff, shared instruction, or role/delegation pattern — or whenever the user asks for an EKit-focused or multi-session retrospective.

## Gather session evidence

Default to the current session. Expand to multiple recent sessions only when the user asks for a multi-session or periodic EKit retro, using the host's available conversation history, thread list/reads, local transcripts, or PR `Routing:` outcomes where accessible.

Ground every candidate in a specific turn, tool outcome, handoff, escalation, or correction. When reviewing multiple sessions, group repeated friction into one candidate citing each instance rather than listing anecdotes separately.

## Diagnostic lenses

Inspect how EKit itself performed across five areas:

- **Skill routing and triggers**: Did the wrong skill load, did no skill load when an active EKit skill should have owned the request, was a supporting skill missed, or did an explicit-only trigger fail to match how the user naturally asks? Check whether an apparent routing or behaviour failure was actually host sync drift (either the installed skill listing disagrees with the Skill catalogue/canonical source, or the installed skill content lags behind the canonical source).
- **Skill behaviour and handoffs**: Did a loaded skill have a missing step, ambiguous completion criterion, poor default, stale host/tool assumption (across Codex, Claude Code, OpenCode, Antigravity, or T3 Code), no-op or bloated rule, or awkward seam between skills in a workflow path (for example `grill-with-docs` → `to-spec` → `to-tickets` → `implement` → `verify`)?
- **Shared instructions**: Did a rule in EKit's shared global instructions (`config/AGENTS.md`) miss a recurring cross-project failure, conflict with a skill, go unread, or belong inside a specific skill or repo standard instead of global context?
- **Role and delegation friction**: Did a role handoff, escalation brief, cross-role review loop, or delegation instruction cause avoidable rework? Record workflow and brief defects as concrete skill or instruction candidates. Keep actual model swaps and Role Table changes with the Lead's `Routing:` review process — note a run as input to the next routing review rather than proposing a Role Table change from one session.
- **Repeated review findings**: when the same finding recurs across EKit's own PRs, apply Step 3's rule: propose a check in `scripts/skills.py check` or a unit test rather than another written rule.
- **Capability gaps**: Did the session(s) expose a recurring cross-project workflow that no active skill owns (or where a candidate or paused skill fits)? Propose a `skill-review` intake candidate rather than inventing a new skill from a one-off task.

## Inspect the actual source before proposing

Never propose an EKit edit from memory alone:

- For **routing, trigger, and skill-discovery** findings, check `which-skill`'s generated Skill catalogue and the host's installed skill listing alongside the target skill's frontmatter description.
- For **behaviour, handoff, or instruction** findings, always read the actual target skill's `SKILL.md` and relevant linked reference(s), or `config/AGENTS.md` — never propose a behaviour edit from the catalogue summary alone.
- Prefer the canonical EKit repository when accessible; otherwise read the installed runtime copy and note that clearly. When sync drift could explain the session, compare the installed runtime copy against the canonical source when accessible.

Diagnose the failure mode so the proposal fixes the actual cause:

- **Missing rule or step**: propose the smallest checkable instruction at the exact step where the agent acts.
- **Undiscoverable or unread rule**: an equivalent rule already exists but was buried, unlinked at the decision point, or mismatched its trigger — fix placement, linking, or trigger wording instead of duplicating it or shouting louder.
- **Conflict or no-op bloat**: reconcile the contradiction or prune deadweight rather than layering another rule on top.
- **Sync drift**: report a local sync or doctor gap rather than a skill bug.

## Scope bar and privacy

Keep repo-local quirks out of EKit:

- **Defect in an existing EKit skill or shared instruction** (broken assumption, unclear step, routing miss, handoff seam): a single well-evidenced session is enough for an EKit candidate.
- **New global preference, new shared-instruction rule, or new-skill candidate**: require cross-project evidence (observed across more than one project); repeated friction confined to one repository stays repo-local (`AGENTS.md`, `CODING_STANDARDS.md`, repo checks, or a project skill).
- **Project facts and personal facts**: keep them out of EKit (`skills/`, `config/AGENTS.md`, and other EKit files); route project facts to project docs and personal knowledge to `obsidian`.
- **Public-repo hygiene**: EKit's source is maintained publicly. Never copy private repository secrets, internal identifiers, or sensitive transcript excerpts into EKit files or public issues; use sanitised summaries or private pointers.

## Propose, then land approved changes

Number each EKit candidate with: **evidence → target file/section → diagnosis (missing / undiscoverable / conflict / bloat / sync / capability gap) → proposed change → scope and destination**. Separate concrete tweaks to existing EKit files from larger refactors or new-skill candidates that belong in `skill-review`. For larger changes, new-skill candidates, or when the canonical EKit checkout is inaccessible, you may include a ready-to-run, sanitised EKit change brief alongside the recommendation (with target files, diagnosis, proposed change, and verification scenarios) without mutating anything.

A Retro request authorizes recommendations and read-only handoff briefs only — never EKit edits, issue creation, PRs, merges, or local syncs. After the user approves concrete EKit proposals:

- **Small, approved fixes to an existing skill or shared instruction** (when the canonical EKit repository is accessible and applying them is approved): route through `skill-authoring` in a **clean git worktree** off the canonical EKit checkout — never edit generated runtime copies or dirty the canonical `main` checkout. Update bundle metadata and regenerate the Skill catalogue, run the repository's validation checks, and respect normal PR, merge, and post-merge local sync authority.
- **Larger changes, new-skill candidates, or when the EKit checkout is inaccessible**: route through `skill-review` / `skill-authoring` by filing a structured GitHub issue on the EKit repository (only when issue filing is approved) or handing off the sanitised EKit brief for a dedicated EKit session.
