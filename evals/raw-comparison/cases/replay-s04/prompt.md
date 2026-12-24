---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Fixed CVE-2026-84429 -- Simplified parse_header_parameters by leveraging stdlib's Message.**
>
> The `parse_header_parameters` function historically used Python's `cgi`
> module (now deprecated). In 34e2148fc725e7200050f74130d7523e3cd8507a,
> the logic was inlined to work around this deprecation. Later,
> in d4d5427571b4bf3a21c902276c2a00215c2a37cc, the header parsing logic
> was further cleaned up to align with multipartparser.py. It was
> then replaced with Python's email.message.Message API in, and
> reverted in over a performance concern on common headers.
>
> But recently, a security report showed that `parse_header_parameters()`
> parsed header values in time quadratic in the number of separators
> inside a quoted parameter. Because the per-call length limit does not
> bound the combined size of a repeated header, an unauthenticated request
> could consume excessive CPU, for example via the `Accept` header, which
> is parsed by `HttpRequest.accepted_types`.
>
> Therefore, this change restores the `email.message.Message` approach,
> which parses in linear time, while keeping the fast path for headers
> without parameters and continuing to reject invalid RFC 2231 encodings.
>
> Thanks to Raphael Gaschignard for testing, and to Jake Howard,
> Adam Johnson, and Shai Berger for reviews. Thanks to Jisung Chae and
> Peter Thomassen for the security report.

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
