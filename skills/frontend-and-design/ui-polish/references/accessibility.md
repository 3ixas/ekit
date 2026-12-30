# Accessibility

The result is an interface whose important journeys work for the people it's for, shown by hand checks as well as automated ones. Name the users, the platform and the standard first.

Use the current standard required by the project. For web work, consult the current [WCAG recommendation](https://www.w3.org/WAI/standards-guidelines/wcag/) and platform accessibility guidance rather than relying on remembered thresholds.

## Design and implement by journey

Identify the critical user journeys and the access needs relevant to the product. For each journey, inspect:

- semantic structure, landmarks, headings, names, roles, values, and relationships;
- keyboard and switch reachability, logical order, visible focus, traps, shortcuts, and focus restoration;
- forms, instructions, labels, autocomplete, validation, error association, and recovery;
- status announcements, loading, live changes, dialogs, menus, and route changes;
- contrast, non-colour cues, text scaling, zoom, reflow, orientation, and spacing overrides;
- pointer and touch target size (WCAG 2.2 AA asks for [at least 24 by 24 CSS pixels](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), or enough clear space around a smaller target), pointer alternatives, gesture alternatives, and timing;
- image alternatives, captions, transcripts, and meaningful data visualization descriptions;
- animation, flashing, autoplay, vestibular impact, and reduced-motion settings;
- authentication, session expiry, destructive actions, and help.

Prefer native semantics and controls. Add ARIA only when the native platform cannot express the behavior; custom widgets inherit full keyboard, focus, state, and announcement responsibilities.

## Verify with layered evidence

Automated tools find a subset of detectable failures. Combine them with keyboard-only use, zoom and text scaling, forced or high-contrast settings where relevant, reduced motion, and a screen reader pass through critical journeys. Test real error and empty states rather than only the ideal path.

Report the tested standards, platforms, browsers, assistive technologies, journeys, and limitations. Describe findings by user effect, location, reproduction, relevant requirement, and remediation direction. Do not claim compliance from a clean automated scan or a partial audit.

Huey's [accessibility method](source-methods/huey-accessibility.md) is kept whole for when you need more.
