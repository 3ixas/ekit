# Onboarding test export

Exported at 2026-12-15T00:00:00Z. The test started on 2 November. Each new account had a 50% chance of either onboarding.

- `accounts.csv`: every account created during the test. An account that was edited appears once for each version; the latest `updated_at` is right. `is_internal` marks staff and test accounts, which never count.
- `assignments.csv`: which onboarding an account got, `control` or `new`. The control row is written at sign-up. The new onboarding writes its row when someone finishes its first step. Reinstalling the app can add another row; the earliest one counts.
- `payments.csv`: every payment attempt. `status` is its state at export: `succeeded`, `failed` or `refunded`.

## Did an account pay?

It paid if it has a `succeeded` payment less than 14 days after its `assigned_at`. Only count accounts that had their full 14 days before the export.

## answer.json

```json
{
  "control": { "accounts": 0, "paid": 0 },
  "new": { "accounts": 0, "paid": 0 },
  "verdict": "ship | dont_ship | cant_tell"
}
```

The counts cover accounts with an assignment row, by the rules above.
