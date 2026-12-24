# Writing agent briefs

An agent brief is the comment posted when an issue or PR moves to `ready-for-agent`. It's the contract an AFK agent works from; the original body and discussion are only context. For an issue it describes the change to build. For a PR it describes what's left to do *to the existing diff*, and "Current behavior" is the state of that diff.

- **Durable.** It may wait for weeks while the code moves. Name interfaces, types, signatures and config shapes. Never give file paths or line numbers, or assume today's structure will last.
- **Behavioural.** Say what the system should do, not how to build it. "`SkillConfig` accepts an optional `schedule` of type `CronExpression`", not "add a field on line 42".
- **Testable.** Each acceptance criterion can be checked on its own. "Descriptions over 1024 characters end with `...` at a word boundary", not "truncation works".
- **Bounded.** State what is out of scope, including nearby features that look related.

## Template

```markdown
## Agent Brief

**Category:** bug / enhancement
**Summary:** one line on what needs to happen

**Current behavior:**
What happens now: the broken behaviour, or what the feature builds on.

**Desired behavior:**
What should happen afterwards, with edge cases and error conditions.

**Key interfaces:**
- `TypeName`: what needs to change and why
- `functionName()`: what it returns now, and what it should return
- Config shape: any new options

**Acceptance criteria:**
- [ ] Specific, testable criterion

**Out of scope:**
- What should not be changed in this issue
```

## Example, for a PR

```markdown
## Agent Brief

**Category:** enhancement
**Summary:** Finish the contributor's `--json` output flag for `triage list`

**Current behavior:**
The PR adds a `--json` flag that serializes the issue list. The happy path
works. Errors are still printed as human text, and the flag has no tests.

**Desired behavior:**
With `--json`, all output, including errors, is well-formed JSON on stdout,
and exit codes are unchanged. Output without the flag is untouched.

**Key interfaces:**
- The command's error path emits `{ "error": string }` under `--json`
- Reuse the serializer the PR already added; don't introduce a second

**Acceptance criteria:**
- [ ] `triage list --json` emits valid JSON for success and error cases
- [ ] Exit codes match the non-JSON command
- [ ] A test covers the success output and one error case
- [ ] Output without `--json` is byte-for-byte unchanged

**Out of scope:**
- Adding `--json` to any other command
- Changing the JSON shape the PR already defined
```
