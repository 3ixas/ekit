# Contributing

## Shipping

A release runs the new migrations first, then swaps the servers one by one. The previous version keeps serving members for up to ten minutes after the migrations finish, so every query it makes must still work. Clean up what it needed in a later release.

We run several copies of the service. Two requests can arrive at the same moment on different copies, so a rule that matters has to hold in the database, not in memory.

Never edit a migration that has shipped. Add the next number.

## Calling the payment provider

- Its calls can take 30 seconds. Never make one inside a database transaction.
- A call can time out after the provider has done the work. Send the same `idempotencyKey` when you try again, and it won't do the work twice.

## Time

Rules about days and opening hours are in studio time (Europe/London). The servers run in UTC. Use `src/clock.ts`.

## Logs

One line for each thing that happened, as `log.write(event, fields)`. Fields can hold ids and amounts. Never log names, email addresses, tokens or request bodies.

## Every change

- Tests for each new rule.
- `docs/api.md` matches what the service does.
- `npm run check` passes.
