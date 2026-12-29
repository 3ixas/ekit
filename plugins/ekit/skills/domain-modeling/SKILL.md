---
name: domain-modeling
description: "Settle a codebase's terms and decisions in GLOSSARY.md and ADRs."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Domain Modeling

For changing the project's domain model: its terms and its lasting decisions. Only reading `GLOSSARY.md` for vocabulary doesn't need this skill.

## Files

- **One context (most repositories):** `GLOSSARY.md` at the root, and decisions in `docs/adr/0001-<slug>.md`, numbered in order.
- **Several contexts:** a root `GLOSSARY-MAP.md` points to each one's own `GLOSSARY.md` and `docs/adr/`, such as `src/ordering/`. Decisions for the whole system stay in the root `docs/adr/`.
- **Older projects** may use `CONTEXT.md` and `CONTEXT-MAP.md`. Read those when there's no `GLOSSARY.md`, and suggest a `git mv` to the new names rather than starting a second glossary.

Create a file only when there's something to put in it: the glossary with the first settled term, `docs/adr/` with the first decision.

## During the session

- **Challenge conflicts at once.** "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"
- **Sharpen vague words.** "You're saying 'account': do you mean the Customer or the User?"
- **Test relationships with invented edge cases** that force a precise boundary between concepts.
- **Check claims against the code,** and raise contradictions. "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"
- **Update `GLOSSARY.md` as each term is settled,** not in a batch, in [this format](references/source-companions/GLOSSARY-FORMAT.md). It holds terms only: no implementation details, specs, notes or decisions.

## Decision records

Offer one only when all three are true, and write it in [this format](references/source-companions/ADR-FORMAT.md):

1. **Hard to reverse:** changing your mind later has a real cost.
2. **Surprising without context:** a future reader will wonder why.
3. **A real trade-off:** there were genuine alternatives, and one was picked for specific reasons.
