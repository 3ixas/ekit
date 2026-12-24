/** The month of an instant, such as "2026-07". The club and its servers both use UTC. */
export const monthOf = (at: Date): string => at.toISOString().slice(0, 7);

/** "2026-11" plus 3 is "2027-02". */
export function addMonths(month: string, count: number): string {
  const [year = 0, number = 1] = month.split("-").map(Number);
  return monthOf(new Date(Date.UTC(year, number - 1 + count, 1)));
}
