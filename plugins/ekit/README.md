# ekit plugin

Every active EKit skill, packaged once for every Claude host. Claude lists them as `ekit:<name>`, such as `/ekit:implement`.

| Host | Where it gets the plugin |
|---|---|
| Claude app: chats, Cowork, project threads in the cloud | The Claude account, which syncs it from this repository on GitHub |
| Claude Code on the Mac, local project threads included | The `elias-agent-skills` marketplace, read straight from the EKit checkout. The account's copy, `ekit@synced`, stays off there so no skill loads twice |

To install it in Claude Code on the Mac, from a terminal:

```bash
claude plugin install ekit@elias-agent-skills
claude plugin disable ekit@synced
```

In the Claude app it comes from the account's `ekit` marketplace (this repository) at claude.ai/customize/plugins. If that marketplace is missing, the same install works in one step from Claude Code:

```text
/plugin install ekit --marketplace 3ixas/ekit
```

`skills/` is generated. Change a skill under `skills/<group>/<id>/`, then run `python3 scripts/skills.py claude-plugin --apply`. `scripts/check.sh` fails while the copy is stale. Codex, OpenCode and Antigravity keep reading the shared `~/.agents/skills` copy.
