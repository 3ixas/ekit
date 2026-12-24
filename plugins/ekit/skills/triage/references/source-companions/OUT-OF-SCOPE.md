# Out-of-scope knowledge base

`.out-of-scope/` keeps why each feature request was rejected, so the reasoning survives the closed issue and the same request isn't argued again.

## What goes in

Only an **enhancement** *rejected* as `wontfix`, whether it came as an issue or a PR. Never a bug, and never something closed because it's **already implemented**: that would make later checks report false rejections.

Keep one file per **concept**, with a short kebab-case name that's recognisable from the folder listing (`dark-mode.md`), with every issue that asked for it.

````markdown
# Dark Mode

This project does not support dark mode or user-facing theming.

## Why this is out of scope

The rendering pipeline assumes a single color palette defined in
`ThemeConfig`. Supporting several would need a theme context around the
whole component tree, and somewhere to keep each user's choice.

That doesn't fit the project's focus on content authoring. Theming belongs
to the consumers who embed the output.

## Prior requests

- #42: "Add dark mode support"
- #87: "Night theme for accessibility"
````

Write it as a short, readable design note, with code where it helps. The reason must be substantive and lasting: project scope, a technical constraint or a strategic choice. "We're too busy" is a deferral, not a rejection.

## Checking it

Read every file while gathering context. Match by concept, not keyword: "night theme" matches `dark-mode.md`. Surface a match to the maintainer with the earlier reason, and ask whether they still feel the same way:

- **Confirm:** add the issue to that file's prior requests and close it.
- **Reconsider:** delete or update the file and triage the issue normally. Old issues stay closed.
- **Disagree:** the requests are different, so triage normally.

## Recording a rejection

Once the maintainer rejects a request, add it to the matching file's prior requests, or create a file with the decision, reason and first request. Then comment on the issue with the decision and a link to the file, and close it as `wontfix`.
