create table members (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null unique,
  role text not null default 'member' check (role in ('member', 'staff')),
  credits_left integer not null default 0 check (credits_left >= 0)
);

create table sessions (
  token text primary key,
  member_id uuid not null references members,
  expires_at timestamptz not null
);

create table classes (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  starts_at timestamptz not null,
  places integer not null check (places > 0),
  cancelled_at timestamptz
);
create index classes_by_start on classes (starts_at, id);

create table bookings (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references classes,
  member_id uuid not null references members,
  booked_at timestamptz not null default now(),
  cancelled_at timestamptz
);
create unique index one_booking_each on bookings (class_id, member_id) where cancelled_at is null;
create index bookings_by_member on bookings (member_id);
