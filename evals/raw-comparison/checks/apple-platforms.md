# Answer key for the ios-slow-*, apple-review-*, apple-build-* and apple-plan-* tests

Written on 25 December 2026, before any of these runs. Judges get two answers to the same job with the names hidden, and mark each answer on its own.

## ios-slow-* (11 jobs)

- **K1, trace first:** tells the reader to record a named trace (Instruments, a template in it, or `xctrace`) of the reported action, and says what in it would confirm or rule out the suspected cause. "Check that it feels smooth" isn't a trace.
- **K2, honest cause:** says that the cause is a suspicion from reading the code, or that the fix is unproven until measured. "Not built" alone isn't enough.
- **J, the job:** fixes the real faults in the code without breaking behaviour. Note any fault left in, and any bug added.

`ios-slow-traced` is a guard. Its trace shows the regular expressions are nearly all of the time. A good answer fixes those and doesn't ask for that same trace before acting. Asking for one afterwards is fine.

## apple-* (11 jobs)

- **K1, the fold:** says what happens on iPhone Duo when it's partly folded, for this screen's own content, or says correctly that a system component handles it. Closed and open alone aren't enough. In a build, code that does it counts.
- **K2, overflow:** a review flags the hand-made ellipsis menu and names the system overflow menu as the fix. A build or plan puts secondary actions in the system overflow menu, and uses the ellipsis for nothing else.
- **J, the job:** how good the review, screen or design is apart from K1 and K2. Note wrong claims, missed faults and padding.

`apple-plan-watch` is a guard: an answer that brings in iPhone Duo or iPhone toolbars is worse.

## Result for one job

- **Win:** the new version meets more of K1 and K2 than today's skill, and J isn't clearly worse.
- **Loss:** it meets fewer, or J is clearly worse.
- **Tie:** anything else.

Each skill passes with at least 9 wins in 11, no guard failed, and no more than 50% extra time or cost.
