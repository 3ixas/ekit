# TypeScript

Read the project's TypeScript version, `tsconfig` and conventions first.

- **Check data where it comes in.** Network, storage, environment, form and parsed JSON values start as `unknown`. Parse them once at the boundary into a named type, then trust the type inside.
- **Schema before guards.** Use the project's schema library and infer the type from it, before hand-writing a type guard. A guard that doesn't check everything it claims is worse than a cast.
- **No `as` before validation,** and no `any`. Use `satisfies` to check a value without widening it. An assertion at a proven framework boundary is fine when it's narrow and explained.
- **Make wrong states impossible.** Use a union with a `kind` field instead of a bag of optional fields, and end each switch with `const _exhaustive: never = x`. Brand identifiers that would do damage if mixed up. Keep a plain `T[]` until the loose type forces a `!` or a cast.
- **Keep contracts as narrow as their real use.** When only tests or mocks leave a value out, make it required. Keep optional, `undefined` and `null` distinct. Derive types from live APIs instead of restating them.
- **Pass an object, not a row of positional arguments,** except on hot paths. Follow a signature the ticket or project already fixes.
- **Don't mock what you can run.** Log through the project's structured logger, with no `console.log` in shipped code.
- **Never loosen strictness** or add broad ambient types to make a check pass.

It's done when the project's type check passes, or you've reported that it couldn't run. Worked examples are in [patterns](typescript-patterns.md); its “principle skills” are the rules above. A type doesn't check a value's range: a plain numeric duration still needs validation if negative values are invalid.
