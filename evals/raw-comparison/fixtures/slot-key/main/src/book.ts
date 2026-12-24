import { slotKey } from "./slot-key.ts";
import type { Booking } from "./store.ts";

export function book(bookings: Map<string, Booking>, room: string, start: Date, band: string, code: string): "booked" | "taken" {
  const slot = slotKey(room, start);
  if (bookings.has(slot)) return "taken";
  bookings.set(slot, { slot, band, code });
  return "booked";
}
