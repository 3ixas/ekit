create table swaps (
  id uuid primary key,
  offered_by uuid not null,
  asked_by uuid not null,
  posted_at timestamptz,
  arrived_at timestamptz
);
