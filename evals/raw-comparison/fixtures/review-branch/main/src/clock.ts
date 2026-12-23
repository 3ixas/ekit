export const MINUTE = 60_000;
export const HOUR = 60 * MINUTE;
export const DAY = 24 * HOUR;

const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/London", dateStyle: "short", timeStyle: "medium", hourCycle: "h23" });

/** Library time for an instant, such as { date: "2026-06-05", time: "18:00:00" }. */
export function libraryTime(instant: number): { date: string; time: string } {
  const [date = "", time = ""] = parts.format(instant).split(", ");
  return { date, time };
}

/** The instant when a library clock shows this date and time. */
export function fromLibraryTime(date: string, time: string): number {
  const asUtc = Date.parse(`${date}T${time}Z`);
  const shown = libraryTime(asUtc);
  return asUtc - (Date.parse(`${shown.date}T${shown.time}Z`) - asUtc);
}
