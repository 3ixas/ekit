# Strategy Interview

Ask in `grilling` rounds: number the questions that can be asked now, give your recommended answer or the likely weak point for each (after the user leans, when the question is consequential), and wait. A section whose answer depends on an earlier one belongs to a later round.

1. **Prefer free-form answers.** Where positioning or tracks have several genuinely different stances, use an options round: three stances side by side, each on a named axis, one of them a stretch, with your recommendation after the user leans. Use multi-select only for routing.
2. **Push back on every weak answer**, including weak content that's already in the file. This is the core of the skill.
3. **Two rounds per section at most.** Then capture what the user gave, and note the section as worth revisiting.
4. **Quote the user's own words back** when you challenge them. Don't name the anti-pattern ("that's a vanity metric"); ask the sharper question.
5. **Ask for 1 to 3 sentences.** If they write a paragraph, ask which sentence matters most.
6. **Ground the question, not the answer.** Open with what the repo model suggests and let the user correct it. Where the repo and the answer disagree, that's the pushback question ("the README says X; you just said Y. Which is it?"), and the user's answer is what gets captured.
7. **Capture answers in the user's own language.**

## 1. Purpose

**Ask:** "What's the core problem this product solves, and what makes that problem hard?"

**Strong:** names a user's specific situation and the crux that makes it hard now. You could imagine the problem being absent and know the difference.

| Weak answer | Push towards |
|---|---|
| A goal ("we need to grow revenue") | What in the world makes that hard, and whose situation changes? |
| A vague wish ("people need better tools") | Whose situation, doing what? What do they try today, and why doesn't it work? |
| A symptom ("users churn after 30 days") | What happens in their world that makes them stop caring? |
| Too broad ("communication at work is broken") | Which users, doing what, and when does it hurt most? |
| A missing feature | What outcome would the feature give them? |

**Capture:** one or two sentences with the situation and the crux. No solution language.

## 2. Positioning

**Ask:** "Given that problem, what's your approach: the commitment or principle that makes it tractable?"

**Strong:** a choice that implies alternatives *not* pursued, broad enough to direct many decisions and specific enough to rule things out. "We win by doing X differently", not "we do these things".

| Weak answer | Push towards |
|---|---|
| Values ("customer-obsessed") | What do you do differently from what users could pick instead? |
| A feature list | What bet makes you pick those features over others? |
| A product description ("we use AI to draft replies") | What's the choice inside it that the obvious alternative doesn't make? |
| The goal again ("be the market leader") | How does the product win? |
| Several approaches at once | Which one organises the rest? |
| No link to the problem | How does this solve the problem you named? If it doesn't, one of the two is wrong. |
| Any neighbour could say it ("the simplest way to do X") | What claim can only you make? |

**Capture:** one or two sentences, ideally ending in or implying "so that [outcome tied to the problem]".

## 3. Users

**Ask:** "Who is the primary user, and what job are they hiring this product to do?"

**Strong:** one primary persona, named by role or situation, with a concrete job as a verb phrase. Others are secondary.

| Weak answer | Push towards |
|---|---|
| Several primary personas | Who matters most? One of them drives the decisions. |
| A demographic ("25-45 year olds") | What are they trying to do that makes them pick this up? |
| A role alone ("PMs") | PMs doing what, in which situation? |
| A generic job ("be more productive") | Productive at what, specifically? |

**Capture:** the persona and a job sentence: "Solo founders running their own roadmap. They're hiring the product to keep strategy and execution aligned without a PM on staff."

## 4. Principles

Draft these; don't ask for them cold. Look for the choices the user has already made: decision records, closed issues, corrections, what the product leaves out. Group the ones that share a reason, and name the reason. Then show up to five, each with the decisions behind it, and ask what's wrong.

**Strong:** one principle answers many questions, and a sensible product could have chosen the opposite. "One obvious way to do each thing" beats "don't touch the menu".

| Weak draft | Push towards |
|---|---|
| A rule about one screen | What reason did they give, and what else does it settle? |
| True of any product ("simple", "fast") | What did they give up for it? |
| No decision behind it | Leave it out until one exists. |
| How the user likes to work | That belongs in their own instructions, not this product's file. |

A new project has no decisions yet, so write "None yet: added as decisions are made." Don't invent any.

**Capture:** each principle in a sentence, with the decisions that prove it.

## 5. Key metrics

**Ask:** "What one number would tell you this is working? What does it read today, and what should it reach?"

Then ask whether any track needs its own number. At most one each, and only when it helps.

**Strong:** it can fall, it would regress if the product got worse, and someone can measure it this week.

| Weak answer | Push towards |
|---|---|
| Vanity or cumulative counts (total signups, hours saved) | What moves when users get value? What's the rate or ratio that can fall? |
| Several, with no main one | If only one could improve this quarter, which? |
| Team output (deploys per week) | If output doubled and users didn't care, would that be a win? |
| Unmeasurable ("user delight") | How would you check it on a Tuesday? |
| No goal ("make sign-up better") | Better than what, and by how much? |

**When a number would be false,** as on a personal site, ask for a plain finish line instead: what would be true when it's done?

**Capture:** each with a one-line definition, how it's measured, today's figure with its date, and the goal. If nobody has measured it, write "not measured yet" and ask whether they can start.

## 6. Tracks

**Ask:** "What are the 2-4 tracks of work you're investing in to execute the approach?"

**Strong:** 2 to 4 named areas of investment that follow from the approach, each broad enough to hold several features.

| Weak answer | Push towards |
|---|---|
| Features ("Slack integration, dark mode") | What investment area does each live in? |
| Too many | Which 3 are essential? The others fold in or drop. |
| No link to the approach | How does it serve the approach? If it's a separate bet, name it as one. |
| Vague ("improve the product") | What makes this area different from the others? |
| Only one | What 2 or 3 things does the product need to be good at? |

This is the one section where recent commits or PRs help. Offer them as a question; a burst of work doesn't make a track.

**Capture:** for each, a name, a one-line purpose and why it serves the approach.

## Stress test

Run this once sections 1 to 6 are captured, before Boundaries and before drafting. Pose 3 to 5 concrete proposals, one at a time, aimed at the draft's fault lines: a tempting feature just off the approach, a second persona pulling elsewhere, a track that would starve another, a metric that looks good while the approach fails. Use real tempting directions from the repo model where there are any. The user must reasonably be able to answer either way; skip a foregone conclusion.

- The strategy already decides it the same way: confirmed, move on.
- It can't decide it, or decides it differently: ask the sharpening question and update the captured answer.
- The user resists the proposal: a candidate for Boundaries.

One round per proposal. Never add a section or metric to absorb one.

## 7. Boundaries

**Ask:** "Is there anything you've explicitly decided *not* to do right now that's worth naming? This is for things the team keeps being tempted by."

Offer the proposals the user resisted; don't invent others or encourage a long list. One sentence each. The section is always written, and says so in one line when nothing came up.

From the resisted proposals, draft one line completing "Resist a change when ...", which a future reader can apply to a concrete proposal. Show it with the list, and drop it if nothing was resisted.

## 8. Milestones (optional)

**Ask:** "Are there any dated milestones worth anchoring: a launch, a fundraise, a conference, a renewal? Skip if none apply."

Skip by default. Capture only real, externally visible ones, verbatim with dates. It isn't an internal schedule.

## 9. Brand (optional)

**Ask:** "Any positioning or narrative language you want the doc to carry: a one-liner, a tagline, a key message? Skip if not yet."

Skip by default. Keep it to 2 or 3 lines.

The structure follows Richard Rumelt's *Good Strategy Bad Strategy* (diagnosis, guiding policy, coherent action). Recommend it if the difference between a slogan and a strategy isn't clear yet.
