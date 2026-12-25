---
name: apple-design
description: Design or review Apple-platform interfaces using current Human Interface Guidelines, native interaction patterns, accessibility, and supplied references.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Apple Design

## Outcome

An Apple interface that feels native to its target platform and product rather than merely styled like Apple.

## Method

Identify platform, device, input, navigation, information density, states, and accessibility; consult current HIG; use references and existing app language; distinguish shared Apple principles from platform-specific behaviour; review adaptation, controls, typography, materials, motion, and system integration.

In an iPhone design, build or review, check two things that are easy to miss:

- **The fold on iPhone Duo.** Decide what each screen does partly folded, not only closed and open. System split views, sheets and menus adapt by themselves; custom content, grids and single columns have to be kept clear of the fold. Read Apple's [iPhone Duo page](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo).
- **The overflow menu.** Secondary toolbar actions go in the system overflow menu (`ToolbarOverflowMenu` in SwiftUI, iOS 27 and later). Flag a hand-made ellipsis menu in a review, and give any other menu its own symbol.

For precedent on a screen, flow or state, search Mobbin's iOS screens and flows with the interface-design skill's `references/reference-sources.md#mobbin` method and cite them; shipped apps show convention, while the HIG remains the platform authority.

Read [Apple platform design](references/apple-platform-design.md) for platform distinctions, system integration, and a native-feel review.

For Apple-quality feel on the web (instant response, 1:1 direct manipulation, interruptible springs, velocity handoff, momentum, rubber-banding, materials, and optical typography), read [Emil Kowalski's translation for the web](references/source-methods/emil-apple-design.md).

## Boundaries

This owns design judgment, not Swift implementation, Xcode operation, or App Store submission.
