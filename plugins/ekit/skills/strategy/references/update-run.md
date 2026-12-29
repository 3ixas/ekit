# Updating an existing STRATEGY.md

## Whose file is it?

Decide from the file itself before you edit; history can't tell you who wrote a section.

**Solely this skill's** when it has at least one `##` heading from the template, every `##` heading is from the template, and there's no HTML-comment marker from another tool. Headings count whether current (`Purpose`, `Positioning`, `Users`, `Principles`, `Boundaries`, `Key metrics`, `Tracks`, `Milestones`, `Brand`) or legacy (`Target problem`, `Our approach`, `Who it's for`, `Not working on`, `Marketing`). Keep this file in house format on any write: rename legacy headings, use the template's order, offer a missing required section and set `last_updated`.

**Multi-writer** when any other heading or another tool's marker is present beside this skill's own. Rename this skill's legacy headings, but reorder nothing, and don't edit or restyle anything foreign.

**Any other shape**, such as prose or someone's own format:

- Read it by meaning. A section is present when the doc expresses it anywhere, under any heading.
- Make only additive or minimal changes, in its own idiom. Don't restructure it, add frontmatter or headings uninvited, or repeat a meaning under a new heading.

In every file:

- **Never edit a section with an author-approved marker**, such as `<!-- <tool>: author-approved 2026-07-10 -->`, including its heading, or a doc the user doesn't own. Report the conflict, or write a separate file that links to it, and leave the rest to its owner.
- Leave sections this skill didn't write in place. If this run learned something that makes one false, make the smallest edit that keeps its intent true, and say so in chat.
- When a section already carries a meaning under another heading, merge into it and don't add a duplicate. Rename it only if it's one of this skill's legacy headings. When this skill adds a section the file doesn't have, use the template's heading.

The worst outcome is turning someone's doc into this template and breaking what already reads it.

## The update run

1. Read the whole file and summarise it in 3 to 5 lines. Mention any renamed headings in chat; the rename leaves their content alone.
2. Check every section for drift against the repo model, not only against what changed since `last_updated`, because a targeted update moves that date without reviewing the rest. Name each section that looks stale, with the evidence, as a candidate and not a verdict.
3. Go to the section the focus hint named. Without one, ask in a `grilling` round, with drift candidates first, then: "Purpose", "Positioning", "Users", "Principles, metrics, tracks, boundaries, or other". The user may pick any section.
4. Re-interview that section with full pushback. Weak content isn't approved just because it's already written.
5. Preserve every other section's content exactly. In a house-format file with no Boundaries or Principles, or with metrics that lack today's figure or a goal, offer to add them; never add them silently, or to a file in another shape.
6. If the file has YAML frontmatter, set `last_updated` to today's ISO date. If it has none, leave it that way.
7. Show the changes, take one round of edits, and write the file.
