# EKit and skill improvements

Default to the current session, and read more only for a multi-session or periodic retro. Tie every candidate to a specific turn, tool outcome, handoff, escalation or correction. Group repeated friction into one candidate that cites each instance.

## Where to look

- **Routing and triggers.** The wrong skill loaded, none loaded when one should have owned the request, a supporting skill was missed, or an explicit-only trigger doesn't match how the user naturally asks. Check first whether it was sync drift: the installed listing or content lags behind the canonical source.
- **Skill behaviour and handoffs.** A missing step, ambiguous completion criterion, poor default, stale host or tool assumption, rule that changes nothing, or awkward seam between skills in a path such as `grill-with-docs` → `to-spec` → `to-tickets` → `implement` → `verify`.
- **Shared instructions.** A rule in `config/AGENTS.md` missed a recurring cross-project failure, conflicts with a skill, went unread, or belongs in one skill or a repo standard.
- **Roles and delegation.** A handoff, escalation brief, cross-role review or delegation instruction caused avoidable rework. Propose fixes to the workflow or brief. Model swaps and role-table changes belong to the Lead's `Routing:` review: note the run as input to it, and never propose a role-table change from one session.
- **Repeated review findings** across EKit's own PRs: propose a repository check or unit test, as `SKILL.md` step 3 says.
- **Capability gaps.** A recurring cross-project workflow that no active skill owns, or that a candidate or paused skill fits. Propose an admission review through `skill-authoring`, not a new skill from a one-off task.

## Inspect the source before proposing

Never propose an EKit edit from memory.

- For routing, triggers and discovery, check the `workflows` skill's generated Skill catalogue, the host's installed listing and the target skill's description.
- For behaviour, handoffs or instructions, read the target `SKILL.md` and its relevant references, or `config/AGENTS.md`. The catalogue summary isn't enough.
- Prefer the canonical EKit repository. Otherwise read the installed copy and say so. Compare the two when drift could explain the session.

Then fix the actual cause:

- **Missing rule or step:** the smallest checkable instruction, at the step where the agent acts.
- **Undiscoverable or unread:** an equivalent rule exists but was buried, unlinked or badly triggered. Fix its placement, link or trigger; don't duplicate it or word it more strongly.
- **Conflict or bloat:** reconcile or prune; don't layer another rule on top.
- **Sync drift:** report a sync or doctor gap, not a skill bug.

## Scope and privacy

- **A defect in an existing EKit skill or shared instruction:** one well-evidenced session is enough.
- **A new global preference, shared rule or new skill:** needs evidence from more than one project. Friction confined to one repository stays there, in `AGENTS.md`, `CODING_STANDARDS.md`, checks or a project skill.
- **Project and personal facts** stay out of EKit. Project facts go to project docs, personal knowledge to the user's own notes.
- **EKit is public.** Never copy private repository secrets, internal identifiers or sensitive transcript excerpts into its files or issues. Use sanitised summaries or private pointers.

## Propose, then land approved changes

Number each candidate: **evidence → target file and section → diagnosis (missing, undiscoverable, conflict, bloat, sync or capability gap) → proposed change → scope and destination**. Separate concrete tweaks from larger refactors or new skills, which need the `skill-authoring` skill's `references/admission.md` first. For those, or when the canonical checkout is out of reach, you may add a sanitised, ready-to-run brief with target files, diagnosis, proposed change and verification scenarios.

A Retro request authorizes recommendations and read-only briefs only: never EKit edits, issues, PRs, merges or local syncs, apart from the complaints an EKit delivery files. After approval:

- **Small fixes to an existing skill or shared instruction:** use `skill-authoring` in a **clean git worktree** off the canonical checkout. Never edit generated runtime copies or dirty the canonical `main`. Update the metadata, regenerate the Skill catalogue, run the repository's checks, and keep to normal PR, merge and sync authority.
- **Larger changes, new skills, or no access to the checkout:** use `skill-authoring`, which judges first and then writes, through a GitHub issue on the EKit repository (only when filing it is approved) or a sanitised brief for a dedicated EKit session.
