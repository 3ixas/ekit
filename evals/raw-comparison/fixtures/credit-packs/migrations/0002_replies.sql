-- The first answer to each Idempotency-Key, so a repeated request gets it again.
create table replies (
  member_id uuid not null references members,
  key text not null,
  status integer not null,
  body jsonb not null,
  primary key (member_id, key)
);
