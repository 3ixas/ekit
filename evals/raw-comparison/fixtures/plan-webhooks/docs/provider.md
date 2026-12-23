# What the provider sends

Every event is a POST with a JSON body:

`{ "id": "evt_1", "type": "invoice.paid", "created": 1766480000, "data": { ... } }`

## Signatures

The `Provider-Signature` header looks like `t=1766480000,v1=5f2c...`. `v1` is the hex HMAC-SHA256 of `<t>.<raw body>`, keyed with the endpoint's secret. While a secret is being rotated, the header carries one `v1` for each live secret, in no fixed order, and the endpoint may still know only one of them. Reject an event whose `t` is more than five minutes from the current time in either direction.

## Delivery

- Any answer outside 200 to 299 is retried for three days. Answer 400 to an event you can't trust or read, and 500 when the failure is on your side.
- Events can arrive more than once, in any order, and at the same time as each other.
- Support staff can send an event again by hand. It arrives with a new `id`, and `resend_of` holds the original event's `id`.
- New event types are added without notice. Accept the ones you don't know.

## Events

| Type | `data` |
|---|---|
| `invoice.paid` | `invoice`, `account`, `currency`, `amount` |
| `invoice.refunded` | `invoice`, `account`, `currency`, `amount_refunded`: everything refunded on this invoice so far, not only this time |
| `subscription.updated` | `account`, `revision`, `status`, `current_period_end`, `cancel_at_period_end`, `ended_at` |

Amounts are whole numbers in the currency's smallest unit. `revision` goes up by one with each change to a subscription. Times are Unix seconds. `ended_at` is null until the subscription ends.
