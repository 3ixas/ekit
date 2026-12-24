import { toSend, type Reminder } from "./reminders.ts";

export async function sendAll(reminders: Reminder[], today: string, send: (to: string, plot: string) => Promise<void>) {
  for (const one of toSend(reminders, today)) {
    await send(one.email, one.plot);
    one.sentAt = new Date().toISOString();
  }
}
