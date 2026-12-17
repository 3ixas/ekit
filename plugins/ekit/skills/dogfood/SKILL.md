---
name: dogfood
description: "Use when Elias requests Dogfood or asks to exercise a running product as a real user for experience and coherence problems beyond functional checks. Do not select for a code-only review."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Explicit means user-requested. Ordinary language and dictation count; slash/dollar syntax is optional. Load only for a clear request for this workflow or a supporting handoff within an authorized workflow. Discussion, quoted mentions, negation, and adjacent questions do not request execution. Loading this skill grants no additional action authority.

# Dogfood

## Outcome

A flow-based product-quality report with observed problems and bounded fixes when authorized.

## Method

1. Map the requested journeys and personas from product evidence. Identify the running surface and safe test data; name inaccessible journeys as coverage gaps.
2. For a first-use or pre-launch journey, use the [first-use pass](references/first-use-pass.md) to select contrasting perspectives, exercise the journey, and record its evidence.
3. Exercise normal and failure states as a user. Record actions, observed results, and evidence of friction, surprise, trust, recovery, accessibility, or polish problems; distinguish defects from preferences.
4. Return a journey-based report with reproduction steps and consequences. Apply only authorized bounded fixes, re-exercise their affected journeys, and separate verified corrections from recommendations.

## Boundaries

Dogfooding judges experience; verify owns acceptance proof and interface-design owns redesign.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [source-1-ce-dogfood](references/source-methods/source-1-ce-dogfood.md)
