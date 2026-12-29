---
name: pr
description: "Write a PR body, or work through review comments already left on a PR."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

**Review comments to deal with?** Follow [feedback](references/feedback.md) instead. It posts and resolves only within existing authority.

Use this template for writing the PR body:

```markdown
## Summary

<one sentence: the problem this solves and what it makes possible>

<diagram, diff-sketch, or tree>

## Before and After

<labelled before and after screenshots or diagrams of the same scenario>

## Evidence

<observed results and any evidence gaps>

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: potential ramifications of merge>
```

## Sections

Skip all preambles and keep prose brief. Use the user's domain language from `GLOSSARY.md` (or an older `CONTEXT.md`).

### Summary

Open with exactly one sentence on why the change exists: the problem it solves and what becomes possible once it ships.

Then show the key point in the smallest view that makes it clear, next to the sentence it supports. One is usually enough. Keep only the calls, files, props, states and boundaries the reader needs.

| Point | View |
|---|---|
| Logic or an algorithm | Pseudocode in a `text` block |
| Control flow | A call tree, indented by depth |
| UI structure | A component tree with the state and package boundaries that matter |
| File responsibility or a broad refactor | A shallow file tree, with a short comment for each entry |
| A data contract | The table, type, or request and response, cut to the fields that matter |
| Several components talking | A Mermaid diagram |

Use a `diff` block of the same view when the shape already exists and the change is the point. Show the whole block when most of it is new, when leaving parts out would hide ownership or order, or when someone needs to copy it.

### Before and After

Show the PR's main change as two labelled pictures of the same scenario. For UI changes, embed comparable screenshots when practical. For anything else, use paired diagrams, such as Mermaid flows. Say so when a state didn't exist before or is gone after. Prose tables, diffs and text-only examples don't replace the pictures; put them in Summary or Evidence.

If there are no screenshots, or the real before state is out of reach, say so and use a labelled illustration where you can. An illustration explains the change. It never proves that it works.

### Evidence

Give what you observed, and name the gaps that matter. Test results and console output are the best evidence, with the command or test named. Show a failing before and a passing after only when you saw both. Never present a sketch or an expected result as an observed one.

When the spec or ticket links an agreed explanation page, link it and list each difference from its binding parts (direction, layout, flow, behaviour) with the reason. Say so when there is none. Differences from rough parts, and extra polish, need no entry.

`gh` and the GitHub API can't upload images. Attach screenshots in this order:

1. **Browser upload (preferred).** With a browser tool signed in to GitHub, open the PR, attach the images to a comment and submit it. GitHub hosts them as lasting `user-attachments` URLs. Posting the comment is publishing, so the delivery caller's authority applies.
2. **Assets branch.** Commit the images to a throwaway branch such as `pr-assets/<pr-number>` (never the PR's own branch, the target or the default branch), push it, and link the `raw.githubusercontent.com` URLs. In a private repository they don't show for other viewers. Say in the PR that the branch can be deleted after the merge.
3. **Preview link.** Link the deployment preview, name the routes and viewports to check, and say that the images aren't attached.

Check each image for secrets and private information before publishing it, and keep the files small.

### Merge Danger

**Door:** two-way when the change can be walked back, one-way when it can't, such as deleted data or another step that's hard to reverse. **Blast Radius:** what the change could affect, such as other consumers, layout or phones.

For a consequential change, say how to roll it back or turn it off, and what a code revert can't undo, such as migrated or deleted data. If that route is unknown or untested, say so. Leave this out for a routine change.

## Before it's published

This skill writes the body; it doesn't authorise publishing it. Before submitting, the delivery caller checks for an existing PR for the same branch and base, follows the repository's template and title conventions, and checks all text and attachments for secrets and unrelated private details. Keep credit for human contributors, and leave out generated-tool attribution. The caller also owns submitting, checking the returned URL, attaching it to the chat where possible, and following CI and review.

## Credits

The Summary visuals come from Dex Horthy's `show-me` skill; see [credits](references/credits.md).
