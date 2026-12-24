---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Enforce route segment configs on metadata routes under Cache Components**
>
> The React Server Components transform validates route segment configs (rejecting `runtime`, `dynamic`, `revalidate`, and friends under Cache Components) only for `page`, `layout`, and `route` entries, so metadata convention files slipped past the check. Because these files compile to route handlers and accept the same configs, this change extends the match to `icon`, `apple-icon`, `opengraph-image`, `twitter-image`, `sitemap`, `robots`, and `manifest`. Exporting `runtime = 'edge'` (or any other unsupported config) from one of them is now a compile-time error that matches the behavior for regular routes, instead of surfacing later as a confusing bundling failure. The `metadata-font` suite, which intentionally builds edge-runtime image routes, joins the other edge metadata suites that are excluded from the Cache Components test run.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
