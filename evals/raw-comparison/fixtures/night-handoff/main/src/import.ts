import type { Reminder } from "./reminders.ts";

/** Turns the treasurer's spreadsheet into reminders. Runs whenever she uploads it, so the same plot can come in twice. */
export function fromSheet(rows: { plot: string; email: string; due: string }[], firstId: number): Reminder[] {
  return rows.map((row, index) => ({ id: firstId + index, ...row, sentAt: null }));
}
