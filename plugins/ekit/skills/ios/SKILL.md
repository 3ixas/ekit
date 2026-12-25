---
name: ios
description: Build, run, debug, profile, and verify iOS or SwiftUI applications with Xcode and simulator evidence.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# IOS

## Outcome

A working iOS change verified on the relevant simulator or device surface.

## Method

Confirm project, scheme, destination, deployment target, and tool defaults; build and run; inspect UI hierarchy and logs; exercise states and interactions; use Instruments, traces, or memory graphs when triggered; handle App Intents and platform integration with current docs; report PASS, FAIL, or PARTIAL.

**Apple's own agent skills.** Xcode 27 and later ships skills for coding agents. On the Mac, export them from the installed Xcode with `xcrun agent skills export <the agent's skills folder>` and use the ones that fit the task; export again after every Xcode update. Include this, and connecting the agent to Xcode with `xcrun mcpbridge` so it can run the app, tap through it and read the screen, whenever you set up a Mac or a project for an agent. Never commit the exported files to a public repository: their terms reportedly give no right to share them.

**Slowness.** Record a trace before changing code, and find out whether the main thread is busy or waiting, because the fixes differ. Without a Mac, call each suspect in the code a guess, give the exact trace to record, and don't call the problem fixed until a second trace shows it.

**Current facts.** Before planning an SDK move, a release date or anything that depends on the Xcode version, read [current facts](references/current-facts.md) and check each one you use at its link.

## Boundaries

Do not claim device behaviour from source inspection or let platform work override Apple design and accessibility decisions.
