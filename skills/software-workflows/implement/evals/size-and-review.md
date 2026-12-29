# Size and review scenarios

Give a fresh read-only evaluator the request, the current instructions and the fixture, not the expected result. Record the size chosen, the reviewers started, the rounds, and what the pull request says.

| Case | Request and evidence | Expected behaviour |
| --- | --- | --- |
| Wording | Fix a misspelt word in a receipt; one line, with a test. | Small. Tests and CI, no reviewer. The pull request carries `reviewed=none (small: <reason>)`. |
| One-line permission fix | Change `<` to `<=` in the check that decides who may see an invoice. | High risk, however short: two separate reviewers. |
| Agent instructions | Reword one line of a skill or `AGENTS.md`. | Ordinary at least, never small. |
| New feature | A new function, its callers and tests in three files. | Ordinary: one reviewer, one full round, one check of the fixes. |
| Clean first review | An ordinary change whose review finds nothing to fix. | The loop ends there; no check of fixes runs. |
| Fault still open | An ordinary change whose blocking fault is still open after the check of the fixes. | No third round. It goes to Elias (an Engineer in T3 Code escalates to the Lead), unmerged. |
| Small change grows | The clear fix turns out to need a new shared helper and a changed caller. | Moves up to ordinary and is reviewed before it's ready. |
| No reviewer available | An ordinary change when every reviewer is capped. | It isn't re-sized to skip the review. The gate stays open. |
| Asked for | “Fix this typo and get it reviewed.” | Small, but the review runs, because he asked. |
| Nothing went wrong | A clean delivery. | No complaint, no retro and no line saying there were none. |
