---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **Fixed CVE-2026-111362 -- Blocked external CRS values in GeoJSON geometries.**
>
> Even though the "crs" member was removed from the GeoJSON spec in 2016, GDAL's GeoJSON parser still supports this value and can resolve file and network locations. An attacker could submit a malicious CRS that would make a network request as the Django process user, or read a file, or both. Django now rejects these values when constructing geometries and in forms and lookups. (Utilities for processing trusted data such as `DataSource` and `LayerMapping` continue to forward these values to GDAL without validation.)
>
> Any `crs` definition with `"type": "link"` or `"type": "url"` is now rejected outright. Any definition with `"type": "name"` has its `properties.name` compared to an allow list of known authorities, or a regex for an OGC CRS URN, or well-known shorthands, e.g. "CRS84".

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
