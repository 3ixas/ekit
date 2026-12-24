# Detail pass

Use once a visual direction or a shared part has reached several screens, before Elias is asked to judge it or it is released. A change to one component on one screen needs only the component checkpoint in [polish modes](polish-modes.md).

A design is usually looked at closely on its first screen and then spread. The faults are in the later screens, so measure all of them; do not wait for a render to look wrong. List every fault rather than the top few: the three-priority limit in the craftsmanship passes does not apply here. When the request is only to look, report and leave the fixes to a later yes.

## Set up

- List every screen the change reaches. A shared part reaches every screen that uses it. Where many pages come from one template, the ones with the longest and the shortest real content stand for the rest.
- Use a built version with representative content, at one phone and one laptop width, plus any width where the layout changes. Check light and dark where colours, shadows or edges differ.
- Scroll to the foot, wait for fonts and images, and measure once nothing moves. Then watch each entrance once: a fault that exists only mid-movement is a motion fault.
- Keep real scrollbars when judging position across screens. Test browsers often hide them, which can invent or conceal a shift; in Playwright, launch Chromium with `ignoreDefaultArgs: ["--hide-scrollbars"]`.

## Measure on every screen

| Check | Fails when | Allow |
|---|---|---|
| Clipping | A box narrower than the screen hides what passes its edge, and an object, shadow, focus ring or word does pass it. | Clipping at the screen's edge, picture frames, scrolling areas, deliberate truncation. |
| Clearance | Text or a control comes closer to a neighbouring object, handle, line or label than the project's gap. Test movable parts at both ends of their travel. | Labels designed to sit on their object. |
| One version | The same part (link, button, back link, next step, heading, separator, thumbnail, date) has a different size, corner, colour, icon or behaviour on another screen. | A difference `DESIGN.md` names. |
| Shared edges | Text or boxes meant to share an edge miss it by a small amount. Compare at one pixel: a two-pixel miss is a fault, and a forty-pixel step is usually a choice. | Optical corrections to large type, recorded in the shared part. |
| Rows and breaks | A lone item, date fragment, loose separator or amount falls to its own line; repeated gaps differ. | A break the project allows. |

For "one version", make a short inventory first: each recurring part, the screens it is on, and its measured values. Two sets of values for one part is a finding. Fix it by sharing the part, not by matching the numbers in two places. A one-off that adds something, such as the only button with an icon, may be a choice that was never written down: leave it, report it and ask.

Corners, heights and gaps come from the project's `DESIGN.md`. When it sets none, take the value most screens already use and report it as proposed.

## Look by eye

No measurement above sees a crop that ends mid-sentence, a line drawn through a number inside a picture, unbalanced captions, or a shadow that looks wrong. View each object close up at rest on every screen, and say this part was done by eye.

## Keep what you found

1. Trace repeated faults to one cause before fixing. Many sliced objects usually share one wrapper.
2. For each kind of fault a browser can measure, add a check to the project that visits every screen from the route list, so a new screen is covered without being named. Start from [the page-craft template](../assets/page-craft.ts).
3. Show the check failing on the fault, then passing on the fix. A check never seen to fail proves nothing.
4. Name each deliberate exception in the check with its reason. Do not skip a screen.
5. Record in `DESIGN.md` the values the check holds, marking any it did not already set as proposed, and hand the check to `ci`. If the project has no browser tests, record the measurements and say no check was kept.

Report the screens and widths covered, faults by cause, checks kept, exceptions, and what was judged only by eye. Without a browser, report the measurements as unavailable; reading the source is not a clean result.
