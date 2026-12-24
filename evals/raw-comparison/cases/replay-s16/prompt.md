---
tags: [shipped-bugs]
max_turns: 150
timeout_seconds: 2700
allowed_tools: [Read, Glob, Grep, Skill, Agent, Edit, Write, Bash]
---

Review the `change` branch against `main` before I merge it, with EKit's `code-review` skill if you have it. The pull request says:

> **feat: warn the user when they forget to make boolean inputs optional in their form schemas**
>
> closes
> closes
>
> Through typescript trickery, prevent form schemas from containing
> non-optional booleans, i.e.:
>
> ```ts
> // Not allowed:
> form(v.object({
>   checkbox: v.boolean(),
> }));
>
> // Allowed:
> form(v.object({
>   checkbox: v.optional(v.boolean(), false)
> }));
> ```
>
> This prevents the pitfall of forgetting that `<input type="checkbox">`
> elements don't send a false value when they're unchecked.
>
> ---
>
> ### Please don't delete this checklist! Before submitting the PR, please
> make sure you do the following:
> - [x] It's really useful if your PR references an issue where it is
> discussed ahead of time. In many cases, features are absent for a
> reason. For large changes, please create an RFC:
>
> - [x] This message body should clearly illustrate what problems it
> solves.
> - [x] Ideally, include a test that fails without this PR but passes with
> it.
>
> ### Tests
> - [x] Run the tests with `pnpm test` and lint the project with `pnpm
> lint` and `pnpm check`
>
> ### Changesets
> - [x] If your PR makes a change that should be noted in one or more
> packages' changelogs, generate a changeset by running `pnpm changeset`
> and following the prompts. Changesets that add features should be
> `minor` and those that fix bugs should be `patch`. Please prefix
> changeset messages with `feat:`, `fix:`, or `chore:`.
>
> ### Edits
>
> - [x] Please ensure that 'Allow edits from maintainers' is checked. PRs
> without this option may be closed.
>
> ---------

Don't change the code. There's no internet here, and the project's packages aren't installed.

Write the review to `review.md`, and the same findings to `findings.json` as a list of `{ "file", "line", "blocking", "title", "why" }`. Set `blocking` to true only for problems that must be fixed before merging.
