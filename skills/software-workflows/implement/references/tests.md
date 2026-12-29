# Tests

- **Say where you'll test.** Before writing a test, name the public boundary it goes through, what it can catch there and what it can't. A boundary settled in the spec or ticket is already agreed. Otherwise pick the highest existing one, say which and why, and carry on. Ask only when the choice would change a public interface or the agreed scope.
- **Test behaviour, not the inside.** If a refactor breaks a test and nothing a caller sees has changed, the test was wrong. Use the project's own words from `GLOSSARY.md` or an older `CONTEXT.md`, and respect its ADRs.
- **A test must be able to fail.** Take the expected value from somewhere independent, such as the spec, a worked example or a known-good literal, never by recomputing it the way the code does.
- **Don't let a mock drift.** Take its behaviour from a recorded response, the dependency's docs or types, or a contract test. Mock only what you can't run.
- **Red before green, one slice at a time.** One test, then just enough code to pass it, then the next. Check that it failed for the reason you expected: a setup or import error isn't a reproduction. Writing every test first tests an imagined design.
- **Refactoring waits** until the tests pass; judging the structure belongs to review.

Read these only when you need them: [examples of good and bad tests](source-companions/tests.md), [when and how to mock](source-companions/mocking.md), [deep modules and where a boundary belongs](source-methods/matt-codebase-design.md) when the interface itself is in question, and [property-based testing](source-methods/source-3-skill.md) when the code has an inverse, an invariant or an oracle.
