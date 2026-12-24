# Overdue invoices page

`query.sql` fills the overdue page: the 50 invoices with the latest due dates that are still open and due on or before a given UTC day. `$1` is the account id, `$2` is the day.

- `migrations/` runs in file order against production, one file at a time, with no wrapping transaction.
- The app writes to `invoices` all day. A migration must not block those writes.
- App servers connect with different session time zones.
- `npm run explain` builds a local copy with sample data, applies every migration, and prints the plan.
