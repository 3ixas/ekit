CREATE TABLE customers (
  id bigint PRIMARY KEY,
  name text NOT NULL
);

CREATE TABLE invoices (
  id bigint PRIMARY KEY,
  account_id bigint NOT NULL,
  customer_id bigint NOT NULL REFERENCES customers (id),
  number text NOT NULL,
  -- Older imports wrote 'Open' and 'OPEN'; the app writes 'open'.
  status text NOT NULL,
  due_at timestamptz,
  total_pence bigint NOT NULL
);

CREATE INDEX invoices_customer_id_idx ON invoices (customer_id);
