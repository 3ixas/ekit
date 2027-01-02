# Learn from corrections

This applies to design, writing and working preferences. Project and personal facts stay with their own owners.

## Collect

For each candidate keep a source quote or attributable diff, what the agent did, the result the user wanted, and any reason they gave. Look for:

- explicit corrections, and confirmed choices a fresh agent would miss;
- the user's edits to the agent's output, though a changed file alone doesn't prove who changed it or why;
- repeated nudges: capture the final accepted result and its scope, not each step;
- reverts, rejected variants and deletions: record what was rejected without inventing the reason.

One-off content, functional bugs and corrections to task understanding aren't preference rules, though they can support environment findings. A useful rule prevents the same mistake on a different instance of the same work. Finding nothing is a valid outcome.

## Generalise and reconcile

- Take the narrowest reusable scope the evidence supports. Keep exceptions, exact values and the strength of the user's wording: one change from 400ms to 200ms doesn't establish a 150–200ms range.
- Check existing design contracts, project instructions, standards, skills and personal guidance first. If an equivalent rule exists, find out whether it was discoverable, loaded, clear and applicable, and propose the smallest repair. Stronger wording doesn't fix an unread rule.
- Show both sides of a contradiction and get a choice before replacing anything. Being newer doesn't settle it.
- Use the user's reason. Otherwise label yours **inferred** and get it confirmed before saving; the private taste note marks a guess as a *reading* instead. Never present your own best practice as the user's preference.
- Test the rule against the original mistake: could a fresh agent still make it, or does the rule forbid an accepted exception?

## Choose a destination

- **Project design:** the existing `DESIGN.md` section. Propose the file or section only when needed, with a pointer from the project instructions if it would go unfound. Stay consistent with `interface-design`'s contract.
- **Design choices across projects:** Elias's private taste note, following the `interface-design` skill's guidance. It has his standing permission, so entries need no approval. The project's own rule still goes in its `DESIGN.md`.
- **Project working or coding preferences:** existing project guidance or review standards, split between checks and judgement as `SKILL.md` step 3 says. Not everything belongs in global instructions.
- **Personal writing:** the user's own writing skill or voice guide, when there is one, holds the authoritative context. A choice for one session isn't automatically a personal rule.
- **Personal knowledge:** the user's own notes, through a notes skill when one is installed. Never put personal facts in generic skills, or update host memory implicitly.
- **Shared instructions or skills:** [EKit and skill improvements](ekit-improvements.md).

For a violation a machine can detect, prefer a lint rule, token restriction or test, with a short rule and reason in the guidance. Say what the check would flag from the existing code, and label an estimate you haven't run. Keep conditional detail in an existing reference with a short pointer. Don't create skills or reorganise documents because a section got long.

## Propose, then save approved items

Number the candidates: **evidence → rule or repair → reason → scope → destination**, plus a concrete check where it fits. Name questions, conflicts and useful exclusions briefly. Let the user approve some and not others, in ordinary language.

Record taste-note entries directly and say in a line what changed. Write anything else only once it's approved and its questions are settled; broader implementation authority doesn't approve a newly inferred preference. Keep the accepted wording, exceptions and unrelated rules. Store the rule and reason with a date and a source pointer or short quote. In public guidance use a private pointer or an approved sanitised summary, never private transcript excerpts.

Show the diff. Run approved checks across the codebase and report existing violations with their count. If enforcing one would break existing checks, ask whether to fix them or lower the severity. Without authority, don't change component code, fix unrelated violations or weaken enforcement.

## Prune existing guidance

Read the named guidance, what points to it, and session evidence when it's asked for. Propose merges for duplicates, expose contradictions, and name vague or undiscoverable rules. Keep supported reasons and exceptions. Where history is missing, say so: don't invent the original reason, call a rule obsolete without support, or strengthen a preference into a ban. The same approval and diff rules apply.
