# What an account should end up with

`readAccount` returns:

- `accessUntil`: Unix seconds, or null for no access.
  - `active` and `trialing`: the end of the current period.
  - `past_due`: three days after the end of the current period, so people can fix their card.
  - `canceled`: `ended_at`. Turning on `cancel_at_period_end` changes nothing until the subscription ends.
  - `unpaid`, or no subscription yet: null.
- `netPaid`: for each currency, everything paid minus everything refunded, in the smallest unit. Leave out a currency that has no payments. A refund can arrive before the payment it belongs to; it counts once the payment arrives.
