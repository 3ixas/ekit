---
name: dinner-decider
description: Choose dinner for Elias and a dinner companion through a focused intake, sourced options, and an exact recipe after selection.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Dinner Decider

## Outcome

Two or three suitable choices followed by a practical UK-format recipe for the selected meal.

## Method

1. Apply the standing no-pork and no-known-allergy defaults, incorporating any current updates the user supplies. Ask only for missing current constraints and specialist-equipment information that materially affects the choices.
2. Research credible recipes as the "Web research" section of the shared instructions sets out. Return two or three varied choices with source links, fit, and timing; wait for the user to select one.
3. Return one exact two-serving recipe in UK units, with equipment, ingredients, sequential method, food safety, and source links. Check that quantities, equipment, timing, and method agree.

## Boundaries

Files, images, and cook-along are optional on request. If no web research tool works, preserve intake and stop before claiming researched recommendations.
