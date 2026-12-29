---
name: verify
description: "Prove that software or a file does what was agreed, and set up a project's checks."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Verify

## Pick the mode

- **Check** (default): prove the current acceptance claims on the real surface. Look for project instructions, verification guides, tests and harnesses first, and reuse what's sufficient, wherever the project keeps it.
- **Set up:** while implementing, fill in missing launch, interaction, evidence and cleanup guidance that the work needs, without being asked, by [project setup](references/project-setup.md). Establish an existing app's baseline before editing where feasible; for a new app, once its first journey runs.
- **Maintain:** when a change alters a documented journey, update that journey and run it again as part of the change. For an explicit audit, cover the guide or features asked for. Read [guide maintenance](references/guide-maintenance.md).

Read-only questions don't trigger setup. Documents and artifacts get checks that suit them, without application scaffolding. A small change reuses a sufficient proof path; don't map the whole app to prove one claim.

## Prove and report

Turn each material claim into a setup, action, expected result, observed result, and **Pass**, **Fail** or **Skip**. Exercise the real path and inspect the resulting state and side effects. Read [acceptance evidence](references/acceptance-evidence.md) when preparing the proof matrix or judging evidence.

- **Tests, typechecks, lint and builds:** keep the complete output and the check's real exit status before summarizing or filtering, by [check output](references/check-output.md). An interrupted run or missing evidence can't establish a pass.
- **A dependency's behaviour under failure** (reconnects, timeouts, concurrent writes, retries): prove it with a test, its documentation or its source. Never assume it.
- **Project configuration, scaffolding or build setup:** verify a clean build or run before review.
- **Rendered interfaces:** check off-screen by default, in a headless browser or simulator against your own checkout's dev server, and attach named screenshots. Read [rendered interfaces](references/rendered-interfaces.md) for ports, widths, evidence and when to show the live preview.
- **A score that decides whether to keep a change, or a batch model or CLI evaluation of more than 15 fresh sessions:** read [evaluation validity](references/evaluation-validity.md) before spending on runs.
- **Doubt about whether important tests would catch a fault:** consider a [scoped mutation run](references/acceptance-evidence.md#mutation-runs) when the risk warrants the cost.
- **Release claims that need more proof:** the [shipping acceptance method](references/source-methods/source-3-skill.md).

A build, a checkmark, another agent's report or a final screenshot alone isn't integrated proof. Tell product failures, harness failures and unavailable environments apart. Report blockers and carry on with independent checks; a required surface you can't reach stays Skip, never Pass.

A generated guide works only after one journey has run end to end and its evidence survives cleanup. Name that journey, and say what hasn't been run. Use only resources and actions the task authorizes: a guide grants no authority to send, publish, deploy, pay or destroy valuable data.
