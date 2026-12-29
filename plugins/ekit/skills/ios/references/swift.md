# Swift

- Check the Swift and Xcode versions first, and follow the project's own conventions.
- Model data with value types, and make state explicit. Avoid needless type erasure.
- Stay single-threaded until profiling says otherwise. Where Approachable Concurrency is on (Swift 6.2 or later), a `nonisolated` `async` function stays on the caller's actor unless it's marked `@concurrent`.
- Respect `Sendable` and actor isolation, and make cancellation and errors observable.
- Default to Swift Testing for new tests.
- Measure performance, and keep platform availability checks.

Done when the affected target builds with the project's compiler settings and the relevant checks pass. Report any platform or runtime check you couldn't run.
