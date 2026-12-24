create table invoices (
  id text primary key,
  subtotal_pence integer not null,
  discount_percent numeric(5, 2),
  discount_pence integer
);
-- An invoice has a percentage or an amount, never both.
