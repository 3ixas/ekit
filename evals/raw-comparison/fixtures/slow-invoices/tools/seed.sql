INSERT INTO customers SELECT g, 'Customer ' || g FROM generate_series(1, 500) g;
INSERT INTO invoices
SELECT g, CASE WHEN g % 3 = 0 THEN 1 ELSE 2 + g % 40 END, 1 + g % 500, 'INV-' || g,
  CASE WHEN g % 11 = 0 THEN (ARRAY['open', 'Open', 'OPEN'])[1 + (g / 11) % 3] ELSE (ARRAY['paid', 'void', 'Paid'])[1 + g % 3] END,
  CASE WHEN g % 97 = 0 THEN NULL ELSE timestamptz '2026-01-01 00:00:00+00' + g * interval '613 seconds' END,
  100 + g % 90000
FROM generate_series(1, 60000) g;
ANALYZE;
