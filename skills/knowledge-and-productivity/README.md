# Knowledge And Productivity

`explicit` means user-requested in natural language or dictation; special command syntax is optional. Model loading remains enabled, and action permissions remain separate.

Use FlowSavvy for current tasks and the schedule, read goals and milestones from the vault's configured goal authority (Things 3), and keep durable personal knowledge, direction and commitment reviews in Obsidian.

| Skill | Invocation | Purpose |
|---|---|---|
| `email-assistant` | explicit | Review personal Gmail, prepare replies and cleanup, offer clickable decisions, and verify expressly approved changes. |
| `flowsavvy` | explicit | Read, plan, create, update, reschedule, complete, or review FlowSavvy tasks using live configuration and verified connector state. |
| `flowsavvy-project` | explicit | Turn eligible `WORK` or `CURRENT FOCUS` tasks into approved project lists with structured child tasks and dependencies. |
| `todoist-project` | explicit | Shape an existing Todoist task or fresh idea into an approved child project and actionable tasks. |
| `flowsavvy-feature-request` | explicit | Turn a rough FlowSavvy product idea into the service's exact three-field feature-request form without changing tasks or schedule. |
| `obsidian` | automatic | Retrieve, create, update and validate Obsidian knowledge, direction and current focus. |
| `planning` | explicit | Run the Sunday review and plan tomorrow on FlowSavvy within the vault's weekly hours, with Things goals and calendar commitments; apply agreed changes once and read them back. |

## Common paths

- Current tasks and schedule: FlowSavvy. Personal facts, direction and commitment reviews: `obsidian`, using the live vault guide. Fixed commitments: Calendar.

- Daily and weekly personal planning: `planning` reviews FlowSavvy against the vault's operating model and loads `obsidian` for direction and focus. A planning request does not activate or alter integrations.
