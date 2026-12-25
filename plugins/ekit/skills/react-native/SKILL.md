---
name: react-native
description: Build and review React Native or Expo applications with platform-aware components, lists, navigation, animation, performance, and accessibility.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# React Native

## Outcome

A mobile implementation that behaves well on the target platforms and devices.

## Method

Inspect Expo/RN versions and native dependencies; use platform primitives and established navigation; virtualize real lists; avoid JS-thread animation work; test keyboard, safe areas, permissions, deep links, offline/error states, and device performance.

## Boundaries

Do not pretend web rendering proves native behaviour or add native dependencies without checking project constraints.


## Rules by impact

The steps above are enough for ordinary use. When building or tuning screens, [Vercel's one-line rules](references/source-methods/vercel-react-native.md) list what to check for lists, animation, navigation, state and monorepos.
