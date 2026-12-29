# Source playbooks

Use the playbook for each evidence category you search. An investigator gets only its own. The playbooks are concrete examples for common MCPs. Adapt them for a different MCP in the same category.

| Category | Best for | Playbook | Example MCP it documents |
|---|---|---|---|
| Source control history | Reasons given when the change was made or reviewed, in commits, PRs, comments, tests and decision records | [`code-archaeology.md`](./sources/code-archaeology.md) | git, `gh` |
| Issue / ticket tracker | The customer, deadline or project behind it | [`linear.md`](./sources/linear.md) | Linear (adapt for Jira, GitHub Issues, Plane, Shortcut) |
| Long-form documents | Designs, rejected options, postmortems | [`notion.md`](./sources/notion.md) | Notion (adapt for Confluence, Google Docs, Coda) |
| Real-time team chat | Decisions that never reached a document | [`slack.md`](./sources/slack.md) | Slack (adapt for Discord, Microsoft Teams, Mattermost) |
| Infrastructure observability | Timeouts, retries, limits, and what was happening at the time | [`datadog.md`](./sources/datadog.md) | Datadog (adapt for New Relic, Honeycomb, Grafana, Splunk) |
| Error / exception tracking | The failures behind defensive code | [`sentry.md`](./sources/sentry.md) | Sentry (adapt for Rollbar, Bugsnag, Airbrake) |
| Product analytics warehouse | Flags, experiments, migrations, where a number came from | [`databricks.md`](./sources/databricks.md) | Databricks SQL (adapt for Snowflake, BigQuery, ClickHouse, dbt) |

Cross-cutting:

- [`incident-postmortem.md`](./sources/incident-postmortem.md). Add this if the target code looks defensive (null checks, retry, timeout, rate limit, feature flag, egress guard, OOM handler).
