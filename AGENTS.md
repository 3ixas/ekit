# EKit repository

This repository is the editable source of truth for Elias's personal skills and shared instructions across Codex, Claude Code, and OpenCode. Host-specific installed copies and instruction projections are generated output.

## Work here

- Read the root README and the relevant group README before changing a skill.
- Keep each skill under exactly one group: `skills/<group>/<skill-id>`. A skill being tried or switched off can sit under `candidates/` or `paused/` instead, and is never installed.
- Keep `SKILL.md` concise and disclose branch-specific detail through linked references.
- Record every upstream source, immutable ref, path, digest, licence, adaptation, and review date in `metadata.json`.
- Keep personal facts and project facts in their authoritative systems rather than generic skills.
- Update the maintained provenance inventory when a source disposition changes; keep private assessments outside the publication source.

## Validate and activate

Run `python3 scripts/skills.py check`, `python3 scripts/source_inventory.py check` and `python3 -m unittest discover -s tests -v` after source changes. Preview each host projection with `sync`, `claude-sync`, `opencode-sync`, `t3-sync`, and `antigravity-sync`; apply only after reviewing the exact additions, changes, removals, global instructions, and rollback path. Runtime files under `~/.agents/skills` and `~/.claude/skills` must not be edited by hand. OpenCode reads the shared `~/.agents/skills` source and the generated `~/.config/opencode/AGENTS.md` instructions. Antigravity reads the shared skills through a `~/.gemini/config/skills` link and the generated `~/.gemini/GEMINI.md` rules, which T3 Code links into each Antigravity profile.

Use `doctor`, `claude-doctor`, `opencode-doctor`, `t3-doctor`, and `antigravity-doctor` to check the generated host projections. Read [the cross-agent portability guide](docs/agent-portability.md) before changing setup or interpreting a live-session limitation.

When an EKit skill or shared-instruction change is merged during your work, merging authorizes its routine local activation: verify the merge, fast-forward the clean canonical checkout, review all host previews and rollback paths, apply the affected projections, and run all five doctors. Do this for an authorized merge or a merge observed during the active handoff; do not wait for a separate sync request. Stop and report unexpected drift, unrelated proposed removals, conflicts, an unsafe checkout, or host/sandbox denial without overwriting unrelated work. Report the merged commit, sync and doctor results, and any host not verified; a merged but unsynced change is incomplete. Structural doctors do not prove fresh-session behavior. This rule does not authorize a merge, promotion of a candidate, or publication by itself.

In a cloud thread, the canonical checkout and the hosts are on Elias's Mac, so never apply projections or run the doctors in the container: the container's copy comes from `scripts/cloud-setup.sh`, and the doctors' suggested fixes would undo it. Report the merged commit as "host sync pending on the Mac", which completes the thread's part. In a Claude Project the coordinator starts one Remote Control sync on the Mac for each batch of merges; elsewhere, start one on the Mac's `ekit` folder when the thread is linked to the Mac, or tell Elias.

Upstream updates are review inputs. `updates` never overwrites owned work. Use `skill-authoring` to judge and then adapt one, then validate and sync.

Preserve unrelated user changes. Commits use concise conventional messages without generated-tool attribution.
