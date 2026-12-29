# Strategy Template

- Use the user's own language. Don't turn it into generic PM-speak.
- This skill's sections together read in under 5 minutes, each in at most 4 sentences, except Principles, Key metrics and Tracks. Other writers' sections are theirs: never shorten, move or change them.
- Write the sections in this order, and add none beyond this template.
- Milestones and Brand are optional: delete them if unused. Boundaries is always present.
- Set `name` to the product name, as in the title, and `last_updated` to today's date (YYYY-MM-DD). Don't repeat the date in prose.
- Keep at most 5 principles, one main metric plus at most one for each track, and 2 to 4 tracks. A meaning deferred to a linked legacy doc counts as carried there.
- Purpose and Positioning must connect: one clearly responds to the other.

Replace every `{{placeholder}}`; none may remain.

~~~markdown
---
name: {{product_name}}
last_updated: {{YYYY-MM-DD}}
---

# {{product_name}} Strategy

{{Only when the user chose to link to a legacy doc: "See VISION.md for the project's principles; this document carries direction." Then keep each section below to what's specific to strategy, and don't restate that doc.}}

## Purpose

{{1-2 sentence diagnosis: the user's situation and the crux that makes it hard, and so why the product exists. No solution language.}}

## Positioning

{{1-2 sentence guiding policy: the choice this product commits to, which a neighbouring product couldn't truthfully claim.}}

## Users

**Primary:** {{Persona name}} - {{one-sentence job, e.g. "They're hiring {{product_name}} to..."}}

<!-- Repeat for more personas only if truly necessary. -->

## Principles

- **{{A choice that settles many questions, e.g. "One obvious way to do each thing."}}** Proved by: {{the decisions already made that show it}}

<!-- At most five. "None yet: added as decisions are made." for a new project. -->

## Boundaries

- {{one line per item the team is tempted by and has decided against; "Nothing named yet." if none}}

_Resist a change when:_ {{one line, from the proposals the user resisted in the stress test; omit if none}}

## Key metrics

- **Main: {{metric name}}** - {{one-line definition; how it's measured}}. Today: {{figure, date, or "not measured yet"}}. Goal: {{figure}}.
- **{{track name}}: {{metric name}}** - {{the same, only where it helps}}

{{Where a number would be false, replace the list with one line: "Finished when: ..."}}

## Tracks

### {{Track name}}

{{One line: the investment area, not a feature list.}}

_Why it serves the approach:_ {{one line}}

## Milestones

- **{{YYYY-MM-DD}}** - {{externally visible milestone: a launch, fundraise, conference or renewal}}

## Brand

**One-liner:** {{single-sentence pitch}}

**Key message:** {{2-3 lines if useful}}
~~~

Leave the template's comments out of the written file.
