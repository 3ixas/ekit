# Routing review

Use when the shared instructions call for a routing review, or when Elias asks for one. It checks whether the role table still sends work to the right models. The Lead runs it.

1. Read every routing outcome since the last review: `gh search prs "Routing:"`, plus escalation handoffs and Principal records.
2. Look for implementation consuming too much Claude capacity, Astra taking too many routine reviews, review that is regularly blocked, and common `same-model` reviews.
3. Propose role-table changes, each with the outcomes behind it. This only reports: a change needs Elias's yes.
4. Add the review record below the model evidence brief in the Obsidian vault: `10 Areas/Engineering/Notes/Market Intelligence/AI Coding Models Developer Experience Brief 2026-11-22.md`. The supplementary Fable brief is `Claude Fable 5.2 Developer Experience Brief 2026-12-01.md`.

When a new model version triggered the review, run the [new-model update](new-model-update.md) too, and report the two separately.
