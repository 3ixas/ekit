# ekit

EKit's skills packaged for Claude cloud threads. A cloud thread runs on Anthropic's machines and loads nothing from `~/.claude`, so the synced skills on a Mac never reach it. Plugins turned on for the Claude account do.

This is a trial with five skills: `implement`, `code-review`, `debug`, `verify` and `pr`. `implement` covers a single ticket. `implement-ticket` is left out because it mostly adds T3 Code relays and needs several more skills.

## How it's built

`skills/` is generated; don't edit it. Change the source skill, `cloud-note.md` or the list in [`config/claude-plugin.json`](../../config/claude-plugin.json), then run:

```sh
python3 scripts/skills.py claude-plugin          # preview
python3 scripts/skills.py claude-plugin --apply  # write
```

`skills.py check` fails while the copies are out of date. Each `SKILL.md` opens with `cloud-note.md`, which covers what differs in a cloud thread: skill names, roles, T3 Code, where to stop, what to record in the pull request and leaving out Claude's attribution lines. Codex metadata, evals and `metadata.json` are left out; notices and licences stay with each skill.

`plugin.json` has no `version` on purpose: a pinned version that nobody bumps can hide new commits from the update check. `claude plugin validate` warns about it.

## Turn it on

1. In the Claude app, open **Customize > Plugins**, add `3ixas/ekit` as a marketplace and turn on **Sync automatically**.
2. Turn on `ekit` only. The other two plugins in this marketplace are for the Mac.
3. The plugin also syncs to terminal sessions on the Mac, where it would repeat the skills already there. Once it appears in `claude plugin list`, switch that copy off:

   ```sh
   claude plugin disable ekit@synced
   ```

New threads load the plugin; threads already running don't.

## Check it in a cloud thread

Start a cloud thread in a project that has a test repository and the `ekit` plugin turned on, then confirm that:

- its skill list has all five `ekit:` skills;
- `ekit:implement` on a small ticket opens a pull request and leaves it unmerged;
- it loaded `ekit:verify`, `ekit:code-review` and `ekit:pr` along the way;
- the review ran in a fresh-context subagent and says which model reviewed;
- the pull request lists every review finding;
- the commits and the pull request carry no Claude attribution;
- no T3 Code thread was started.

The first run, on 2026-12-15, passed on the skill list, the unmerged pull request, the fresh-context review and T3 Code. It skipped `ekit:verify`, listed two of eight findings and added Claude attribution. `cloud-note.md` now covers those three. In a local replay with a cloud-style credit instruction, the old note let a `Co-Authored-By: Claude` line through and the new one didn't. The other two gaps didn't show up locally, and none of the three has been rerun in a cloud thread.

A Mac's `attribution` setting doesn't reach cloud threads, which is why the note covers it.
