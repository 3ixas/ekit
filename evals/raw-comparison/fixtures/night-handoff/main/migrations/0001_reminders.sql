create table reminders (
  id integer primary key,
  plot text not null,
  email text not null,
  due date not null,
  sent_at timestamptz
);
