# UI Polish Modes

Start from screenshots or the running interface and its references. Preserve the established visual direction.

When refinement restructures markup or controls, load `interface-design` through the current host and read that skill's `references/redesign-preservation.md` for the affected surface: record relevant links, forms, actions/effects and hooks before editing, then compare and exercise them afterward. A small style edit needs only the affected checks. Preserve the approved concept's material choices; explain substitutions using the visual implementation plan in that skill's `references/design-contract.md`, with `verify` proving behaviour beyond screenshots.

## Audit and prioritize

For a multi-dimensional craft pass, use [focused craftsmanship passes](craft-passes.md).

Walk the primary journey and representative states. Judge screenshots, not source: capture the first screen and full page at about 1440, 768, and 390 px, then ask whether one thing leads at a glance, whether the phone layout is composed rather than squeezed, and whether anything covers a headline or control.

Ask whether the screen could have come from typing its page type into an agent with no brief. If so, correct it from the missing decision rather than swapping in another default. Removing defaults without adding substance leaves a thin page, which reads worse than a rich one.

## Hierarchy and layout

Designers who refine working products settle what matters first, then mostly take things away. Work in rounds and look at a fresh render after each.

1. **Decide what leads.** Name the one fact or decision that brings someone to this screen now: the overdue book, the abnormal result, the walk running late. When nothing is urgent, it is the outcome of what they are doing. Make it the strongest thing on the screen, where the eye lands, beside whatever changes it. The page title only names the place, so it is usually smaller.
2. **Give each state its own weight.** The item that needs action now looks different from those that can wait, and its reason, cost and action sit with it. Put information before the choice it affects. Repeated row buttons stay quiet, and one filled button marks the step most people take next.
3. **Quieten before strengthening.** When something does not stand out, first lighten, shrink or remove what competes with it.
4. **Separate once.** Use space first, a line or tint where space is not enough, and a box only around several things that belong together. No box around one line or a heading, no box in a box, no line beside a tint. Boxes that repeat become one list.
5. **Line things up.** Most phone screens need one left edge, or two when rows start with a picture. Figures people compare share a right edge. Controls of one kind share a height, corner and outline, and gaps keep an even rhythm with no hole in the middle.
6. **Make words fit.** A title, label, price or button that wraps or squeezes its neighbour gets its own row or fewer words, not smaller type.
7. **Look again as a critic.** Compare the new render with the old one. Fix the three things a senior designer would still circle, and undo any change that is not better side by side.

Test narrow, wide, short and tall viewports. When spacing looks uneven, measure it in the browser against the project's scale and report off-scale values with their elements.

## Typography, colour and surfaces

Give each text style and colour a job. Remove sizes, weights, borders, shadows and tints without one. Use tabular figures where numbers are compared, verify real font loading, check contrast in actual component states, and keep semantic heading order independent of visual size.

## Components and states

Normalize labels, affordances, focus, hover, pressed, disabled, loading, success, error, and empty states. Make click targets match their visual grouping. Remove one-off variants that should use an existing project component. Use one icon family across the product, preferring the one already installed.

For an AI chat screen or an assistant's message box, apply the AI chat screen lens in the `interface-design` skill's `references/screenshot-critique.md`.

### Component verification checkpoint

For the affected component, select the variants and states exposed to the change and the combinations most likely to fail; don't require a full Cartesian matrix. Render in its actual container, including relevant narrow and wide layouts; compare supported light and dark themes when affected. Exercise interactive controls with keyboard only, including focus and applicable error handling. Try plausible long content using known input limits and the relevant empty state. Preserve meaningful content rather than hiding it to pass. Record the variants, states, sizes, themes and interactions actually checked, plus unavailable evidence. Screenshots do not prove keyboard operation or accessibility. Use the resilience mode below when deeper content stress is warranted.

Buttons respond on press, for example a slight scale on `:active`. Popovers and dropdowns grow from their trigger. Nothing appears from `scale(0)`. After the first tooltip, later ones show without delay. Prefer semi-transparent shadows and borders over solid ones where they separate surfaces. [The design-engineering snapshot](source-methods/emil-design-eng.md) has the full before-and-after catalogue and review format.

## Copy

Interface text is part of the design. Give it one voice and check every string on the journey:

- **Purpose:** Decide whether a string belongs on the screen before deciding how it reads. Judge it next to the label, value and control it sits with, never alone. Apply three tests in this order; a string that fails one loses the failing clause, or goes entirely:
  1. *Unasked.* Nobody arriving here would have had the question it answers, so the text creates the doubt it settles.
  2. *Already said.* A neighbouring label, field, value or familiar icon carries the same meaning.
  3. *Defensive.* It denies a problem instead of saying what the control does: reassurance about something that works, a justification of the design, a leftover from an old bug.

  When a string goes, its element goes with it: leave no empty prop, wrapper or stub. Dropping a whole clause beats trimming words.

  Text is needed where someone could not act correctly without it: what a choice will cost, stated where they make it; a limit on scope or compatibility that the screen does not show; what an empty screen means and the next step; and the unit, scale or format of a number, added when it is missing. State the cost and leave out advice on when to use a control that is in plain view. Text that matters only in an unusual state is shown in that state, not all the time. Never remove an accessible name: when a visible label goes, the control keeps its name another way. If copy compensates for a confusing layout, grouping, label or control, improve the design first. Judge against the audience, product and approved direction.
- **Reporting a copy pass:** one line per changed string: `file:line`, the current text, then `cut`, the rewrite or the addition, and the test that decided it (`needed` for an addition). Strings that pass are neither rewritten nor listed.
- **Actions** name what happens: "Save changes", "Start my trial", "Delete project". Avoid "Submit" and "OK" where a real verb exists. A destructive action names what it destroys and sits beside an equally visible cancel.
- **Errors** say what happened, why in one clause, and how to fix it, next to the field that caused it. Never blame the reader or show a bare code.
- **Empty states** name the emptiness, say why it is empty, and offer one next action. An empty state with no next step is a dead end.
- **Loading and progress** say what is happening ("Uploading 3 of 8 files…") and completion says what changed ("8 files uploaded to Reports"). No unprovable promises such as "Almost done".
- **Headlines** carry one idea in a dozen words or fewer, without exclamation marks or claims the screen cannot support.
- **Consistency:** one label per action across the product; concrete numbers over "some"; no "just", "simply", or filler such as "seamless" and "robust"; text that survives translation (no idioms, no variables mid-sentence).

Use `writing` for longer marketing or editorial prose; this mode covers the strings inside the interface.

## Resilience

Interfaces are usually built against kind demo data. Break the component with the realistic worst case before calling it finished (Emil Kowalski's `break-ui` method):

1. **Map every rendered value**, including counts, timestamps, badge and status text, labels that come from data, avatars, and the list length itself. For each, find its real limit in the validation schema, database column, API type, or `maxLength`. No limit is a finding. A frontend limit shorter than the backend's means longer values will arrive through imports or the API.
2. **Build one worst-case dataset**, shaped exactly like the demo data, from plausible values only: real naming patterns, real email shapes, or the schema's maximum. Random strings prove nothing. Spread different failures across the first visible rows rather than stacking them in one. Also cover **empty**, **one** (every count at exactly 1), and **huge** (the realistic list maximum, which also tests performance).
3. **Swap data, not markup.** Feed the worst case through the same boundary as the demo data (fixture, mock, props, API stub). Add a dev-only **Demo / Worst case / Empty / One / Huge** toggle, for example a URL parameter or a prototype route, that never ships.
4. **Look for the breaks** at the component's real container width, at 320px, at the widest layout, at 200% zoom, and in dark mode and right-to-left when the product supports them. Typical causes: flex children without `min-width: 0` or `flex-shrink: 0`, unbreakable strings, hardcoded plurals, raw numbers instead of `Intl` formatting, placeholders left by missing optional fields, initials sliced from the first byte, and broken-image avatars with no fallback.
5. **Decide each long string per field.** Wrap what identifies something. Truncate at the end for secondary metadata, and in the middle when values differ at the end (files, paths, shared-domain emails). Clamp multi-line previews. Never truncate numbers, amounts, or dates.
6. **Report before fixing.** List each break as Broken, Ugly, or Fragile, with the value that caused it and a fix with its location. Put the genuine design decisions to Elias. Say what held up. Fix only what he picks, then flip through every state again, Demo included, and keep the worst-case fixture as the regression test.

[The break-ui snapshot](source-methods/emil-break-ui.md) has the failure-signature table and the full worst-case catalogue.

Also test validation errors, slow loading, text scaling, keyboard navigation, and reduced motion. Prefer layout rules that absorb content variation over truncation that hides meaning.

## Layout stability

Content that jumps on load or after a click is a craft defect even when every still frame looks right. Use [layout stability](layout-stability.md) to find, name and fix the cause.

## Native and human feel

Respect the target platform’s navigation, controls, pointer or touch behavior, feedback, safe areas, and system settings. Personality comes from real content and clear product choices, not added ornament or motion.

## Mobile web

Run this mode on every web app or site that people will use on a phone, before release, not only when a problem is reported. Remove the tells that make it feel like a website in a browser (Emil Kowalski):

- Gate hover styles behind `(hover: hover) and (pointer: fine)` so they don't stick after a tap.
- Remove the tap-highlight flash.
- Use `100dvh` for app shells and `100svh` for heroes instead of `100vh`.
- Keep input text at least 16px so iOS doesn't zoom the page.
- Give feedback on pointer-down and set `touch-action: manipulation`.
- Stop pull-to-refresh with `overscroll-behavior` where the app owns scrolling.
- Respect safe areas with `viewport-fit=cover` and `env(safe-area-inset-*)`.
- Prevent long-press text selection on controls.
- Constrain gesture surfaces with `touch-action`.
- Set `theme-color` for each colour scheme.
- Make the colours behind Safari's status bar and bottom controls match the page's top and bottom edges, including edges that change colour as the page scrolls. `theme-color` alone does not do this in the browser; follow [mobile Safari edges](mobile-safari-edges.md) for the edge-strip technique, the frosted-glass header caveat, and its limits.

Desktop device emulation reproduces none of these reliably. Verify on real hardware, or say which fixes are verified from code only. [The mobile-native snapshot](source-methods/emil-mobile-native.md) has the exact code for each fix.

## Redesign threshold

Escalate to `interface-design` when polishing requires changing the user journey, information architecture, component foundation, or visual direction. Escalate material temporal behavior to `motion`.

## Finish

Re-render the same states and sizes. Check that behavior did not regress and stop when remaining differences are preference-level or outside the requested scope.
