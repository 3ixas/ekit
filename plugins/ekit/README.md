# ekit plugin

Every active EKit skill, packaged once for every Claude host. Claude lists them as `ekit:<name>`, such as `/ekit:implement`.

| Host | Where it gets the plugin |
|---|---|
| Claude app: chats, Cowork, project threads in the cloud | The Claude account, which syncs it from this repository on GitHub |
| Claude Code on the Mac, local project threads included | The `elias-agent-skills` marketplace, read straight from the EKit checkout. The account's copy, `ekit@synced`, stays off there so no skill loads twice |

**Claude account:** at claude.ai/customize/plugins, the `ekit` marketplace (GitHub `3ixas/ekit`) has **Sync automatically** on. Open it, choose **Check for updates**, then add the `ekit` plugin. If the marketplace is missing, add it there first with **Add > Add marketplace** and `3ixas/ekit`. A `/plugin install` in Claude Code installs only on that machine, not on the account.

**Mac**, in this order, because `claude-sync` removes the earlier skill links only once the plugin replaces them:

```bash
python3 scripts/skills.py sync --apply
claude plugin install ekit@elias-agent-skills
claude plugin disable ekit@synced      # if it isn't off already
python3 scripts/skills.py claude-sync --apply
python3 scripts/skills.py claude-doctor
```

**Cloud:** the cloud environment caches its setup, so a machine set up before this change still has its own copy of every skill. After the account has the plugin, edit the Default environment's setup script, for example by adding a comment, so new threads set up again without that copy.

`skills/` is generated. Change a skill under `skills/<group>/<id>/`, then run `python3 scripts/skills.py claude-plugin --apply`. `scripts/check.sh` fails while the copy is stale. Codex, OpenCode and Antigravity keep reading the shared `~/.agents/skills` copy.
