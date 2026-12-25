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

**Slowness.** Record a trace before changing code, and find out whether the main thread is busy or waiting, because the fixes differ. If there's no trace and no Mac, fix the faults you can see, but call each cause a suspicion, name the trace to record and what in it would confirm or rule out the cause, and don't call the problem fixed until a second trace shows it.

## Boundaries

Do not claim device behaviour from source inspection or let platform work override Apple design and accessibility decisions.
