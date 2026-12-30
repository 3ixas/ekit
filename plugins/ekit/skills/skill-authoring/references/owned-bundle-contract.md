# Owned-bundle contract

## Source layout

An active, candidate, or paused bundle lives at `<lifecycle>/<group>/<id>/`. `SKILL.md` and `metadata.json` are required. Declare `role` in `metadata.json`: `lead` or `engineer` only for a skill whose phases belong to that role (it triggers a one-time switch offer in the other role's thread), otherwise `either`. Set `added` to the date the bundle first enters EKit and leave it unchanged afterwards; update `reviewed` on each review. In EKit, regenerate with `skills.py catalog --apply` after any bundle change so the Skill catalogue stays current. Let the model start a skill (`automatic`) unless starting it spends a lot, opens private data, carries a permission or needs Elias there; only then is it user-requested (`explicit`), and `owned_changes` says which. For a user-requested skill, add `agents/openai.yaml` with `allow_implicit_invocation: true`; do not disable model invocation. Write descriptions as natural-language triggers in about 110 characters, because every thread loads them all; name a neighbouring skill only when the two get mixed up. Start a user-requested skill's description with “On request”. When only part of a skill waits to be asked for, name that part after “On request” in the description, list both `automatic` and `explicit`, and say in `SKILL.md` that ordinary work never starts it. Commands are optional, and supporting handoffs within an authorized workflow need no second invocation. Request recognition is model-guided, not an action permission boundary. Add references, scripts, assets, or evaluations only when they change real behaviour.

## Instructions

- A new skill has to earn its place: a test shows it beats Claude without it, and it says why the job doesn't belong in an existing skill. There's no limit on the number of skills. `config/budget.json` caps the text every thread loads, which includes every skill's name and description, and `skills.py check` fails above it. Lower the cap when you get under it; only Elias raises it.
- Make the frontmatter description discriminating enough for routing.
- Keep the entrypoint focused on outcome, decisions, method, and boundaries.
- Link conditional detail at the point it becomes relevant.
- Preserve authority boundaries. A skill never grants permission to send, publish, deploy, delete, pay, or expose private material.
- Do not encode project facts, personal knowledge, generic tutorials, or provider documentation that should be queried live.

## Provenance

For each meaningful source, record its repository or package identity, immutable revision, exact path, digest, licence treatment, use, and owned changes. Imported text retains required notices. Independently written synthesis must say so. Do not list a source that did not affect the bundle.

## Evaluation

Run the repository check and unit tests. For substantial changes, exercise:

- a request that should select the skill;
- a nearby request that should select another owner;
- an authority or failure boundary;
- the main observable output or mutation path.

Candidates stay outside the installed projection until those checks justify an explicit promotion decision.
