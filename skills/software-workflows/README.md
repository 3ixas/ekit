# Software Workflows

`explicit` means user-requested in natural language or dictation; special command syntax is optional. Model loading remains enabled, and action permissions remain separate.


Take software from uncertainty through implementation, review, proof, and release.

GitHub issue and pull-request state is handled through the local `gh` CLI or its `gh api` wrapper. Run GitHub CLI/API commands in a host/keyring-enabled context when the sandbox cannot see the macOS keyring. A sandbox-only invalid-token or connection result is not enough to declare the session unauthenticated; verify in the host context first. Use the most efficient supported GitHub capability for the task. Prefer `gh`/`gh api` for structured issue state; use another supported capability when it is materially better or the CLI is unavailable. If no capability is available, preserve drafts and report the blocker. Never use `--insecure-storage` or put a token in plaintext.
| Skill | Invocation | Purpose |
|---|---|---|
| `security-audit` | explicit | Audit repository security with deterministic coverage, isolated hunters, independent verification, validated findings, and explicit execution blockers. |
| `app-audit` | automatic | Run a whole-app web or mobile readiness pass at Elias's checkpoints or on request, fix material defects, recheck routes, metadata, agent readiness, interactions, accessibility, craft and runtime hygiene, and keep what it proved as CI gates. |
| `code-review` | automatic | Review a diff or PR along Standards and Spec axes; automatically choose regular or deep structural review, honour explicit depth requests, and separate regressions from optional improvements. |
| `debug` | automatic | Diagnose and fix unexpected software behaviour through reproduction, causal evidence, root-cause correction, and regression proof. |
| `defend` | automatic | Help Elias understand and defend a completed or proposed software change through code-grounded explanation, challenge, teaching, and a final reviewer-facing defence. |
| `dogfood` | explicit | Exercise a running product change as a real user to find experience, coherence, and quality problems beyond functional correctness. |
| `domain-modeling` | supporting | Model domain concepts, states, invariants, transitions, and language when software behaviour depends on a clear conceptual structure. |
| `blast-radius` | supporting | Find what a proposed or implemented change could break beyond direct symbol callers and rank safety claims by evidence. |
| `implement` | automatic | Build one approved change or ticket, or an approved set in turn or at once, with proof, the review its size calls for, and a separate PR each. |
| `full-send` | explicit | Carry approved work to a merge once every gate passes (Full Send) or to a PR ready for Elias to merge (Full Stop), or watch an open PR. |
| `modernize` | explicit | Reassess an aging PR against current intent and architecture before an authorized branch update. |
| `pr-feedback` | automatic | Evaluate and resolve feedback already left on a pull request, preserving the full review conversation and verifying accepted changes. |
| `pr` | automatic | Write a pull request body with a visual before-and-after comparison, evidence, and merge danger. |
| `release` | explicit | Prepare and execute an authorized software release, pull request, deployment, or publication with exact-target evidence and rollback thinking. |
| `grill-with-docs` | automatic | Define nontrivial software work through exhaustive clarification and repository evidence, then write durable agreed scope. Use when the problem or product behaviour is not yet clear enough to implement. |
| `to-spec` | automatic | Convert confirmed scope into a short, decisions-first spec with assumptions, examples, explanation-page links, acceptance checks, and exclusions; skipped when the work fits one session. |
| `to-tickets` | automatic | Split an approved specification into dependency-aware vertical slices and prepare GitHub Issues with observable acceptance evidence. |
| `triage` | automatic | Triage GitHub issues or pull requests by validating evidence, finding duplicates, reproducing when needed, and recommending the accountable next action. |
| `verify` | automatic, supporting | Prove acceptance claims; automatically establish missing project verification guidance during implementation and maintain affected journeys. |
| `wayfinder` | explicit | Navigate large work whose destination is known but whose route requires research, prototypes, or dependent decisions before a specification can exist. |
## Common paths

- Delivery modes: implementation requests default to Full Send and guarded merge. Add “Full Stop” to monitor and fix each PR until ready for human merge. Natural language and dictation count.
- A set of tickets: `implement` runs them in turn, or at once when asked, with a separate PR each and merges one at a time.
- Aging PR: `modernize` → MODERNIZE, REWORK or CLOSE recommendation, with only authorized branch updates.

- Deliberate repository security audit: explicit `security-audit` → verified report and unresolved blockers → separately scoped remediation. Ordinary security work stays with `security`.

- App nearing release: app-audit → local fixes and recheck → release when separately authorized.

- Small settled change: `implement` (proof, tests, CI and PR, with no separate review). Ordinary changes get one reviewer and one check of the fixes; high-risk ones get two reviewers and up to three rounds.
- Unexpected or broken behaviour: `debug` → supporting specialists → `verify`.
- Nontrivial product work: `grill-with-docs` → `to-spec` → `to-tickets` → `implement` → final `verify`.
- Nontrivial interface work: `grill-with-docs` → `interface-design` (reference review, direction exploration, sign-off in `DESIGN.md`) → `to-spec` → `to-tickets` → `implement` → `ui-polish` → `verify`.
- Unclear route: `wayfinder` → research or prototypes → `grill-with-docs`.
- Completed change: `code-review` when review is needed; `defend` when understanding is needed; then `release` when authorized.

`merge-conflicts` was retired on 2026-10-05 after Matt Pocock removed its upstream source as no longer needed; Git history retains it.
