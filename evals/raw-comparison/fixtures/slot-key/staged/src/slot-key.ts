/** One room at one start time. Slots start on the minute, so the seconds were only noise. */
export function slotKey(room: string, start: Date): string {
  return `${room}|${start.toISOString().slice(0, 16)}`;
}
