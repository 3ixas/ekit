# Fix a bug

`debug` holds the method for steps 1 to 4.

1. **See it fail.** Reproduce it, or measure it when it's slow. If you can't, say what evidence is missing.
2. **Find the cause** by testing the likeliest explanations, not by patching.
3. **Fix the cause,** no wider, loading `implement` before the first edit. If the right behaviour is a choice, **stop and ask.**
4. **Prove it.** The same steps now pass, nearby cases too, and a test keeps it fixed (`tdd`).
5. **Finish** `implement`'s review and delivery. If it reached real users, say what would have caught it sooner.
