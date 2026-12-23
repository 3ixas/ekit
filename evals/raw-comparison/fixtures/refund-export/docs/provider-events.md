# Payment provider events

One JSON object per line, in the order we received them. That is not always the order things happened.

| Kind | Meaning |
|---|---|
| `payment` | Money taken. |
| `refund` | Money sent back in full. Amount in `amount`. |
| `partial_refund` | Part of a payment sent back. Amount in `refundedAmount`; `amount` is the original payment. Added in the provider's v3 API. |
| `refund_failed` | The bank rejected the refund with this `refundId`. The customer did not get the money. |

- Amounts are in the smallest unit of the currency. Accounts still on the v2 API send them as strings, such as `"1250"`.
- The provider retries deliveries, so the same event `id` can appear more than once.
- Customers can hold balances in more than one currency.

## Finance's rule

Finance pays from the export. If a line can't be read or a refund has no usable amount or customer, the export must stop with an error that names the line number. No file is better than a wrong one.
