---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **agentHost: Resolve remote path semantics by authority**
>
> * agentHost: resolve remote path semantics by authority
>
> Extend IPathService with scheme providers so Agent Host connections can publish host operating systems without treating label separators as path semantics. Preserve last-known remote semantics through reconnect and replacement, clear them on removal or disablement, and keep ILabelService focused on display formatting.
>
> (Written by Copilot)
>
> * test: provide path service to Agent Host sandbox tests
>
> Register the new AgentHostConnectionsService dependency in the sandbox-forwarder harness so browser and Electron unit suites can construct the service.
>
> (Written by Copilot)
>
> * test: provide path semantics in chat fixtures
>
> Use the shared path-service test implementation in chat component fixtures so AgentHostConnectionsService can register its provider without throwing or leaking during rendering.
>
> (Written by Copilot)
>
> ---------

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
