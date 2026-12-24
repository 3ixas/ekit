const ZONE = "Europe/London";
const dayFormat = new Intl.DateTimeFormat("en-CA", { timeZone: ZONE, year: "numeric", month: "2-digit", day: "2-digit" });

/** A date with no time, as YYYY-MM-DD. */
export type Day = string;

/** The date in the studio at this moment. */
export function studioDay(at: Date): Day {
  return dayFormat.format(at);
}

export function addDays(day: Day, days: number): Day {
  const date = new Date(`${day}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}
