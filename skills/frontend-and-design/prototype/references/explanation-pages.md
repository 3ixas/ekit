# Explanation pages

An **explanation page** lets Elias judge a visible decision by playing through it: at each step he predicts what happens, then the page reveals it. It is the visual form of `grilling`'s predict-then-reveal check. The thread running the grilling (`grilling`, or `grill-with-docs` through it) makes the page with this skill; it is not handed to another thread.

## When

- Make a page only when the decision being checked has something to see or click: a screen, a flow, a state a user would notice changing. Otherwise the check stays in chat, as the `grilling` skill's `references/consequential-questions.md` describes.
- When Elias asks for a page, make one, whatever the decision.
- One page per check. It covers the decisions that check is about, not the whole session.

## Opening

The top of the page says, in a few short lines and before anything else:

1. **What it's for:** the decision it explains, in his terms.
2. **What to do:** walk through it and predict before each reveal.
3. **Exactly what to answer:** for example, "Reply in chat with your prediction for P1 to P3, and anything that surprised you." Name the questions; never leave the reply open-ended.

## Predict, then reveal

- Place each predict question at a point in the flow: show the state, ask what happens after the next action, and keep the answer behind a reveal control until he clicks it.
- Ask open questions. Offered outcomes give the answer away.
- He answers in chat. Compare each answer with the agreement; a wrong prediction reopens the decision it exposed, as in `grilling`.

## Scope

- **A change that touches more than one screen:** the main flows end to end, with realistic fake content (no lorem ipsum, no real personal data), at least one failure case (an error, refusal, empty or offline state), and predict questions along the way.
- **A self-contained change:** just its screen, with the states the decision covers.

## Binding and rough

Label every part on the page, visibly, as one of:

- **Binding:** direction, layout, flow and behaviour the decision settled. The build must match these.
- **Rough:** everything else, such as exact copy, spacing, colours and sample content, unless the decision was about them.

The build is expected to be more polished than the page. Rough parts are never the target. Specs and tickets link the agreed page, the Spec reviewer checks the build against its binding parts only, and the PR lists and explains any difference from them.

## Surface

- **A Claude artifact** wherever the host can publish one: a private artifact, republished in place when the page changes so its link stays stable.
- **An HTML file** as the fallback on hosts that can't publish artifacts (Codex, Antigravity, T3 without the artifact tools): in T3 shown through `html_preview` and `html_render`, elsewhere linked by its absolute path.
- **In a project repo,** keep the page's HTML in the dated folder that the `interface-design` skill's `references/design-surfaces.md` sets, and publish the artifact from it. Once Elias agrees the page, it is the build's reference: keep it when pruning.
- Build it as one self-contained HTML file that needs no build step or running app, with small images and fonts embedded as data URIs, so it opens on its own, on a phone and in `html_preview`. Use the project's real styles where they exist; they stay rough unless the decision is about them. Before Elias sees it, render it headless at phone and desktop width and click through every step and reveal; fix what is broken. If rendering is unavailable, say so.
- Sharing the page beyond Elias needs his yes, and the NDA and client provider check applies before project material reaches an artifact.
