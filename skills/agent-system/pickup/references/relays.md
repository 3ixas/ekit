# Relays and escalations

For a handoff whose first line is exactly `Relay: <workflow>` or `Escalation: <workflow>`, naming a real workflow. One found only by searching may be stale: confirm it before acting. The rules below apply when its path was given with the request.

## `Relay: <workflow>`

It comes from an authorized relay; `implement` defines the contract in its T3 relay reference. Older handoffs name `implement-ticket` or `implement-series`, which are now part of `implement`. Follow that workflow's successor-start rules and continue without asking for confirmation, unless they find another active owner or live state contradicts the handoff.

## `Escalation: <workflow>`

An Engineer is handing its ticket to the Lead; the `implement` skill's escalation reference defines the Lead side. Follow it without asking for confirmation: settle the decision, or ask Elias when it is his, then resume the named workflow.

When its `Routing:` line records `escalation=quota`, it is a quota handover instead: follow that reference's quota continuation, also without asking.
