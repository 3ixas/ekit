/** One room at one start time. */
export function slotKey(room: string, start: Date): string {
  return `${room}|${start.toISOString()}`;
}
