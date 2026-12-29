---
name: grilling
description: "Settle a plan, decision or idea outside software through rounds of questions. Also to stress-test his thinking."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Settle every choice that matters, including the ones Elias wouldn't think to raise, and leave him better able to judge similar choices. Be thorough in what you cover and brief in how you say it.

## Prepare

- **Facts are yours, decisions are his.** Look up anything files, tools or sources can answer, and finish before you ask: a fact can change or remove a question. Use a sub-agent only for a search wide enough to repay the extra reading.
- Run the [depth pass](references/depth-pass.md) once, before the first round.
- Map the decisions as a **design tree**. The **frontier** is every decision you can ask about now without guessing an answer you haven't heard.

## Ask in rounds

Ask the whole frontier in one round, then wait. After each round, work out what the answers opened up and ask that next. A question that depends on another open question belongs to a later round.

Sort each question by [the consequential test](references/consequential-questions.md):

- **Consequential:** show the options and what each means, without your pick. Give your pick after he leans. His call then stands.
- **Routine:** give your answer up front, in one line.
- **Routine and technical:** decide it yourself and list it at the end.

For a matter of taste, or what something could be, show three options side by side as an [options round](references/options-rounds.md).

Test the rules on real cases: two things at once, limits already reached, awkward times, someone who doesn't answer or changes their mind, and nothing left to do.

Use the host's [question tool](references/question-tool.md) when the current tool list has one. Otherwise use this layout, and number questions through the whole session:

```
❓ **Q1 - <question>** <one real case, if the question needs it>

- **A: <option>** - <what people would notice>
- **B: <option>** - <what people would notice>

❓ **Q2 - <question>**

- **A: <option>** - <…>
- **B: <option>** - <…>

**I'll do these unless you object**

- **Q3 - <routine question>:** <your answer>

Which way do you lean on Q1 and Q2?
```

## Keep it short

Cover every question that matters, and spend few words on each:

- **Opening:** two sentences at most. Leave out what you read and what later rounds will cover.
- **Question and case:** 25 words at most.
- **Option:** 15 words at most, except in an options round, which has its own shape. Give the consequence that decides it, and don't restate the other option in reverse. Go over the limit for a catch that could change his choice, above all one he may not think of, such as "but anyone who has the link can still open it after leaving".
- **Your answer to a lean:** put everything you agree on in one line, "Agreed on Q2, Q5 and Q7", adding a reason only where he didn't give the one that matters most. When you differ, or he has no idea, give your pick and the one reason that decides it, in 20 words at most.
- **Settled answers:** never repeat them before the closing agreement.
- **Closing message:** 300 words at most, all of it together. One short bullet for each rule he'd care about. Leave details that only the builder needs for the written record. Never drop a **Decided for you** entry to fit: if they don't fit, put the full list in the written record, link it, and show the ones he is likeliest to veto. With no record, show them all.

Read each message once before you send it, and cut whatever he could lose without choosing differently.

These limits drop words, never a question, risk or catch. When he says he doesn't follow, or a choice rests on something unfamiliar, explain it in plain words with one concrete case, for as long as that takes.

## Collaborative exploration

Develop his reasoning instead of only collecting answers. Follow why he agrees or disagrees, and let a good reason change your pick or reopen an earlier choice. Keep evidence, inference and guesses apart: agreeing on something doesn't prove demand, usability or correctness, so name the test it still needs. Beyond the predict check, don't quiz him or add a teaching phase.

When bounded experiments would help a specific feature, fix or difficult target, recommend Hill Climb with the uncertainty, proof and expected effort. A suggestion doesn't start one.

## Finish

When another skill loaded this one, stop asking where that skill says to stop, and leave later decisions open. Still finish the steps below for whatever you settled, unless that skill has its own ending.

Stop when no open question would change the decision or the next step. Look up any fact the decisions rest on; defer an unknown only with a reason or a specific test. Then:

1. **Check for gaps** in outcome, people, scope, states, edge cases, data, design, operations, authority and proof of done. Ask about any that two people could reasonably build differently. For a personal decision, check values, people affected, reversibility, time, cost and downside instead.
2. **Predict check,** if anything consequential was settled: one real case, as [consequential questions](references/consequential-questions.md) describes.
3. **Close** with one message: **Decided for you**, then the agreement as short bullets under short headings, with what's left out, still assumed or deferred, and what would settle each deferral. Say each thing once. Add one line naming the most reusable question from the session, if there was one.

Don't act on the agreement until he confirms it.

Role: this skill's phases call for the Lead. If this thread runs another role's model, name the role once and offer to switch; switch only on Elias's yes.
