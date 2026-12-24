import { readFileSync, writeFileSync } from "node:fs";

export type Booking = { slot: string; band: string; code: string };

const FILE = new URL("../data/bookings.json", import.meta.url);

export function loadBookings(): Map<string, Booking> {
  const saved = JSON.parse(readFileSync(FILE, "utf8")) as Booking[];
  return new Map(saved.map((booking) => [booking.slot, booking]));
}

export function saveBookings(bookings: Map<string, Booking>): void {
  writeFileSync(FILE, `${JSON.stringify([...bookings.values()], null, 2)}\n`);
}
