---
name: strategy
description: "Create or update STRATEGY.md. Use when starting a product, adding a strategy doc to an existing repo, changing direction or roadmap, or when ideate, product-thinking, grill-with-docs, or to-spec need upstream product grounding."
argument-hint: "[optional: section to revisit, e.g. 'metrics' or 'approach']"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Product Strategy

`STRATEGY.md` sits at the repo root and says what the project is, who it serves, how it succeeds and where the team is investing. Other tools and people write in it too; this skill owns only the sections that [the template](references/strategy-template.md) names. Every run:

1. reads [grounding](references/grounding.md) first, then [the interview](references/interview.md) for a new file, or [the update run](references/update-run.md) before touching an existing one;
2. takes its answers from the user, and uses the repo only to ask sharper questions;
3. shows the user what will be written and gives them one round of edits before writing;
4. keeps its frontmatter keys and section headings, because `ideate`, `product-thinking`, `grill-with-docs`, `to-spec` and `dogfood` read them.

**Done:** the file exists and the user has had their edit pass. In this skill's house format, every required section holds an answer that survived pushback, or is explicitly deferred to a linked legacy doc, and the file matches the template. In any other shape, only the approved minimal edits are applied. A section that isn't sharp after two rounds is written as given and named in chat as worth revisiting.

## Boundaries

- **Anchor, not plan.** Features belong in `grill-with-docs`, implementation plans in `to-spec` and `to-tickets`, schedules and priorities in the tracker. Keep them out of the doc, and don't update the tracker or reconcile work in flight.
- **Short is a feature.** Push back on expansion rather than adding sections.
- **Metrics:** record which ones matter and where they live, not what they read today.
- **The shape belongs to whoever created the doc.** Keep a file that is solely this skill's in house format. Edit any other file by meaning, in its own shape, with no uninvited headings, frontmatter or reordering. Never edit a section with an author-approved marker, or a doc the user doesn't own: report the conflict, or write a separate file that links to it. [The update run](references/update-run.md) has the test for each case.

## Phase 0: Ground and route

Any argument, from the user or a calling skill, is a focus hint: a section to revisit (older names such as `approach` or `who it's for` map to the current section) or a scope hint. With none, let the file decide the path.

Build the repo model as [grounding](references/grounding.md) says, and show it before the first question. Then announce the route in one line: no file means Phase 1, after the legacy-doc offer when one applies; an existing file means Phase 2.

## Phase 1: First-run interview

Ask in `grilling` rounds, by [the interview](references/interview.md). Never silently skip a question. The order is purpose, positioning, users, key metrics, tracks, stress test, boundaries (always written), then the optional milestones and brand.

Then fill in [the template](references/strategy-template.md), present the full draft in chat, offer one round of edits and write `STRATEGY.md`.

## Phase 2: Update run

Follow [the update run](references/update-run.md): summarise what's on file, name sections that look stale as candidates, revisit the section that was hinted at or picked, and leave every other section's content untouched. Questions and pushback come from [the interview](references/interview.md), as on a first run.

## Phase 3: Handoff

Say in one line where the file lives, and that `ideate`, `product-thinking`, `grill-with-docs` and `to-spec` will use it on their next run. If none has run here yet, suggest `ideate` or `grill-with-docs`.
