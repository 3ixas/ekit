# How to state confidence

Every claim sits in one tier. The tier decides its section and its wording.

| Tier | What it needs | Section | Wording |
|---|---|---|---|
| **Direct** | Someone wrote down the reason: a PR, ticket, document, chat or code comment | What We Found | Plain: "This exists because X", with the citation beside it |
| **Supported** | Several indirect pieces point the same way | What We Found | "The evidence points to X:", with each piece cited |
| **Inferred** | A fair reading that nothing states | What We Can Reasonably Infer | "appears to", "likely", "suggests", with the reasoning: "Given A and B, C seems likely" |
| **Speculative** | Plausible, but other stories fit as well | Competing Hypotheses | "One possibility is X, but we have no direct evidence" |
| **Unknown** | Searched, and not found | What We Don't Know | What was searched, where, and with which words |

- "Because", "the reason is", "was designed to" and "the team decided" claim Direct or Supported evidence. Put the citation right beside them, or hedge.
- Don't write "obviously", "clearly" or "of course". Write "the evidence suggests", not "I think".
- Today's sense isn't yesterday's reason. The code may be copied, outdated or a mistake.
- Nobody mentioning something isn't evidence that it didn't matter.
- When the user suggests a reason, test it. Say with citations whether it holds, and what does.
- When a ticket and a PR give different reasons, both can be true. Show both and let the user judge.
