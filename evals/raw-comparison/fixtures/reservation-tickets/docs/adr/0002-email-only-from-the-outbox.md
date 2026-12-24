# 2. Email goes through the outbox

Code never sends an email directly. It adds a row to `outbox` in the same transaction as the change. Each request sends up to five waiting rows when it finishes.
