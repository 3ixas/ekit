---
name: interface-design
description: Design a substantial new product interface or visual direction, or redesign an existing one, from product intent and Mobbin-backed references through user-approved direction and rendered verification. Owns Mobbin-based redesign requests. For focused craft in an established interface, use ui-polish.
---

# Interface Design

## Outcome

A user-approved direction grounded in the product and in references you have reviewed together, recorded in `DESIGN.md`. When implementation is in scope, verify it on the built surface.

Use this workflow for a new product surface, a new visual direction or a substantial redesign. Use the existing system for small settled changes and `ui-polish` for focused craft. Use `grill-with-docs` for unsettled product behaviour or information architecture, `wayfinder` for an uncertain route to a known destination, and `prototype` for a focused experiment.

Start at the first unresolved decision for the requested scope. Check `DESIGN.md` and its linked evidence when resuming. Reuse agreed references, decisions and approval where they still apply. Open the guidance for the work at hand. Revisit a phase when evidence changes its decision.

## 1. Frame and review references

Establish enough about the audience, job, journey, platform, constraints and success to guide the search. For an existing surface inspect the running interface and its source. For a redesign, use [redesign preservation](references/redesign-preservation.md) and carry the baseline into verification.

For an open direction, check the request for specific examples the user wants you to consider. If they gave none and have yet to say whether they want to share any, ask and end the turn so they can answer. Begin searching only after they supply examples, say they have none to share, or ask you to proceed. When they supply references, inspect those specific examples first. Use what you learn from them to search for complementary examples, starting with Mobbin.

Search in the [search order](references/reference-sources.md#search-order), from the product brief when they have no examples: every reference review searches [Mobbin](references/reference-sources.md#mobbin) for real product screens, flows and sections, and queries the bundled [Taste reference library](references/taste-toolkit.md#reference-library) for visual direction. Use another library or open web search only for a job those left uncovered. Never build the set from brands recalled from memory. Open each website's live page before showing it. Show breadth first: many small candidates across clearly different moods, each labelled with its source and query. Narrow to a few examples with distinct jobs once the user reacts. Use [reference-led design](references/reference-led-design.md) for the review.

Show the examples and explain what could transfer **before proposing directions**. Ask the user what they respond to. Translate their feedback into specific design qualities. If a preference could lead to different designs, name your interpretation and wait for the user to confirm or correct it before proposing directions. Carry the agreed takeaways and exclusions into exploration, and save the approved Mobbin references to the project's Mobbin collection. Reuse prior agreement when it already covers the open decision.

## 2. Explore directions

Translate the agreed qualities into product-specific directions using realistic content and reachable states. Keep copy that helps people understand, decide, act or avoid errors. Omit decorative eyebrows and redundant subheadings or helper text.

For an unresolved consequential visual decision, show three concrete directions side by side on named axes, with their references and a recommendation. Include a stretch where appropriate. Invite the user to pick, combine or reject them. Reuse the round when it also answers the screen decision. Use `grilling` when exhaustive exploration is warranted or requested.

- Use the cheapest inspectable surface that answers the question, from a sketch to a local prototype. Present local surfaces as live pages. Use T3's `html_render` first when available, then a Claude artifact or a linked HTML file. In T3, choose an artifact for phone review, element comments or sharing.
- Search Mobbin for the reachable states the direction must cover (empty, loading, error, permission) and for any new screen or flow decision it raises, unless the recorded references already answer it.
- For a specific web direction question, consult the relevant [Taste toolkit](references/taste-toolkit.md) branch. Run a draw when it would broaden the decision. Consult `motion` when movement matters.
- If a generation service helps, record the provisional or chosen direction in `DESIGN.md` before starting the service loop. Use [generator prompting](references/generator-prompting.md) and the relevant [Claude Design](references/claude-design-loop.md) or [Stitch](references/stitch-loop.md) loop. Before external writes, confirm what will be sent or changed unless already authorized. Use a local alternative when a service is unavailable or skipped, and record the reason and any evidence gaps.

Update [the design contract](references/design-contract.md) with the exploration trail and the direction to take into critique.

## 3. Critique and approve

Use [screenshot critique](references/screenshot-critique.md) for the shared checks and the relevant app or website lens. Read [AI-default patterns](references/ai-default-patterns.md) when they help diagnose visible problems. Stress-test substantial directions on contrasting real screens, states and representative sizes. Compare against the product job, reference takeaways (open the recorded Mobbin screens beside the render), responsive targets and accessibility. Fix material problems before asking for sign-off. Separate user feedback, sketches and artboards from observed rendering and usability evidence.

Update `DESIGN.md` with the selected direction, supporting evidence and gaps. Obtain and record approval for new or materially changed consequential visual decisions before implementation. Reuse approval for an unchanged direction.

## 4. Hand off and verify

Give implementers the approved hierarchy, relevant tokens, assets, states, copy, accessibility, responsive behaviour and motion. Add a short project-instruction pointer to `DESIGN.md` after approval. A design-only request ends with the handoff.

When the request includes implementation, use `implement`, relevant specialists and `verify` to check the actual interface and interactions at representative sizes and states. Inspect the production build as well as development output when a build exists. For web surfaces used on phones, use `ui-polish`'s mobile-web mode and actual iOS Safari evidence. Report unavailable checks. If evidence calls for a material direction change, reopen the affected decision and obtain approval before implementing the change.

## Boundaries

`DESIGN.md` governs project-owned components and external design systems. Treat exploration as evidence. Preserve approved decisions and existing behaviour within the task's authority. External writes, paid actions and private-data disclosure require the corresponding authority; Elias has granted standing authority only for saving approved references to a private Mobbin collection.

## Owned source methods

Open snapshots only for their specific method. The owned steps above govern routing, authority and completion. For upstream context on [skill selection](references/source-methods/source-3-skill.md) or [web interface guidance](references/source-methods/source-4-web-design-guidelines.md), consult the relevant snapshot.
