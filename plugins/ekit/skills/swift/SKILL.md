---
name: swift
description: Apply Swift language, concurrency, testing, API, ownership, and performance guidance using the project's deployment target and toolchain.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Swift

## Outcome

Clear, safe Swift that fits the current platform and concurrency model.

## Method

Inspect Swift/Xcode versions; model data with value types and state explicitly; stay single-threaded until profiling says otherwise, noting that where Approachable Concurrency is on (Swift 6.2 or later), a `nonisolated` `async` function stays on the caller's actor unless marked `@concurrent`; respect Sendable and actor isolation; make cancellation and errors observable; avoid unnecessary type erasure; follow project testing conventions, defaulting to Swift Testing for new tests; measure performance and retain platform availability checks.

Done when the affected target builds with the project’s compiler settings and relevant behaviour checks pass; report any unavailable platform or runtime checks.

## Boundaries

Apple interface decisions belong to apple-design and project operation belongs to ios.
