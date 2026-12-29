---
name: ios
description: "Design, build, run, debug and profile apps for Apple platforms: current guidelines, Swift, SwiftUI, Xcode and the simulator."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# iOS and other Apple platforms

A working change, native to its platform, checked on the simulator or device that matters.

- **Designing or reviewing a screen:** read [Apple platform design](references/apple-platform-design.md) and the current Human Interface Guidelines first.
- **Writing Swift:** read [Swift](references/swift.md).
- **Apple-quality feel on the web** (instant response, direct manipulation, interruptible springs, momentum, materials): read [Emil Kowalski's translation for the web](references/source-methods/emil-apple-design.md).

## Build and check

1. Confirm the project, scheme, destination, deployment target and tool defaults.
2. Build and run. Inspect the interface hierarchy and logs, and exercise the states and interactions the change touches.
3. Use Instruments, traces or memory graphs when there's a symptom to explain.
4. Check App Intents and other platform features against current docs.
5. Report PASS, FAIL or PARTIAL.

## Limits

- Don't claim how a device behaves from reading source.
- Building doesn't override design or accessibility decisions. Use the `ui-polish` skill's `references/accessibility.md` for access needs.
