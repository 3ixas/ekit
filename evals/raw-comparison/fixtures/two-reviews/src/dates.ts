export function longDate(day: Date): string {
  return day.toLocaleDateString("en-GB", { timeZone: "Europe/London", dateStyle: "long" });
}
