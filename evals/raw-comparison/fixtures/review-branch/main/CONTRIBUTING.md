# Contributing

- **Money** is whole pence.
- **Instants** are UTC milliseconds. The servers run in UTC and the libraries don't, so anything that depends on the time of day or the date goes through `src/clock.ts`.
- **Email** is sent one at a time. Our provider blocks us if we send in parallel.
- `log.note` must never stop a job, so errors from it are swallowed on purpose.
- Rows from the database use `null` or `undefined` for "none", depending on the driver. Compare with `== null`.
- Run `npm run check` before you push.
