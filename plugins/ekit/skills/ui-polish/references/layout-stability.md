# Layout stability

Use when content moves and the user did not move it: a page that assembles in jumps, a button that shifts before a tap, text that changes width as a number updates. The method follows Emil Kowalski's `fix-layout-shift`; [its snapshot](source-methods/emil-fix-layout-shift.md) holds the full cause catalogue and CSS.

## The rule

Make the final layout known before the content arrives: reserved space, explicit dimensions, matched font metrics, fixed-width numerals, a skeleton the size of the real content. Do not hide, fade or delay content to cover a shift; a fade on content that moves is a slower jump.

Movement the user asked for, at the moment they ask (opening an accordion, expanding a row, adding an item), is the interface responding. A result that lands late is not: show the pending state at its final size at once, then fill it.

## Look where the developer never sees it

A warm cache, local fonts and fast data hide most shifts. Load each affected route cold, on a throttled connection (Slow 4G or slower), at about 390 and 1440 px, and watch it assemble. Turn system scrollbars to always visible for the overlay checks. The browser's layout-shift entries miss transforms, cross-origin iframes, elements that grow without pushing anything, and text that changes width in place, so watch a recording as well as reading numbers. Say which findings were measured and which were inferred from code.

Then check after load, where wrong taps happen:

- Submit a form with errors. Does the message push the button?
- Trigger each button whose label changes (Save, Saving…; Copy, Copied). Does it resize?
- Let counters, timers, prices and relative times update. Does nearby text move?
- Hover and select links, tabs and cards. Does anything gain a border or turn bold and grow?
- Open each dialog and menu. Does the page behind shift when the scrollbar goes?
- Reach the end of a paginated or infinite list and wait. Does what you were reading move?
- Wait past a toast, a banner or a cookie notice.

## Name the cause, then fix it at the shared component

The element that moved is rarely the cause; look above or beside it for what changed size. Group shifts by cause: twelve moved rows are often one avatar without dimensions.

| Cause | Fix |
|---|---|
| Web font swaps over a fallback with other metrics | A fallback face with generated `size-adjust` and ascent, descent and line-gap overrides (the framework's font tool usually does this); preload the one or two fonts above the fold. Do not guess the numbers. |
| Image, video, embed or inline SVG without a size | `width` and `height` attributes or `aspect-ratio`; size an avatar's wrapper so its fallback takes the same box; a `min-height` wrapper for embeds of unknown height. |
| A block that renders only once data says it exists | Decide its place before the data arrives: reserve the space, or put it where it pushes nothing. |
| List cleared to a spinner while refetching | Keep the previous data on screen while the next loads. |
| Skeleton unlike the content | Bars inside a box of the full line height; row count from the page size; render the real component in a loading state so the two cannot drift. A fallback with no size is a shift. |
| Digits or labels that change width | `tabular-nums`; a `min-width` in `ch`; stack every label of a button in one grid cell and hide the inactive ones with `visibility: hidden`; lay a spinner over hidden text. |
| Bold, border or error text that appears in a state | Reserve the bold width; keep a transparent border in every state, or use `outline` or `box-shadow`; reserve a line for the error or show it where it pushes nothing. Toasts and late banners are fixed overlays. |
| Scrollbar appears or is removed by scroll lock | `scrollbar-gutter: stable` on the root. `width: 100%`, not `100vw`. |
| Full-height sections resize as the phone toolbar collapses | `svh` for layout heights; keep `dvh` for surfaces that should follow the toolbar, such as an app shell or a full-screen overlay. |
| Server and client render different layouts | Read session, theme and sidebar state on the server (cookie, blocking theme script); CSS media queries for layout; render the server-safe version at the same size, never nothing. |
| Content inserted above the reader | Do not insert above the viewport: offer a "new items" control, and keep the scroll position when prepending. |

These are starting points. Verify each against the rendered result and the project's conventions.

## Report and prove

List one row per cause, worst first: **Mis-tap** (a control moves while it can be tapped), **Jump** (visible content moves unexplained), **Jitter** (small or repeated movement). Give where, what moved, the cause and the fix with its `file:line`. Record the same route under the same throttling before and after each fix. Name shifts whose cause sits outside the code (a third-party embed, an unpredictable backend) and what would reduce them. Escalate to the `workflows` skill's `references/bug.md` when the cause needs a trace, not a layout fix.
