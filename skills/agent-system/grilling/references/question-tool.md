# Asking through the question tool

A blocking question tool shows each question as a card the user answers with a click or a short note, and T3 Code surfaces it as user input needed. Ask every round through it when the current tool list has one. Match the capability (a tool that waits for the user's choice among offered options), not a host-specific name: Claude's is `AskUserQuestion`, and other hosts may name theirs differently or have none. A listed tool is proof it exists; never call it to find out. If it is listed but deferred, load it with the host's tool-discovery tool first.

## Map a round onto the tool

- **One question per decision.** Its short header keeps the round's number and title, such as `Q2 Storage` (Claude allows 12 characters).
- **Consequential questions: no pick.** List two to four options in a neutral order, each with its consequence in the description, and no `(Recommended)` label; never a yes/no where yes accepts a proposal. The answer is the user's lean. Give your pick and reason in the reply that follows, as [consequential questions](consequential-questions.md) describes; if it differs from the lean, or the user had no lean, ask that decision again in the next call.
- **Routine questions: recommendation first.** Put the recommended answer as the first option, labelled `(Recommended)`, then the real alternatives: two to four options in all. When a round has several, list them as "I'll do these unless you object" instead of a card each, in a message he sees before the card.
- **No "Other" option.** The tool offers free text, which is how the user combines or rejects options.
- **Length.** The limits in `grilling` apply to the question and each option.
- **Self-contained cards.** The card may be all the user sees while it is open. State the consequence in the question or the option descriptions, and name what the question refers to.
- **Context before the call.** Anything he needs to read first goes in a message they see before the card: `send_to_user` when it is listed (T3 Code); otherwise the reply text before the call. Keep it short; the card carries the decision.
- **Large frontiers.** When the round has more questions than one call takes (Claude takes four), ask them in consecutive calls within the same round. Frontier questions are independent, so the split changes nothing.
- **Options rounds.** Show all three options side by side before the call, as [options rounds](options-rounds.md) describes: render visual options, and send the text comparison table as context. Then ask for the pick: A, B and C (stretch), with the recommendation first for a routine decision and no recommendation for a consequential one. Where the tool has an option `preview` (Claude: single-select questions only), repeat each concept card there as a supplement, never instead of the table.
- **Predict check.** Ask it in chat as an open question, or point to its explanation page; offered outcomes would give the answer away.
- **Closing agreement.** Send "decided for you" and the agreement, within `grilling`'s limits, then ask for confirmation: `Confirm` (Recommended) or `Change something`.
- **Mixed rounds.** Ask the optioned questions through the tool first, then end the turn with the round's open-ended questions in chat, so none is buried in context the card hides.

## Stay in chat when

- No question tool is listed, or a call errors. Ask the numbered chat round instead; never skip the question.
- The question is open-ended and offered options would narrow it unhelpfully, such as describing a destination or naming what feels wrong.

## When no one can answer

A delegated child has no user to ask. It neither calls the tool nor answers its own questions: it returns them, with its recommendations, to its caller. A headless run with no caller applies only the "just decide" rule that [options rounds](options-rounds.md) define for options rounds; any other decision waits as an open question in its output.
