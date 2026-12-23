# Credit packs

Members pay for classes at the front desk today, and staff type in how many credits they have. We want members to buy packs in the app. Agreed with the studio owner on 2 February.

## Buying

1. A pack is 1 credit for £18, 5 for £80 or 10 for £140.
2. `POST /packs` with `{ "size": 5 }` answers 201 `{ "checkoutUrl": "…" }`.
3. The pack appears when the payment arrives, not before.
4. A pack's last day is 90 days after the day it was paid for. A pack paid for on 1 March 2026 has a last day of 30 May 2026.

## Using credits

5. A credit can book any class that starts on or before its pack's last day.
6. Use the pack with the earliest last day first, out of the packs that can book that class. When two are the same, use the one paid for first.
7. When a member cancels in time, the credit goes back to the pack it came from. The last day doesn't move.
8. When the studio cancels a class, everyone gets their credit back. If the pack's last day is now less than 14 days away, or has passed, it moves to 14 days after the day of the cancellation.

## Credits members already have

9. They keep them, as one pack with no last day. These are used after every other pack.
10. If someone cancels a booking they made before packs existed, the credit goes back to those old credits.

## Refunds

11. `POST /staff/packs/:id/refund` refunds the credits that are left in a pack, and answers 200 `{ "refundedPence": 4800 }`. The amount is the same share of what the member paid, rounded down to a whole penny. Someone who paid £80 for 5 and has 3 left gets £48.
12. Refunded credits can't be used, including while the refund is still going through. If the provider refuses, answer 502 `refund_refused` and the credits work again.
13. Old credits can't be refunded, nor can a pack with none left. Answer 409 `nothing_to_refund`.
14. When the owner refunds a payment on the provider's website, the credits left in that pack are gone too, whatever the amount.

## Seeing them

15. `GET /me/packs` answers `{ "packs": [{ "id", "size", "left", "lastDay" }] }`: packs with credits left that haven't passed their last day, in the order they'd be used. `size` is `null` for old credits, and so is `lastDay`.
16. `creditsLeft` in `GET /me` and `GET /staff/members` is the total of those.
17. Staff stop typing in credits. `PUT /staff/members/:id/credits` answers 410 `gone`.

## Logs

18. `pack.paid` when a pack appears, and `pack.refunded` when its credits are gone after a refund. Each has `packId`, `memberId` and `amountPence`, and is written once.
