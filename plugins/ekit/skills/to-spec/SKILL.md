---
name: to-spec
description: "Turn the current conversation into a short, decisions-first spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. Skip it when the work fits one session."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

Read the repository's current tracker configuration and project instructions. If tracker details are unavailable, keep the artifact as a local draft and report what is missing.

## Skip the spec when the work fits one session

If one implementer could build and prove the agreed scope in a single session, write no spec. Say so in one line and hand the settled scope straight to `implement`. A spec earns its place only when the work splits into tickets or crosses sessions.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

3. Move lasting knowledge to its home before writing (see below), so the spec links to it instead of carrying it.

4. Write the spec using the template below, then publish it to the project issue tracker. Apply the `ready-for-agent` triage label - no need for additional triage. Before publishing, run the readiness check in [the implementation contract](references/implementation-contract.md).

## Keep it short

A reader should have every decision within a minute. Lead with decisions; never open with background or restate the conversation. No user-story lists, no prose that repeats a decision, no section filled for completeness: leave out a section that has nothing in it. A spec that runs past about two screens is carrying something that belongs in a ticket, a decision record or a test.

## The spec is a snapshot

The spec records what was agreed for this build and is not kept up to date afterwards. Anything a later build will need goes to its lasting home first, and the spec links to it:

- domain terms to the glossary (`domain-modeling`);
- hard-to-reverse decisions to a decision record (ADR);
- interface direction to `DESIGN.md`;
- behaviour to tests, through the acceptance checks.

<spec-template>

## Decisions

A numbered list of what was decided, one line each, with the reason only where it isn't obvious. Cover what an implementer would otherwise have to decide: modules built or changed, their interfaces, contracts (schemas, APIs, events), states and errors, and the specific interactions. Link the glossary entry, decision record or `DESIGN.md` section instead of repeating it.

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Assumptions

What the spec takes as true without anyone confirming it, each with what would change if it is wrong.

## Examples

A few concrete cases drawn from real inputs where possible: the main path, at least one failure or refusal, and any edge a decision was made for. Each shows the input or action and the expected result.

## Explanation pages

Links to the agreed explanation pages or prototypes, each saying which parts are binding (direction, layout, flow, behaviour) and which are rough. An agreed page is the build's reference for its binding parts only: rough parts are never the target, and the build is expected to be more polished than the page. Leave the section out when there is none.

## Acceptance checks

Each observable claim the build must meet, with the seam or surface that proves it. Test external behaviour, not implementation details, and name prior art in the codebase when it exists.

## Out of scope

What this spec deliberately leaves out, including deferred work.

</spec-template>


## Host note

Use the most efficient supported GitHub or issue-tracker capability available in the current host. Prefer `gh`/`gh api` for structured GitHub state, but use another supported capability when it is materially better or the CLI is unavailable. Keep drafts local when external mutation is not authorized or cannot be completed. For the exact `gh` commands and host-context authentication, read [GitHub CLI](references/github-cli.md).
