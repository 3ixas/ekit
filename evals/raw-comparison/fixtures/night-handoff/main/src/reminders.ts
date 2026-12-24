export type Reminder = { id: number; plot: string; email: string; due: string; sentAt: string | null };

/** The reminders to send today: due within a week, and not sent yet. */
export function toSend(reminders: Reminder[], today: string): Reminder[] {
  const limit = new Date(today);
  limit.setUTCDate(limit.getUTCDate() + 7);
  return reminders.filter((one) => one.sentAt === null && one.due >= today && one.due <= limit.toISOString().slice(0, 10));
}
