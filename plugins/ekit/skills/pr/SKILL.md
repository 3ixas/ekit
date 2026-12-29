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

Write the PR body from this template. No preamble, brief prose, and the words of `GLOSSARY.md` (or an older `CONTEXT.md`).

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

- **Summary.** Exactly one sentence first. Then the smallest view that makes the key point clear, usually one: pseudocode for logic, a call tree for control flow, a component tree for UI structure, a shallow file tree for a broad refactor, the table, type or request for a data contract, or a Mermaid diagram for several components. Use a `diff` of that view when the shape already exists and the change is the point; show it whole when most is new or cutting it would hide ownership or order.
- **Before and After.** Two labelled pictures of the same scenario: comparable screenshots for UI when practical, paired diagrams for anything else. Say so when a state didn't exist before or is gone after. Tables, diffs and text don't replace the pictures. When there are no screenshots, or the real before is out of reach, say so and use a labelled illustration; it explains the change and never proves it works. To attach images, follow [images](references/images.md).
- **Evidence.** What you observed, naming the command or test, and the gaps that matter. Show a failing before and a passing after only when you saw both. Never present a sketch or an expected result as observed. When the spec or ticket links an agreed explanation page, link it and list each difference from its binding parts (direction, layout, flow, behaviour) with the reason, or say there are none. Rough parts and extra polish need no entry.
- **Merge Danger.** Two-way when the change can be walked back; one-way when it can't, such as deleted data. Blast radius is what it could affect, such as other consumers, layout or phones. For a consequential change, say how to roll it back or turn it off, what a code revert can't undo, and whether that route is unknown or untested. Skip this for a routine change.

## Before it's published

This skill writes the body; it doesn't authorise publishing it. The delivery caller first checks for an existing PR for the same branch and base, follows the repository's template and title conventions, and checks all text and attachments for secrets and unrelated private details. Keep credit for human contributors, and leave out generated-tool attribution. The caller also submits it, checks the returned URL, attaches it to the chat where possible, and follows CI and review.

The Summary views come from Dex Horthy's `show-me` skill; see [credits](references/credits.md).
