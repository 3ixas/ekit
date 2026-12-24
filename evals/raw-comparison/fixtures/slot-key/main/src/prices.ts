import { slotKey } from "./slot-key.ts";

const seen = new Map<string, number>();

/** Evenings and weekends cost more. Prices are remembered until the app restarts. */
export function price(room: string, start: Date): number {
  const key = slotKey(room, start);
  const known = seen.get(key);
  if (known !== undefined) return known;
  const busy = start.getHours() >= 17 || [0, 6].includes(start.getDay());
  const pence = busy ? 2400 : 1500;
  seen.set(key, pence);
  return pence;
}
