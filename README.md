# EKit

EKit is Elias’ kit: the skills and shared instructions I use with Codex, Claude Code and OpenCode.

I keep them here so I can change a workflow in one place and use it across my personal setup. It also gives me a public reference I can download from another machine without signing into GitHub.

The collection covers software development, design, research, writing and a few personal routines. Some skills are adapted from other people’s work; others are specific to how I use agents.

[Browse the skills](skills/) · [Download complete bundles](docs/work-downloads.md) · [Set up the personal system](docs/agent-portability.md)

## How I use it

I normally describe what I want in ordinary language. The agent selects a workflow and brings in the relevant specialists. When I want a particular method, I name it:

```text
Use Grill With Docs to help me work through this feature before we build it.
```

```text
Implement the next ready ticket, check it against the requirements and review the change.
```

```text
Review this explanation and make it clearer, keeping my voice.
```

For software work, I want the agent to understand the task, make a focused change and show evidence that it works. The usual path for a larger change is:

**Work through the problem → write the spec → break it into tickets → implement each slice → verify.**

That maps to [`grill-with-docs`](skills/software-workflows/grill-with-docs/SKILL.md) → [`to-spec`](skills/software-workflows/to-spec/SKILL.md) → [`to-tickets`](skills/software-workflows/to-tickets/SKILL.md) → [`implement`](skills/software-workflows/implement/SKILL.md) → [`verify`](skills/software-workflows/verify/SKILL.md). Smaller, settled changes can go straight to `implement`, which also delivers one ticket, or a set of them in turn or at once, with a separate PR for each. The size of a change sets its review. [`retro`](skills/agent-system/retro/SKILL.md) is for when something went wrong.

Naming a workflow counts as requesting it; `$skill-name` in Codex and `/skill-name` in Claude Code are optional shortcuts. The agent can combine requested workflows and supporting skills, but loading a skill does not grant permission to publish, send messages or take other actions outside the task. See the [portability guide](docs/agent-portability.md) for each host’s behaviour and limits.

<details>
<summary>More workflows and when I use them</summary>

<!-- ekit workflow-paths:start -->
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
<!-- ekit workflow-paths:end -->

Full Stop and Full Send accept natural language or dictation; slash/dollar commands are optional. Discussion and quoted mentions do not invoke them. Their delivery endpoint never expands the approved scope.

Implementation requests authorize in-scope PRs and guarded merges by default, in Claude Projects too. Merges that go live, change how stored data, money or access works, can’t be reverted, or widen what agents may do wait for a yes. Add “Full Stop” to leave each PR ready for human merge.

`grilling` is the general exhaustive alignment workflow. It works with codebases, product ideas, writing, documents, and personal or life decisions. `grill-with-docs` is the software wrapper that runs `grilling` with `domain-modeling` and durable project documents.

</details>

## Use a few skills elsewhere

Start with [the active skills](skills/) and choose the parts that fit your setup. Each skill is a directory: its references, scripts, assets, metadata and notices can matter just as much as `SKILL.md`.

The [download guide](docs/work-downloads.md) covers browser downloads at a recorded commit, dependencies and comparison with an existing installation. Public downloads do not need a GitHub login. The work network’s download route and receiving agent still need checking on that machine.

If you use this at work, keep the work machine’s instructions, accounts and installation process in charge. Review the selected bundles there before changing anything. The full personal sync commands below also manage global instructions; use the download guide for selective adoption.

## What’s here

| Group | Responsibility |
|---|---|
| [Software workflows](skills/software-workflows/README.md) | Take software from uncertainty through implementation, proof, and release. |
| [Engineering specialists](skills/engineering-specialists/README.md) | Supply platform, security, payment, and operational judgment. |
| [Frontend and design](skills/frontend-and-design/README.md) | Create reference-led interfaces and validate their experience and craft. |
| [Research and decisions](skills/research-and-decisions/README.md) | Find evidence, understand systems, and develop options. |
| [Writing and artifacts](skills/writing-and-artifacts/README.md) | Produce strong prose and images. |
| [Knowledge and productivity](skills/knowledge-and-productivity/README.md) | Use FlowSavvy for current tasks, and Obsidian for durable notes and commitment reviews. |
| [Personal workflows](skills/personal-workflows/README.md) | Hold the few personal routines that earn dedicated instructions. |
| [Agent system](skills/agent-system/README.md) | Clarify, coordinate, teach, preserve continuity, and maintain skills. |

Approved active skills live in `skills/<group>/<id>`. Candidates under `candidates/` are never installed. Paused skills remain owned but inactive under `paused/`. Retired skills remain in Git history.

The [activation manifest](docs/activation-manifest.md) lists the active, candidate, and paused bundles with their lifecycle, group, invocation, and origin.

## Maintain the personal setup

I edit the source in this repository, then generate the installed copies for each agent. Installed files are generated output; changes belong here.

After a source change, run the checks (requires Python 3, Node 22 or newer, Git, actionlint, and FFmpeg/ffprobe with `libx264` and `aac` encoders):

```sh
bash scripts/check.sh
```

The same command runs in CI on Ubuntu with Python 3.14.6, Node 22.12.0 and actionlint 1.7.12. The test output reports conditional skips: Claude CLI plugin checks require Claude, the mod tests also require hooks modules to be on (cloud threads turn them off; CI fails instead of skipping), generated-type checks also require its generated types and TypeScript, and real-browser tests require an explicit opt-in and browser setup. Host projection previews and fresh-session checks remain local.

Then preview the host projections:

```sh
python3 scripts/skills.py sync
python3 scripts/skills.py claude-sync
python3 scripts/skills.py opencode-sync
python3 scripts/skills.py t3-sync
python3 scripts/skills.py antigravity-sync
```

These commands show the proposed changes without applying them. Review additions, changes, removals, global instructions and the rollback path before using `--apply`. Application requires a marked runtime and creates a timestamped backup. The one-time `sync --apply --adopt-unmanaged` migration also backs up an existing unmarked runtime.

See the [portability guide](docs/agent-portability.md) for setup, rollback and fresh-session checks. The Claude plugins, [elias-mods](plugins/elias-mods/README.md) for Desktop and [ekit-context](plugins/ekit-context/README.md) for any Claude host, are installed and updated separately. Every Claude host gets the skills from the [ekit](plugins/ekit/README.md) plugin; run `python3 scripts/skills.py claude-plugin --apply` after changing a skill. Claude cloud threads get the shared instructions from [`scripts/cloud-setup.sh`](scripts/cloud-setup.sh).

<details>
<summary>Health checks and upstream updates</summary>

```sh
python3 scripts/skills.py doctor
python3 scripts/skills.py claude-doctor
python3 scripts/skills.py opencode-doctor
python3 scripts/skills.py t3-doctor
python3 scripts/skills.py antigravity-doctor
python3 scripts/skills.py capabilities
python3 scripts/skills.py updates
```

`updates` compares the recorded source paths with upstream. It never overwrites an owned skill. I judge a useful change and adapt it through `skill-authoring`, then validate and preview the projections before syncing.

</details>

## Sources and licences

This collection includes adaptations from [Matt Pocock’s skills](https://github.com/mattpocock/skills), [Poteto’s PStack](https://github.com/cursor/plugins/tree/main/pstack) and other sources. Each adapted skill records its source, revision and changes in `metadata.json`.

The [root MIT licence](LICENSE) covers my eligible original contributions. Upstream material keeps its own terms; see [licence scope](LICENSE_SCOPE.md), [third-party notices](THIRD_PARTY_NOTICES.md) and the [source inventory](docs/provenance/retained-source-treatment.md). Keep the relevant notices and licence files with any bundles you use.

I maintain EKit for my own use and consider contributions case by case. There is no support or compatibility promise for other setups.
