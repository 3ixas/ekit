---
name: workflows
description: "Start here to build, design, market or run a product, fix a bug, speed up or improve a codebase, change live data, research a decision or change EKit. Also says which EKit skill fits, or what changed."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

Take a whole job from idea to finished, stopping only where Elias has something to decide.

## Pick the route

Name the route in one line and start. Elias can name a different starting point. Read only the route you need; it names the skill for each step.

| Job | Route | Where it stops for Elias |
|---|---|---|
| Web product or feature | [web product](references/web-product.md) | Agree it. Use the rough version. Approve the release |
| New or redesigned interface | [interface](references/interface.md) | Give examples, or say there are none. Agree what to take from references. Pick a direction. Use one real screen |
| Bug, or something slow | [bug](references/bug.md) | Only if the right behaviour is a choice |
| Look for improvements in a project: speed, cost, code quality, tests, CI, a backlog, agent time or repeated agent mistakes | [improve a project](references/improve-a-project.md) | Pick the check. Allow reading of agent history. Pick from its list. Approve each batch of closures |
| Research that ends in a decision | [research](references/research.md) | Make the decision |
| Change to EKit | [EKit](references/ekit.md) | Approve the change |
| iPhone app | [iPhone app](references/iphone-app.md) | As the first two, then: live with it, invite testers, approve submission |
| Market or sell something | [marketing](references/marketing.md) | Pick the buyer. Write to them, then talk to a few. Set the limits. Approve the message. Paying and staying? |
| Look after a live product | [live product](references/live-product.md) | One weekly list. Urgent faults at once |
| Test whether an idea is worth building | `product-thinking`, then [run the test](references/idea-test.md) | Answer the hard questions. Accept the verdict |
| Write in his voice | `writing` | Only the draft. Sending is his |
| Learn a subject | `teach` | He does the work. Approve the destination and route changes |
| Plan the week or tomorrow | `planning` | Choose what happens. Say yes to the final plan |

Asked which EKit skill to use, whether this thread has the right one, or what changed since a date? Follow [which skill](references/which-skill.md) instead.

## Rules every route shares

- **The route is a default, not a fence.** Mix, reorder, drop or leave it when the job calls for that, and say so.
- **A settled change with nothing left to choose skips the route.** Take it straight to `implement`, or just do it when it isn't a repository change.
- **Load `implement` before the first lasting edit to a repository.** It sets up the branch and the proof. Throwaway prototypes don't need it. Work Elias hasn't approved at the next stop stays on that branch, unmerged.
- **At a stop,** say what's done and what's next in one line, and wait. Between stops, keep going.
- **Keep what was agreed in a file** with the project, so that a new thread can carry on. If the repository is public, as EKit's is, private notes go in `3ixas/ekit-plans` instead. When the job is only to look or advise, write nothing.
- **When Elias corrects a choice,** put the correction in that file, so that he needn't make it twice. If it's really about what the product should be, it belongs in the principles in `STRATEGY.md`; the `strategy` skill says how.
- **After two failed fixes to the same problem,** go back to the step that settled it. If it's still uncertain and worth experiments, start `hill-climb` only inside a time limit Elias has already set for this work. Otherwise suggest it, with the benefit, the proof and the likely effort, and wait.
- **Changing stored data or a live system:** work in stages, each with a check and a way back. Remove the old path only once nothing uses it. A question about compatibility doesn't authorise starting.
- **Making something faster or cheaper:** measure before and after under the same conditions, change one thing at a time, and keep only clear gains.
- **Publishing, spending, sending and deleting need Elias's yes.** Picking a route isn't one. The skill that does the step says what counts. Work he asked for merges once its gates pass, except the merges `full-send` lists.

## Hand choices over slowly

When the job already writes to the project, do this at each stop where Elias chooses. First write your guess in `docs/guesses.md`, without telling him. Guesses are private: if the project's repository is public, keep the file in `3ixas/ekit-plans`, and with no private place to write, skip this. Once he has chosen, show him the guess and record the kind of choice, your guess and his. When 9 of the last 10 of one kind were right, ask to take that kind over. Never ask to take over anything that needs his yes: here, in the shared or project instructions, or in the skill that does the step. Deploying and changing production are examples.
