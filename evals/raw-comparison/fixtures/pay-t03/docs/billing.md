# How billing works

We sell to people in the UK, on our own website. Everyone here signed up on or after 1 January 2027, so the UK's new subscription rules cover them all.

- **Monthly:** £8, charged on the day someone signs up and on the same date each month.
- **Yearly:** £72, after a free 14-day trial. The first charge is on the day the trial ends, and then once a year.

`chargesFor` lists what we take and when. `noticesFor` lists the emails, apart from receipts:

| Kind | Yearly | Monthly |
|---|---|---|
| `reminder` | 7 days before the trial ends. Then 30 and 7 days before each renewal | 7 days before every sixth renewal |
| `cooling-off` | The day the trial turns into a paid year, and the day of each renewal. It has its own email | None |

Each reminder gives the next charge, the one before it if there was one, and how to stop.

`signUpText` is what people read beside the button. Nothing there is behind a link.
