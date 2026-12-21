# UI Prototype

Generate **several radically different UI variations**, switchable from a floating bottom bar. The user flips between variants, picks one (or steals bits from each), then throws the rest away. The interface-design skill's `references/design-surfaces.md` governs the surface, the render-critique loop and where files live; this page covers building the variants.

If the question is about logic/state rather than what something looks like, this is the wrong branch. Use [LOGIC.md](LOGIC.md).

## What every variant must do

- Diverge on an axis you can name in a phrase: layout, density, personality, motion, or interaction model (Emil Kowalski).
- Fully work with realistic content, never a static shell.
- Leave production code untouched until one variant is chosen.
- Rest on real precedent: search Mobbin for the screen or flow with the interface-design skill's `references/reference-sources.md#mobbin` method, and name each variant's references.

## When this is the right shape

- "What should this page look like?"
- "I want to see a few options for this dashboard before committing."
- "Try a different layout for the settings screen."
- Any time the user would otherwise spend a day picking between three vague mockups in their head.

## Two shapes: default to the single file

### Default: one self-contained HTML file

One HTML file under `docs/design/prototypes/<YYYY-MM-DD>-<topic>/` holds every variant, switchable from the floating bar (or laid side by side when comparison is easier that way). It uses the project's real CSS, fonts, tokens and brand assets where they exist, and realistic content with the states the question needs, so it is not judged in a vacuum. It needs no running app, opens on a phone, and is shown inline by path. Use the same file for a feel, motion or interaction question, with the interaction coded.

### When real data, auth or app context matters: an in-app route

Use this only when the answer depends on what a static file cannot fake honestly: real data, real auth, or the surrounding app. Work on a `prototype/*` branch.

- **Adjustment to an existing page.** Variants render **on the same route**, gated by a `?variant=` URL search param. The existing data fetching, params and auth stay; only the rendering swaps. Something that would naturally live inside an existing page (a new dashboard section, a settings card, a step in a flow) mounts inside the host page.
- **A new page (last resort).** Only when nothing existing can host it: a **throwaway route** following the project's routing convention, named so it is obviously a prototype (include `prototype` in the path or filename). Same `?variant=` pattern. An empty route hides design problems that a populated one would expose.

Show the running route in the host's live preview. In every shape the floating bottom bar is identical.

## Process

### 1. State the question and pick N

Default to **3 variants**. More than 5 stops being radically different and starts being noise, so cap there.

Write down the plan in one line, in the prototype's location or a top-of-file comment:

> "Three variants of the settings page in `docs/design/prototypes/2026-12-14-settings/settings.html`, switchable from the bar."

This works whether the user is here to push back or not.

### 2. Generate radically different variants

Draft each variant. Hold each one to:

- The page's purpose and the data it has access to.
- The project's component library / styling system (TailwindCSS, shadcn, MUI, plain CSS, whatever).
- A clear exported component name, e.g. `VariantA`, `VariantB`, `VariantC`.

Variants must be **structurally different**: different layout, different information hierarchy, different primary affordance, not just different colours. Three slightly-tweaked card grids isn't a UI prototype, it's wallpaper. If two drafts come out too similar, redo one with explicit "do not use a card grid" guidance.

### 3. Wire them together

In the single file, each variant is a section and a few lines of script switch between them, keeping the current key in the URL hash so a reload keeps it. For an in-app route, create a single switcher component on the route:

```tsx
// pseudo-code, adapt to the project's framework
const variant = searchParams.get('variant') ?? 'A';
return (
  <>
    {variant === 'A' && <VariantA {...data} />}
    {variant === 'B' && <VariantB {...data} />}
    {variant === 'C' && <VariantC {...data} />}
    <PrototypeSwitcher variants={['A','B','C']} current={variant} />
  </>
);
```

On an existing page, keep all the existing data fetching above the switcher; only the rendered subtree changes per variant. A new throwaway route under `/prototype/<name>` mounts the same switcher.

### 4. Build the floating switcher

A small fixed-position bar at the bottom-centre of the screen with three pieces:

- **Left arrow**: cycles to the previous variant (wraps around).
- **Variant label**: shows the current variant key and, if the variant exports a name, that name too. e.g. `B (Sidebar layout)`.
- **Right arrow**: cycles forward (wraps around).

Behaviour:

- Clicking an arrow updates the URL (the hash in the single file; the search param through the framework's router, e.g. `router.replace` on Next, `navigate` on React Router, in an app) so the variant is shareable and reload-stable.
- Keyboard: `←` and `→` arrow keys also cycle. Don't intercept arrow keys when an `<input>`, `<textarea>`, or `[contenteditable]` is focused.
- Visually distinct from the page (e.g. high-contrast pill, subtle shadow) so it's obviously not part of the design being evaluated.
- In an app, hidden in production builds: gate on `process.env.NODE_ENV !== 'production'` or an equivalent check, so a stray prototype merge can't ship the bar to users. Put the switcher in a single shared component wherever shared UI lives in the project.

### 5. Hand it over

Run the render-critique loop first, then show the file inline by path, or surface the route URL and its `?variant=` keys. The user will flip through whenever they get to it. The interesting feedback is usually **"I want the header from B with the sidebar from C"**, which is the actual design they want.

### 6. Capture the answer and clean up

Once a variant has won, capture the answer (which variant and why), then capture the prototype the way the [SKILL](../../SKILL.md) describes:

- **Single file**: keep it in its dated folder as `DESIGN.md` evidence, prune what the exploration trail does not cite, and build the winner properly in the product.
- **In-app route on an existing page**: rebuild the winner properly in the page on a task branch; the variants and switcher never reach main.
- **In-app throwaway route**: build the winner as a real route on a task branch; the throwaway route and switcher never reach main.

For an in-app prototype the full set of variants is the primary source, so it stays on its `prototype/*` branch, not the bin, since variant components and the switcher left in main rot fast and confuse the next reader.

## Anti-patterns

- **Variants that differ only in colour or copy.** That's a tweak, not a prototype. Real variants disagree about structure.
- **Sharing too much code between variants.** A shared `<Header>` is fine; a shared `<Layout>` defeats the point. Each variant should be free to throw out the layout.
- **Wiring variants to real mutations.** Read-only prototypes are fine. If a variant needs to mutate, point it at a stub: the question is "what should this look like", not "does the backend work".
- **Promoting the prototype directly to production.** The variant code was written under prototype constraints (no tests, minimal error handling). Rewrite it properly when you fold it in.
