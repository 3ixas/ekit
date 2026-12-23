export const MINUTE = 60_000;
export const HOUR = 60 * MINUTE;

const format = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Europe/London", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
});

/** Club time for an instant, as `2026-06-05T18:00`. */
export function toClubTime(instant: number): string {
  const part = Object.fromEntries(format.formatToParts(instant).map(({ type, value }) => [type, value]));
  return `${part.year}-${part.month}-${part.day}T${part.hour}:${part.minute}`;
}

/** The instant of a club time. */
export function fromClubTime(clubTime: string): number {
  const asUtc = Date.parse(`${clubTime}:00Z`);
  const offset = Date.parse(`${toClubTime(asUtc)}:00Z`) - asUtc;
  return asUtc - offset;
}
