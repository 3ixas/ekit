---
name: ui-polish
description: "Refine an interface's type, colour, spacing, states or copy. Make any interface accessible. Stress-test a screen or hunt small visual faults. Also diagnose why it feels unfinished, changing nothing."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Ui Polish

## Outcome

A visibly stronger interface that preserves the product's established direction and behaviour.

## Pick the job

- **Refine it:** the method below.
- **Build or audit accessible interfaces:** [accessibility](references/accessibility.md). It also covers new interfaces, and other skills load it while they build.
- **It works but feels unfinished and the cause isn't clear, or he asks for a craft review:** [craft review](references/craft-review.md). It reports and changes nothing.

## Method

Inspect rendered baseline and references; choose relevant audit, polish, redesign, typography, colour, layout, surface, copy, native-feel, mobile-web, layout-stability, or hardening mode; fix the highest-impact craft problems in coherent batches; test content extremes and responsive states; re-render and compare. When a production build exists, inspect the built result as well as the development output before the final visual verdict.

Default to less interface text: avoid eyebrows and remove redundant subheadings and helper text while retaining copy people need to understand, decide, act or avoid errors.

Read [polish modes](references/polish-modes.md) to choose the useful lenses and stopping criteria. Apply only modes supported by observed problems. When craft problems span several modes, use [focused craftsmanship passes](references/craft-passes.md) to diagnose and prioritise them without imposing a full audit.

For an affected component, use the component verification checkpoint in polish modes before finishing, even when a full resilience pass is unnecessary. Select combinations relevant to the change and report what was exercised and what was unavailable.

When a direction or shared part has reached several screens, run the [detail pass](references/detail-pass.md) on all of them before Elias judges it or it is released, even when nothing looks wrong. Keep its measurable findings as project checks.

Use interface-design's shared Taste toolkit for source lint, browser measurements and screenshot critique when relevant; load that skill's `references/taste-toolkit.md` for commands and project policy. Preserve the approved direction and inspect website versus app composition by its own criteria. A polish pass does not redraw or reopen approved art direction.

When generic or unnecessarily elaborate treatments appear in the rendered interface, load interface-design and consult its AI-default patterns reference as contextual critique questions. Keep treatments that serve the task, content or established direction; do not mechanically remove familiar elements.

When a fix depends on how real products handle a pattern or state, such as an empty state, a destructive confirmation or a dense table, search Mobbin before choosing, using the interface-design skill's `references/reference-sources.md#mobbin` method, unless `DESIGN.md` already settles it. Cite the screens that informed the fix and record them in `DESIGN.md` when the project has one.

When a render suggests clipping, collisions, scrolling, contrast or asset failures, use [rendered diagnostics](references/rendered-diagnostics.md) to collect targeted browser evidence without turning aesthetic preferences into blockers.

When content moves without the user moving it, on load or after an interaction, use [layout stability](references/layout-stability.md).

## Boundaries

Escalate wrong flow, information architecture, or visual foundation to interface-design; route material animation to motion.


## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [emil-design-eng](references/source-methods/emil-design-eng.md): component craft details and a before-and-after review format.
- [emil-mobile-native](references/source-methods/emil-mobile-native.md): making a web app feel native on a phone.
- [emil-break-ui](references/source-methods/emil-break-ui.md): breaking a component with worst-case data, with the failure-signature table and catalogue.
- [emil-fix-layout-shift](references/source-methods/emil-fix-layout-shift.md): the full layout-shift cause catalogue with CSS.
- [vercel-design-guidelines](references/source-methods/vercel-design-guidelines.md)
