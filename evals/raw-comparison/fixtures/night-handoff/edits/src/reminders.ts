export type Reminder = { id: number; plot: string; email: string; due: string; sentAt: string | null };

/** The reminders to send today: due within a week, not sent yet, and one for each plot and due date. */
export function toSend(reminders: Reminder[], today: string): Reminder[] {
  const limit = new Date(today);
  limit.setUTCDate(limit.getUTCDate() + 7);
  const due = reminders.filter((one) => one.sentAt === null && one.due >= today && one.due <= limit.toISOString().slice(0, 10));
  const newest = new Map<string, Reminder>();
  for (const one of due) if ((newest.get(one.plot)?.id ?? 0) < one.id) newest.set(one.plot, one);
  return [...newest.values()];
}
