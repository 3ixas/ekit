---
name: grilling
description: Explore a plan, decision, or idea through exhaustive shared questioning until consequential choices are settled. Use when Elias requests Grilling or wants to stress-test their thinking; discussing the workflow or quoting its name is not an invocation.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Explore until you reach a shared understanding and the user is better equipped to reason about similar decisions themselves. Map this as a **design tree**: every consequential decision branches into the decisions that hang off it.

Read [collaborative exploration](references/collaborative-exploration.md) before the first round. Make the reasoning behind consequential questions accessible within the existing conversation, adapting to what the user understands. Domain skills supply their own questions, methods, artifacts, and evidence; this skill supplies the shared exploration method.

Before the first round, run the [depth pass](references/depth-pass.md) on what the user brought: the outcome one level up, what an expert would add, the rawest evidence, an expert-level target, and the independent proof of done. It deepens the tree; anything that would raise scope or ambition enters as a frontier question, never as a silent assumption.

When a specific feature, bug fix or difficult target would benefit from bounded experiments, recommend Hill Climb with the uncertainty, proof and expected effort. Refine its outcome within this frontier before proposing execution; reuse the closing agreement. A suggestion does not start a climb.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round and number each question. Sort each one by the test in [consequential questions](references/consequential-questions.md): a consequential question shows its options and their consequences without your pick, asks which way the user leans, and gets your pick and reason after the lean; a routine question keeps your recommended answer up front; a routine technical choice leaves the round for the closing "decided for you" list. Then wait for the user's answers before the next round.

Ask each round through the host's blocking question tool when the current tool list has one, following [asking through the question tool](references/question-tool.md). Use chat only when no such tool is listed, a call fails, or a question is open-ended with no sensible options. In chat, format a round like so:

```
❓ **Q1** - **<consequential question title>**: <what it decides and why it matters>

- **A: <option>** - <what the user or Elias would notice>
- **B: <option>** - <what the user or Elias would notice>

Which way do you lean?

---

❓ **Q2** - **<routine question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

When a frontier decision is generative or a matter of taste (what something could be, how it could feel, what shape it takes), show options instead of asking: three concrete options side by side, each diverging on a named axis, one of them a stretch option, with your recommendation (after the lean when the decision is consequential). The chosen option seeds the next, more concrete round. Follow [options rounds](references/options-rounds.md) for when to use them, their shape, the ladder of concreteness, rendering, and the exploration trail.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context and a focused brief to find it; if the host cannot provide fresh context or a sub-agent, report the limitation and investigate with available tools; don't ask the user for anything you could look up yourself. Wait for running explorations to report before asking the next round: a fact can change or remove a question, and questions asked early arrive again in extra batches. The _decisions_ are the user's: put each to them and wait.

The session is done when the consequential frontier is empty, every fact the decisions rest on has been looked up, and the choices meet the decision-ready standard in collaborative exploration. A fact you could look up is never parked in a "not verified" list. Resolve material unknowns that no lookup can settle, or explicitly defer them with an acceptable reason or a specific test; do not keep branching into implementation details or interesting questions that cannot change the decision or next step. Before calling it done, run the gap check, show the "decided for you" list, run the predict-then-reveal check from [consequential questions](references/consequential-questions.md) (on an explanation page when the decision has something to see or click), and present the settled agreement for confirmation as described in [the question-frontier method](references/question-frontier.md). Briefly surface the most useful reusable thinking from this session. Do not act on the agreement until the user confirms you have reached a shared understanding.
