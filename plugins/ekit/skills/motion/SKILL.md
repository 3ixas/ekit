---
name: motion
description: "Interface animation, gestures and transitions, and video or animation rendered from code."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Motion

Motion should make cause, continuity, hierarchy or feedback clearer without harming control or performance. Avoid decorative motion with no job in the product, and never hide state or delay an essential control.

## Method

Decide in order: whether it should animate at all given how often it's seen, what job it does, the cheapest tool, which property (with measured layout changes where needed), curve and duration or spring, interruption and asymmetric exit, then reduced-motion and hover gating. Prototype when uncertain, measure jank and input responsiveness, and inspect the real interaction.

Read [motion design](references/motion-design.md) for the concrete rules, choreography and review. It also links the saved source methods with exact curves, springs and recipes; open one only when the task needs it.

Read these only when they fit:

- **App-wide motion pass:** [motion audit](references/motion-audit.md). First remove unnecessary motion, then improve what stays, then profile performance.
- **Animation or video drawn by code, frame by frame:** [rendered motion](references/rendered-motion.md).
- **Final video files, hero posters or reported stutter:** [video diagnostics](references/video-diagnostics.md). A file's measurements aren't proof of how it plays on the page.
- **Motion APIs, presence or layout, MotionValues, Base UI or Radix, Anime.js or Rive:** [implementation sources](references/motion-implementation.md). Match the installed versions, keep the rules here, and check what's free and what's premium.
- **Web interaction references or a React starting point:** [Subframe Motion](references/subframe-motion.md).
- **Scroll scenes for an approved website signature:** `interface-design`'s shared Taste toolkit and that skill's `references/taste-toolkit.md`, which holds the stage foundation and capture tool, not a scene catalogue. Keep the project's way of adding dependencies, native scroll, and the rest composition for no-script and reduced motion. App feedback still follows the rules here; upstream quotas for images or moving elements don't override them.
