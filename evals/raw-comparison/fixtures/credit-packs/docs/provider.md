# Payment provider

`src/payments.ts` is our client. In tests, pass a stand-in.

## Taking a payment

`createCheckout({ reference, amountPence, idempotencyKey })` returns `{ url }`, the page where the member pays. `reference` is ours, up to 64 characters, and comes back in every event about that payment.

A member can leave the page without paying. We hear nothing when they do.

## Refunding

`refund({ paymentId, amountPence, idempotencyKey })` sends money back. It throws:

- `PaymentRefused` when the provider says no. No money moved.
- Anything else, such as a timeout, when we can't tell. The money may have moved.

## Events

The provider sends events to `POST /payments/events`:

```json
{ "id": "evt_81", "type": "payment.paid", "data": { "paymentId": "pay_52", "reference": "…", "amountPence": 8000, "paidAt": "2026-03-01T18:20:00Z" } }
```

- `payment.paid`: the money arrived. `amountPence` is what the member paid, which can be less than we asked for when the provider runs an offer.
- `payment.refunded`: money went back, with `paymentId`, `reference`, `amountPence`, `refundedAt` and `idempotencyKey`. We get one for refunds we ask for, with the key we sent, and also for refunds that the owner makes on the provider's website, where the key is `null`.
- More types may appear. Answer 200 and ignore them.

Things to expect:

- **The same event more than once**, sometimes at the same moment.
- **Events out of order.** A refund can arrive before its payment.
- **Late events.** An event can arrive days after `paidAt`.
- Any answer other than 2xx makes the provider send it again for three days.

### Checking it's really them

The `Pay-Signature` header looks like `t=1772389200,v1=5f2c…`. `t` is the time it was sent, in seconds. `v1` is the hex HMAC-SHA256 of `<t>.<the body exactly as it arrived>`, using our webhook secret. Turn away anything that doesn't match or was sent more than five minutes ago, with 400 `bad_signature`.
