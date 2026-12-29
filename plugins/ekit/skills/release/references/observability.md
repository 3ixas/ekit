# Logs, metrics, alerts and runbooks

For something running in production. Setting this up doesn't authorise a deploy or any other production change.

1. **Start from what users would notice.** List the critical journeys and how each can fail.
2. **Choose the fewest signals that show it:** structured logs, request rate, errors and duration, measures of the product itself, traces, service targets, and alerts on symptoms. Read OpenTelemetry's own docs only when it's chosen. Don't add telemetry to every small app.
3. **Protect privacy.** Keep a correlation ID through the flow, and collect no sensitive data without a purpose.
4. **Give every alert an owner and a runbook action.**
5. **Prove it in the real environment.** Follow one representative event through the chosen signals.

Done when that event can be followed, each alert has its owner and action, and every check you couldn't run is listed.

Addy Osmani's [observability method](source-methods/addy-observability.md) is kept whole for when you need more.
