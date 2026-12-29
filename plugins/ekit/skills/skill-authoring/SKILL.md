---
name: skill-authoring
description: "Create, change or judge an EKit skill: whether it belongs, format, sources, invocation and tests. Also write or revise AGENTS.md, prompts and other text that agents read."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Skill Authoring

## Pick the job

- **Does it belong?** For a new skill, someone else's repository, an upstream update or an old skill that might go, follow [admission](references/admission.md). It's read-only.
- **Text that agents read,** such as `AGENTS.md`, a prompt or a skill's wording: follow [writing for agents](references/writing-for-agents.md). For a file outside EKit, that's all you need.
- **Create or change an approved EKit skill:** the rest of this file, with both guides above.

## Outcome

A valid owned bundle whose routing and observable behaviour match the approved contract.

## Method

1. Read [the owned-bundle contract](references/owned-bundle-contract.md) before repository changes. Confirm the approved [admission](references/admission.md) or update decision, current owner, and sources.
2. Choose the smallest bundle that supplies the approved behaviour. Write discriminating frontmatter and an entrypoint focused on the method, by [writing for agents](references/writing-for-agents.md); link conditional detail where it is needed and retain only useful scripts/assets.
3. Record sources, licences, invocation policy, and owned adaptations so the bundle is attributable and its dependencies are explicit.
4. Run repository checks and realistic positive, nearby negative, authority/failure, and output scenarios required by the contract. For substantial behavioural changes, use [comparative evaluation](references/comparative-evaluation.md). Done when the bundle is valid and observed behaviour matches the approved contract; report unresolved failures rather than activating it.

## Boundaries

This skill does not admit itself, activate candidates, or publish without the corresponding decision and authority. For a merged EKit skill or shared-instruction change, follow the repository's post-merge activation rule; an authorized merge includes its routine local sync, subject to the preview and safety checks.


## Owned source methods

These snapshots preserve the reviewed upstream methods. Open one only for a specific method the task needs; the owned steps above govern routing, authority, and completion. Upstream plugin paths and host instructions are historical context, not additional dependencies.

- [source-2-skill](references/source-methods/source-2-skill.md)
