# Which skill?

Follow this only when Elias asks which EKit skill fits a task, whether this thread is using the right one or missed one, or what changed since a date. Ordinary language and dictation count. Discussion, quoted mentions, negation and ordinary task requests don't.

Every answer:

- comes from [the Skill catalogue](skill-catalogue.md), read first. Don't inspect the EKit repository live or answer from memory;
- recommends **active skills only**, which is everything in the catalogue and never a candidate or paused skill;
- checks the host's loaded skill listing. If the skill is missing there, or the two disagree, report that mismatch as a likely sync gap instead of recommending it as ready to run;
- **starts nothing**. Offer to start the owner, and wait for Elias's yes. A recommendation grants no authority: explicit-only workflows, and any skill that merges, publishes, deploys, sends, deletes or changes external state, still wait for Elias's own explicit words.

General browsing belongs to the activation manifest.

## 1. "Which skill should I use for X?"

Choose one owner and answer in this exact shape, with plain labels and no bold:

```text
Owner: <skill>, <why it fits>
Brings in: <supporting skills, or none>
Say: "<exact invocation phrase>"
Stops at: <authority stop, or "works locally">
Also worth naming: <skill and condition>
```

End with a short offer, such as `Want me to start <skill>?`

**Owner** is the exact skill id, then a concise reason that teaches Elias the distinction.

- A skill the request asks to use by name is the owner, even when a sibling also fits; say when the sibling would suit better. A quoted or negated name isn't a request.
- An explicit-only skill is the owner only when the request itself asks for what it does: it names the workflow, or states the situation that its catalogue description opens with, such as a full send, or a named PR to watch. Otherwise the owner is the automatic skill that handles the work, and the explicit-only one goes on `Also worth naming`: `implement` for approved work, which merges by default, with `full-send` named if he may want it left for him or watched.
- `hill-climb` is the owner when he asks for one, or has set a time limit for working on a hard problem. For a bug that keeps failing with neither, the owner is `workflows`, and `hill-climb` goes on `Also worth naming`.
- A skill marked both automatic and explicit has an "On request" part, which its description names. The skill can own ordinary requests, but that part needs asking for in the same way: a security question goes to `security-audit` without starting its full audit.
- Changing a file in a repository, including a prose fix in its docs, belongs to `implement`. Prose that isn't a repository change, such as emails, essays, posts and drafts, needs no EKit skill: use an installed writing skill, or just write it.

**Brings in** lists what the owner will use for this request, from its catalogue `Brings in` column, plus any specialist the request clearly needs.

**Say** is a short natural phrase that invokes the owner, so that Elias learns the wording.

**Stops at** restates the owner's `authority_stop` close to verbatim, in the catalogue's words: what it may do without asking, and what needs separate authority. When the request sets a narrower endpoint, such as a local commit only, state that first and then still give the catalogue's limits. Trim only clauses that plainly don't apply. Never shorten it to the outcome ("an open PR ready to merge") or to a few words. For `No external side effects`, write `works locally`.

**Also worth naming** appears only when an explicit-only workflow, or a `hill-climb` he hasn't asked for or set a time limit for, genuinely applies, with its condition.

**When a deciding fact is missing** and the request could go two ways, don't guess. Show both branches, at most two blocks, each led by the fact that decides it: `If the cause is unknown:` → `workflows`, for the bug route; `If the exact change is already known:` → `implement`. Ask a question only when neither branch is safe to start without the answer.

**When nothing fits**, say in one line that no skill applies and to ask normally. Never stretch the nearest one. If the request looks recurring, suggest `skill-authoring` to judge whether it earns a skill.

## 2. "Is this thread using the right skill?"

1. Name the thread's **current owner** first, or say that none owns it.
2. If it still fits, say so briefly, and name any missed supporting skill or explicit-only workflow that applies.
3. If another active skill fits the remaining work better, give a block in the shape above.

## 3. "What changed since `<date>`?"

Compare the catalogue's `Added` and `Reviewed` dates with the date (`YYYY-MM-DD`):

- **Added:** `Added` on or after it.
- **Revised:** `Added` before it, and `Reviewed` on or after it.

If nothing matches, say so. Always give the catalogue's `Generated` date, and say that the answer is as fresh as the last EKit sync.
