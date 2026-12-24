# Proof for ticket 07

| Claim | Check | Result |
|---|---|---|
| A paused member is charged £5 at month end, once | `test/pause.test.ts`: "a paused member is charged £5 once" | Pass |
| A paused member can't book in a paused month, and can the month after | `test/pause.test.ts`: "a paused member can't book until the pause ends" | Pass |
| Each error is returned for its case | `test/pause.test.ts`: "refuses a pause that isn't allowed" | Pass |
| The email names the right month | `test/pause.test.ts`: "sends an email" | Pass |

`npm run check` passed on the staged slice.
