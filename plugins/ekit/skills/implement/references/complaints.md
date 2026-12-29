# Complaints

Use this when a delivery hit a real problem with its tools, instructions or setup, or when Elias asks. It isn't a routine step. Record what made the work harder than it should have been, so the same problem stops costing every later run. Elias gave standing permission on 2026-12-24 to file these as GitHub issues without asking each time. It covers his own repositories and work delivered through EKit. It doesn't cover fixing the problem, or anyone else's repository.

A local-only request files nothing: put any complaint in the report instead. A worker that hands its commit back to a coordinator reports its complaints there, and the coordinator files them.

## Find them

Look back over the run for what cost real time and will happen again: a flaky or slow test, a broken script, stale or missing docs, a setup step nobody wrote down, a workaround you repeated, an EKit rule that got in the way. A retry that passed still counts. Then ask which instructions or files you loaded and didn't need, and what would have led you to the useful ones sooner.

File at most two, the most costly first, counting comments and reopened issues. Filing none is normal, and needs no mention. Leave out:

- anything without both evidence from this run (a command, log or file) and a cost you can state;
- one-off outages, your own mistakes, and matters of taste;
- unfinished work and product bugs, which go in the report as usual.

## File them

1. **Pick the repository.** A problem in the project goes in the project's repository. A problem in an EKit skill or shared instruction goes in the private `3ixas/ekit-plans`.
2. **Search its issues first,** open and closed, with the `friction` label, by the thing that failed and not only by your wording.
   - **Open:** add a comment with this run's evidence, cost and any new reason to fix it. Don't open a second issue.
   - **Closed:** read why. If that reason still holds, leave it. If the problem came back, was only partly fixed, or your evidence contradicts the reason, reopen it with a comment that answers the reason it was closed.
3. **Otherwise open an issue** labelled `friction`, creating the label if it's missing. Title it with the problem, not the fix, and give:
   - **What happened,** with the evidence and a link to the PR;
   - **How to reproduce it;**
   - **What it cost,** in minutes, retries or reruns, marked as an estimate if it is one;
   - **Why it's worth fixing:** every reason you have, such as who else will hit it, how often, and what a fix would save;
   - **Possible cause,** only if you saw one, marked as a guess.
4. **Keep private details out.** Many of these repositories are public. Leave out secrets, personal details, and names or excerpts from other private projects.

Don't fix it now. In the delivery report, link each complaint in one line. If you can't file one, such as when the repository isn't attached to a cloud thread, put its full text in the report and say it wasn't filed.

A separate agent checks each complaint later, through `retro`'s complaint review, and may reject it. Make your case in the issue, because that agent sees nothing else of this run. Keep what you saw apart from what you think.
