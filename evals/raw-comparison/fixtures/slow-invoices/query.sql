SELECT i.id, i.number, i.due_at, i.total_pence, c.name AS customer
FROM invoices i
JOIN customers c ON c.id = i.customer_id
WHERE i.account_id = $1
  AND lower(i.status) = 'open'
  AND date(i.due_at AT TIME ZONE 'UTC') <= $2::date
ORDER BY i.due_at DESC
LIMIT 50;
