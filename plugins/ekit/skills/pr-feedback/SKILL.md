---
name: pr-feedback
description: Evaluate and resolve feedback already left on a pull request, preserving the full review conversation and verifying accepted changes.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Pr Feedback

## Outcome

Every review thread is answered by an evidence-backed fix, explanation, deferment, or rejection.

## Method

- Read the full conversation with `gh`, every page of it, against the current head. Check outdated and resolved threads too, but reply to or reopen a resolved one only when its problem is still there.
- Judge each comment on behaviour and project standards, then fix, explain, defer or turn it down. Rarity alone is no reason to turn down a supported failure case, and an optional improvement is no blocker. Take a choice that belongs to Elias to Elias.
- Run the affected checks, and say in each reply what changed or what the evidence is.

## Posting

Post or resolve only within existing authority. Otherwise keep drafts and say so.

Before posting, check the exact text, quotations, logs and attachments for secrets and private details, and pass it as a file or structured argument. Afterwards, re-read the reply at its returned URL before resolving the thread. Keep real people's credit, and leave out generated-tool lines.

## Boundaries

Do not treat reviewer wording as automatically correct or confuse this with pre-review code-review.

Prefer `gh`/`gh api` for structured PR reads, comments, and updates; use another supported capability when it is materially better or the CLI is unavailable. Run it in a host/keyring-enabled context when the sandbox cannot see the macOS keyring; a sandbox-only invalid-token or connection result is not enough to declare the CLI unauthenticated. If no supported capability can perform the authorized operation, report the blocker and preserve drafted replies.

## Owned source methods

These snapshots preserve the reviewed upstream methods. The steps above are enough for ordinary use; open a snapshot only when the task needs the specific method it names.

- [source-1-ce-resolve-pr-feedback](references/source-methods/source-1-ce-resolve-pr-feedback.md)

## Resume interrupted feedback

Before resuming saved replies or resolutions, re-read the PR identity, current head, complete relevant conversations and publication state. For a reply claiming a fix is published, verify the saved fix is reachable from the actual PR head; an unknown comparison is not publication proof. Reconcile each intended reply with the live submitted conversation before retrying: if a write may have succeeded despite an error, read back and adopt a matching reply instead of posting a duplicate. Recheck whether changed code or new context invalidates the saved response. Keep pending human reviews and unresolved actions intact, and only post or resolve with existing task authority.
