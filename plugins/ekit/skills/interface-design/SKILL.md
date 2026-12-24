---
name: interface-design
description: Design a substantial new product interface or visual direction, or redesign an existing one, from product intent and Mobbin-backed references through user-approved direction and rendered verification. Owns Mobbin-based redesign requests. For focused craft in an established interface, use ui-polish.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Interface Design

The result is a direction the user has approved, grounded in the product and in references you reviewed together, and recorded in `DESIGN.md`. When implementation is in scope, verify it on the built surface.

Four gates hold in every design:

1. **Ask for the user's examples before searching**, on an open direction. End the turn and wait.
2. **Show references and agree what to take from them before proposing directions.**
3. **Get approval before implementing** a new or materially changed consequential visual decision. Reuse approval for an unchanged one.
4. **Never share or publish a design without Elias's yes.**

Use this for a new product surface, a new visual direction or a substantial redesign. Use the existing system for small settled changes, `ui-polish` for focused craft, `grill-with-docs` for unsettled behaviour or information architecture, `wayfinder` for an uncertain route to a known destination, and `prototype` for a focused experiment.

Start at the first unresolved decision. When resuming, check `DESIGN.md` and its linked evidence, and reuse agreed references, decisions and approval that still apply. Revisit a phase when evidence changes its decision.

## 1. Frame and review references

Learn enough about the audience, job, journey, platform, constraints and success to guide the search. For an existing surface, inspect the running interface and its source. For a redesign, follow [redesign preservation](references/redesign-preservation.md) and carry the baseline into verification.

Then read Elias's [taste note](references/taste-note.md) for what he chose before and why. Use it to ask better questions, never to pick or narrow a direction. From here on, keep it current as he makes choices, without asking about each entry.

**Examples first.** If the user gave none and hasn't said whether they have any, ask and end the turn. Search only after they supply some, say they have none, or tell you to go ahead. Inspect the ones they give first, and use what you learn to find complementary ones, starting with Mobbin.

**Search** in the [search order](references/reference-sources.md#search-order), from the product brief when they have no examples:

- Every review searches [Mobbin](references/reference-sources.md#mobbin) for real screens, flows and sections, and queries the bundled [Taste reference library](references/taste-toolkit.md#reference-library) for visual direction. Use another library or open web search only for a job those left uncovered.
- Never build the set from brands you remember. Open each website's live page before showing it.
- Show breadth first: many small candidates across clearly different moods, each labelled with its source and query. Narrow to a few with distinct jobs once the user reacts. [Reference-led design](references/reference-led-design.md) has the review.

**Agree the takeaways before proposing directions.** Explain what could transfer, ask what they respond to, and turn that into specific design qualities. If a preference could lead to different designs, name your reading and wait for them to confirm or correct it. Carry the agreed takeaways and exclusions forward, and save the approved Mobbin references to the project's Mobbin collection. Reuse an earlier agreement that covers the open decision.

## 2. Explore directions

Turn the agreed qualities into product-specific directions with realistic content and reachable states. Unless the request names screens or a flow, every direction for an app or product shows the main working screen, filled in as it looks when people do its core job; a home or empty screen alone can't carry a direction. Keep copy that helps people understand, decide, act or avoid errors, and omit decorative eyebrows and redundant subheadings or helper text.

For an unresolved consequential decision, show three concrete directions side by side on named axes, with their references and a recommendation, and a stretch where it fits. Invite the user to pick, combine or reject. Reuse the round when it also answers the screen decision. As the [taste note](references/taste-note.md) guidance says, one departs from its patterns, and the design idea separating the options is named in plain words. Use `grilling` when exhaustive exploration is warranted or requested.

- Make and show each on the surface that [design surfaces](references/design-surfaces.md) selects: by default one self-contained HTML file in the project repo, shown inline by path. It also covers file location, the design mirror, a canvas on request, and what to do when rendering or the artifact server is unavailable.
- Search Mobbin for the states the direction must cover (empty, loading, error, permission) and any new screen or flow decision, unless recorded references already answer it.
- For a specific web question, use the relevant [Taste toolkit](references/taste-toolkit.md) branch, and run a draw when it would broaden the decision. Use `motion` when movement matters.

Update [the design contract](references/design-contract.md) with the exploration trail and the direction to critique.

## 3. Critique and approve

Before Elias sees a direction, run the [render-critique loop](references/design-surfaces.md#render-critique-loop), at most three rounds. Fix material problems before asking for sign-off, and report what each round changed.

Use [screenshot critique](references/screenshot-critique.md) for the shared checks and the app or website lens, and [AI-default patterns](references/ai-default-patterns.md) when they help to diagnose what you see. Stress-test a substantial direction on contrasting real screens, states and sizes. Compare it with the product's job, the reference takeaways (recorded Mobbin screens open beside the render), responsive targets and accessibility. Keep user feedback, sketches and artboards apart from observed rendering and usability evidence.

Update `DESIGN.md` with the selected direction, evidence and gaps, and record the approval. At sign-off, copy the approved design to the project's [design mirror](references/design-surfaces.md#design-mirror), prune the prototype folder, and check that the [taste note](references/taste-note.md#keep-it-current) holds what he chose.

## 4. Hand off and verify

Give implementers the approved screenshots themselves, not a description, with the hierarchy, tokens, assets, states, copy, accessibility, responsive behaviour and motion. After approval, add a short pointer to `DESIGN.md` in the project instructions. A design-only request ends here.

When implementation is in scope, use `implement`, relevant specialists and `verify` to check the real interface and interactions at representative sizes and states, in the production build too when there is one. For web surfaces used on phones, use `ui-polish`'s mobile-web mode and actual iOS Safari evidence. Report unavailable checks. If evidence calls for a material change of direction, reopen that decision and get approval first.

## Authority

`DESIGN.md` governs project-owned components and external design systems. Exploration is evidence, not a decision. Preserve approved decisions and existing behaviour within the task's authority.

External writes, paid actions and disclosing private data need their own authority. During design work Elias has given standing authority to save approved references to a private Mobbin collection, to create and update private artifacts, the design mirror and on-request Design canvases, and to keep his private [taste note](references/taste-note.md#keep-it-current) in `3ixas/ekit-plans` current. The NDA and client provider check still applies.

## Owned source methods

Open the snapshots on [skill selection](references/source-methods/source-3-skill.md) or [web interface guidance](references/source-methods/source-4-web-design-guidelines.md) only for that method or its upstream context. The steps above govern routing, authority and completion.
