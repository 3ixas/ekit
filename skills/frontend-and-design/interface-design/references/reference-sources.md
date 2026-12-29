# Reference Sources

Use sources according to the design problem. Prefer links or screenshots supplied by the user. Search current sources when examples, component implementations, or platform guidance are needed.

## Search order

When the user has no examples to share, build the first reference set in this order. When they supply examples, inspect those first, then follow the same order to complement them. Each step fills only the jobs the previous ones left open.

1. **Mobbin and the bundled library, together.** Both run in every first round; neither replaces the other.
   - Search [Mobbin](#mobbin) for real product screens, flows and website sections: the journey, its key screens and the states the brief implies.
   - Query the Taste library by sector, mood and idea words drawn from the brief, as shown in [the Taste toolkit](taste-toolkit.md#reference-library): `sites.json` for websites and `app.json` styles and patterns for app surfaces. It supplies visual direction across moods. Shortlist, then open each site's live page before showing it; drop sites that are dead or no longer match their entry. App styles and patterns have no live page: present them as written Taste guidance, not as product screens.
2. **Other reference libraries** only for a job Mobbin left uncovered: a [connected library](#other-connected-libraries) the host lists, or one the user confirms they are signed in to through the browser (see [signed-in libraries](#signed-in-libraries-through-the-browser)).
3. **Open web search** only for a job the first two left uncovered, such as a domain convention or expressive visual direction, starting from the galleries below.

Never assemble the set from well-known brands recalled from memory. A product you already know enters only once one of these sources surfaces it and you have inspected it.

Show breadth before depth. The first set has eight to twelve small candidates spread across clearly different moods, for example warm and crafted, stark and typographic, bold and colourful, calm and minimal, each with a one-line reason, so the user can react quickly. Narrow to a few references with distinct jobs after they respond.

Label every reference with its source and query, such as “Taste library: sites.json, kind=hospitality, words=travel,postcard” or “Mobbin iOS screens: ‘travel app trip itinerary’” beside the result's `mobbin_url`. Name the actual words, kind or query in full; a file name, “mood search” or a truncated list is not a label. Say which sources were unavailable or skipped.

## Product and visual references

- [Mobbin](#mobbin) first for real product screens, flows and website sections; [Refero](https://refero.design/) only for a gap Mobbin leaves.
- [ScreensDesign](https://screensdesign.com/) only for a mobile onboarding, permission, paywall or in-app flow gap Mobbin leaves. Use publicly visible app pages, free screen previews, App Store screenshots, and [articles](https://screensdesign.com/articles/); check access at use and stop at Pro gates. Inspect the actual visible screen and its surrounding sequence before adopting a pattern; distinguish a screen description or article's interpretation from a screen or replay actually inspected. Record the app URL, screen/chapter, useful pattern, and any access limit in `DESIGN.md`. Revenue and download estimates are context, not evidence that a design caused conversion or retention. Public access does not grant asset reuse rights. Do not start a trial, subscribe, or depend on paid exports or generation for reference research.
- [FolioDeck](https://foliodeck.pro/) for curated designer, developer, and studio portfolios across product/UX, web, branding, and motion. Use it to discover visual direction, typography, composition, and project or case-study presentation references. Follow a selected entry to the original portfolio and inspect the relevant page before adopting a pattern; record the original URL and the specific quality it contributes. Gallery previews alone do not establish interaction behaviour or permission to reuse assets or code.
- [SiteInspire](https://www.siteinspire.com/), [Godly](https://godly.website/), [Land-book](https://land-book.com/), and [Inspolanding](https://inspolanding.design/) for visual direction and composition. Choose a gallery for a missing reference job; follow selected examples to their original sites before adopting their patterns.
- Section galleries, one per reference job: [Supahero](https://supahero.io/) for hero sections, [Navbar Gallery](https://navbar.gallery/) for navigation, [CTA.gallery](https://cta.gallery/) for calls to action, and [Footer](https://footer.design/) for footers.
- [Refero Styles](https://styles.refero.design/) for real sites' palettes, typography, spacing and components, with AI-readable `DESIGN.md` views. Reconcile the analysis with the live reference and project tokens, then write the project's own contract; source-brand imperatives and export formats do not become project authority. Check export access before promising a downloadable file.
- [Scrolltide](https://scrolltide.co/) for scroll-driven and 3D site references. It sells prompts and templates; use the examples as references, not prompts to paste, which produce the template.
- Products in the same domain for terminology, expected states, and task flow. Treat convention as evidence, not an instruction to clone.

## Design workflow examples

[ui.sh](https://ui.sh/) publishes agent-skill guides and before/after examples rather than a product-screen gallery. Its [Design](https://ui.sh/skills/design), [Ideas](https://ui.sh/skills/ideas), and [Brand Kit](https://ui.sh/skills/brand-kit) pages can help explain a design treatment or show how alternatives and identity boards look in context. Consult a specific page only when its examples answer the current design question; inspect the rendered example before describing it. Keep `interface-design` and the project's `DESIGN.md` in charge of direction and selection; existing refactoring, polish, accessibility, and image skills retain their jobs. Public documentation is not the installed skill source or evidence of its quality. Installation is token-based; free entitlement and skill reuse terms were unverified at review. Use public examples without installing its bundle, copying its prompts, creating an account, or assuming the installer or image generation is free. Reassess actual skill contents, licence and cost before any future import.

## Mobbin

Mobbin is the primary source of real product screens, flows and website sections in every EKit design skill when Elias has an account, and is searched whenever a design decision turns on how real products handle a screen, journey, section or state. A connected Mobbin MCP shows he has one (it requires a paid plan), and his shared instructions say whether he does; do not ask when either settles it.

### Channel

Use the Mobbin MCP (`search_screens`, `search_flows`, `search_sections` and the collection tools) when the host lists it, including as a deferred tool to load first (in Claude Code, search the tool list for “mobbin”); it is a claude.ai connector, so expect it on Claude hosts. Use the signed-in browser (Aside) on mobbin.com only for what the MCP lacks: browsing every screen of one app, Mobbin's UI-element and pattern filters, or playing a flow recording; or when the MCP is not connected. Neither channel avoids the credit limit below: in the browser, use Mobbin's AI search only where Deep mode would apply. Link browser results by their mobbin.com URL; a screenshot of your own tab is for your inspection, not for the repository.

### Choose the tool

| Target | Tool |
|---|---|
| One app screen or component | `search_screens` with `platform` |
| A journey, or a screen whose place in a journey matters | `search_flows` with `platform` |
| A section of a marketing site (hero, pricing, footer) | `search_sections` |

`platform` is `ios` or `web`. There is no Android: search `ios` and say the references are iOS. For a journey, run a flow search and a screen search for its key screen.

### Write the query

- One screen, flow or section per query, starting with its type and the product's domain: "meditation app paywall", "banking app failed payment".
- At most three constraints (a state, step, visible part or tagged trait such as `bottom sheet`), each from the request or the problem. Never add parts you expect the target to have; they narrow results to your guess.
- When choosing between options, name the part, not one option: "paywall with a free trial button", not "paywall with a yearly toggle".
- Leave out taste words, the platform, and the product's name, brand, copy or data. Name another app only to filter results to it.
- Keep `task_intent` and `output_destination` the same across a task (`code` in a repository); write `task_intent` without private details.

### Search freely; spend Deep Search deliberately

Only Deep Search costs AI credits: 5 per successful `search_screens` call with `mode: "deep"`, on the MCP and on mobbin.com alike. Pro includes 300 credits a month (about 60 Deep Searches), with no rollover, and Deep Search is also capped at 500 calls a day. Standard screen search, flows, sections, saving and browsing cost no credits; the MCP allows 60 requests a minute.

- Run as many Standard queries as the reference jobs need: several per job, a second pull when the first is thin (`exclude_screen_ids` for screens, the next `page` for flows and sections), and both a flow and a screen search for a journey.
- On `search_screens`, use `mode: "standard"` for a query with no constraints and `"deep"` for one with one to three. Flows and sections have no mode.
- When Deep Search is refused for credits or the daily cap, rerun the query in Standard, say so, and use Standard for the rest of the session. This is not a reason to switch to the browser. On a rate-limit error, wait the `Retry-After` time.
- Report how many Deep Searches succeeded in the session, and any refusals.

These rules hold whatever the plan's current allowance or beta status.

### Look, cite and record

Examine the returned images; never describe a screen from its metadata alone. Check `app_name` before attributing it. Cite each result by its `mobbin_url` (the `utm_` parameters may be dropped) with platform, tool and query, such as “Mobbin iOS flows: ‘trip planning onboarding’”, and show any `ai_usage_notice` text verbatim. Record references in `DESIGN.md` by `mobbin_url`, never `image_url`, which expires after 30 days. When you need a full-size view, or an image service or delegated brief needs the picture, download it from `image_url` into scratch for that task. Do not commit Mobbin images to a repository, copy a screenshot into the product, or reproduce one app's layout.

### Save approved references

Once Elias has agreed the takeaways from a reference set, save the Mobbin items he approved: list his collections, reuse one whose name matches the product (or the repository when the product is unnamed) or create a private one with that name, save the approved items with `save_content`, and record the approved references in `DESIGN.md` (creating it if it does not exist yet) with a link to the collection, using the link a Mobbin tool returned, never one you constructed. Other skills that cite Mobbin, such as `ui-polish`, record their references in `DESIGN.md` only when they update it and the project has one, and never save to collections. This standing authority covers only those private saves: never save unapproved candidates, make a collection public, share it or comment. Browser sessions stay read-only: without the MCP, record the links in `DESIGN.md` and say the collection was skipped.

### When Mobbin is unavailable

- Tools not listed: say the Mobbin MCP is not connected and use mobbin.com through the signed-in browser.
- A refusal for plan, sign-in or access (not an AI-credit or daily Deep cap, handled above): give the tool's reason in plain words, do not retry, and switch to the browser.
- An error with no reason or a timeout: retry once, then switch.
- Few or loose matches are not a failure: change the query.

If neither channel works, say so and continue the [search order](#search-order). Never describe a search that did not return results.

### Privacy

Mobbin logs each query's text against Elias's account. Describe the pattern generically ("empty state for a team member list"); leave out confidential product details, and do not upload private screenshots without his approval. In an NDA or client repository, confirm the terms allow Mobbin before searching.

### Mobbin's own skills

On Claude, Mobbin's plugin skills may also load; its `search` skill can guide queries alongside this method. Where they conflict with this section, this section governs, including the fallback when Mobbin is unavailable, which they tell you not to work around. EKit's design skills keep ownership of redesign and direction requests: do not hand them to Mobbin's `redesign-screen`, though its before-and-after board is a fine output format when Elias asks for one.

## Other connected libraries

Use another reference-library MCP only for a job Mobbin left uncovered. Check the host's tool list; do not assume a connection. The shape of results is not documented for every service, so read what a call actually returns.

- **Refero** (`https://api.refero.design/mcp`): styles (typography, colour, spacing, components), screens, flows, apps, sites, and similar screens. Needs a paid plan; usage is metered at roughly 8,000 calls a month, so say roughly how many calls were used.
- **ScreensDesign** ([MCP](https://screensdesign.com/mcp/), `https://api.screensdesign.com/v1/mcp`): semantic app/screen/flow search, app context, and saved collections. Its documented access requires Pro, with OAuth or scoped API keys and fair-use budgets. Deferred: use the public references above, without installing or authorizing it. Recheck current pricing and obtain authority for any paid plan before reconsidering connection.

The Mobbin privacy and recording rules apply to every library.

### Signed-in libraries through the browser

A library the user is signed in to may be reachable through the host's signed-in browser, such as Aside; follow that browser's own skill. Mobbin's account follows the [Mobbin](#mobbin) rule; use any other library only after the user confirms they have the account. Search read-only in your own tab: no saves, collections, downloads, uploads, account changes, trials or purchases. Use generic queries with no private product details. Stop at a paywall or usage limit and say so. Record the library, platform and query with each result.

## Components and interaction

- [shadcn/ui](https://ui.shadcn.com/) for accessible component foundations that become project-owned code.
- [Beautiful UI](https://beautifului.dev/), [BeUI](https://beui.dev/), and [Rare UI](https://rareui.com/) for component inspiration and possible implementations.
- [Transitions](https://transitions.dev/) for interaction and transition references.
- [Design Spells](https://designspells.com/) for recorded product details: gestures, sheet transitions, selection feedback, microinteractions, and playful touches. Browse by platform or interaction tag when a specific detail needs a reference; open the individual spell and watch its clip rather than inferring motion from the title or a still. Record its URL, trigger, state change, and useful behaviour in `DESIGN.md`; mark timing or spring values estimated from video. Use publicly accessible examples, checking access at use. These are references, not reusable component source or proof of usability. `motion` owns implementation, interruption, reduced-motion alternatives, and performance; retain only details that serve the product's task or approved signature. Link to the example without importing recordings or assuming asset/code reuse rights.

Inspect the actual source, implementation quality, dependencies, accessibility, responsiveness, and license before reusing code. A visual example can inform a design even when its code cannot be copied.

## Additional component sources

Use these after the project direction identifies the interaction or signature. Add components through the project's own shadcn setup. `motion` owns choreography, and `libraries-dev` keeps its existing seven-effect scope. Search one suitable catalogue for the missing job rather than fetching every library.

| Source | Choose it for | Reuse and integration boundary |
|---|---|---|
| [Kokonut UI](https://kokonutui.com/) | Animated inputs, cards, navigation and AI interface states. | Free components MIT; Pro is separate. Inspect React, Tailwind, Motion and primitive requirements for the selected component. |
| [React Bits](https://reactbits.dev/) | A deliberate shader background, text effect or interactive signature; visual editors help tune it. | Current free source uses MIT plus Commons Clause restrictions: product use is allowed, standalone component/tool/export redistribution is restricted. Check the exact selected source; keep code out of reusable skill/component packs. Choose its TypeScript/CSS or TypeScript/Tailwind variant to match the project. |
| [Magic UI](https://magicui.design/) | A beam explaining connections, a meaningful globe, marquees or other selected animated components. | Free components MIT; Pro blocks/templates separate. Inspect dependencies and semantics instead of copying a whole decorative section. |

React Bits (`@react-bits`) and Kokonut (`@kokonutui`) support the shared shadcn MCP. With an approved project, inspect its `components.json` and merge only the needed registry namespace: `https://reactbits.dev/r/{name}.json` or `https://kokonutui.com/r/{name}.json`. Preserve existing registries, aliases and components. Search/view a chosen item and inspect files/dependencies before adding it through the project's package manager. Magic UI offers its own MCP, but direct official docs and registry source are sufficient; another global integration is not required.

Before accepting any component, map it to project tokens and real state, inspect its source and licence, test keyboard/touch/responsive behaviour, and provide reduced-motion and unsupported-canvas/WebGL fallbacks. Keep essential text and controls usable without the effect; pause continuous work when hidden where appropriate. Code-based effects still consume bundle, CPU and GPU resources: measure input responsiveness and frame cost on a constrained device. Never assume a shader is cheaper than an image or video.

For dashboard charts, choose the chart from the comparison people need to make, then keep the project's chart library. [Bklit](https://bklit.com/docs/installation) (`@bklit`, `https://ui.bklit.com/r/{name}.json`) is an option for React/shadcn: its chart components are MIT, but Bklit Studio's source can't be reused. For generated brand assets, pass the approved DESIGN.md decisions to `images`; component catalogues do not choose a new brand direction.

## Effects and animated components

Add an effect only after the direction is approved, and only where it carries the recorded signature or a real product job. Pick the cheapest technique that achieves it: CSS before a motion runtime, a motion runtime before WebGL. Reserve WebGL and canvas effects for a deliberate signature, test them on a low-end device, and keep a reduced-motion path. `motion` owns timing and choreography; `libraries-dev` owns its seven Libraries.dev effects.

| Source | Use it for | Licence and caveats |
|---|---|---|
| [Trickle](https://github.com/akaieuan/trickle-UI-kit) | Text animation. Pure CSS keyframes, server-component safe, under 1 kB each; shadcn registry install. | MIT. Prefer it over a motion runtime for text. |
| [Motion Primitives](https://github.com/ibelick/motion-primitives) | General animated components built on Motion and Tailwind; shadcn registry install. | MIT. Beta: pin the version you install. |
| [UI Layouts](https://github.com/ui-layouts/ui-layouts) | Creative section blocks. Each block ships a `design.md` brief naming its thesis, palette, and required primitives, a useful model for recording a signature component. | MIT. Depends on Motion and Tailwind. |
| [Paper Shaders](https://github.com/paper-design/shaders) | Zero-dependency shader backgrounds and fills (mesh gradients, dot fields). | Apache-2.0. Pre-1.0 with breaking changes: pin the exact version. WebGL. |
| [Canvas UI](https://github.com/DavidHDev/canvas-ui) | Fluid, shader, and 3D effects drawn over the live page, with a GPU-overlay fallback. | MIT with Commons Clause: fine inside a product, not for resale as a component kit. Relies on the experimental HTML-in-canvas API. WebGL or WebGPU. |
| [Hyperiux components](https://github.com/Hyperiux-Immersion-Labs/hyperiux-components) | Next.js interaction effects installed by its CLI. | Free effects MIT; Pro effects need a paid account. Its MCP limits source fetches to a few a day, so browse the site instead. |
| [Cursify](https://github.com/ui-layouts/cursify) | Custom cursor ideas. | No licence: inspiration only; do not copy its code. |


## Imagery and icons

When a project has no photographs of its own, prefer real pictures of the subject's world to drawn substitutes or stock: [Openverse](https://openverse.org/), [Wikimedia Commons](https://commons.wikimedia.org/), [The Met open access](https://www.metmuseum.org/art/collection), and the [Art Institute of Chicago](https://www.artic.edu/collection) hold public-domain and openly licensed images. Use only CC0, public domain, CC BY, or CC BY-SA unless Elias approves otherwise, record each image's title, creator, licence, and source, and show the required credits in the product.

- [3dicons v1](https://3dicons.co/collection/b68cf8-v1) explicitly labels its illustrative icons CC0. Other collections and premium assets need their own licence checks. Use these for illustration when the direction fits; retain the project's functional icon family for navigation and controls.
- [Amicons](https://amicons.design/) is an optional Figma/SVG icon family with free and paid packs. Before choosing it, check the downloaded pack's licence and coverage; record the variant, grid and stroke in `DESIGN.md`. Keep one functional icon family. A public preview or free checkout does not establish redistribution rights or authorise a purchase.
- [liquid-glass](https://glass.samasante.com/) refracts the live page; glass is a known AI default, so use it only as a recorded signature. Verify the exact package, licence, browser behaviour, readability and fallback for the selected use; the web effect is separate from Apple's native platform APIs.

## Platform guidance

- [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/) for Apple platforms.
- [Material Design](https://m3.material.io/) for Android conventions and interaction guidance.
- [WAI](https://www.w3.org/WAI/) and the current WCAG recommendation for accessibility requirements and techniques.

## Recording a reference

For each selected reference, store its URL or local image, the part being used, why it fits the product, and what must not be carried over. References should make decisions reviewable, not become an unfiltered mood board.
