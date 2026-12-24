import type { Booking } from "./store.ts";

const clock = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit" });

/** The printed list on the front desk, in order of room and time. */
export function daySheet(bookings: Iterable<Booking>): string[] {
  return [...bookings]
    .sort((a, b) => a.slot.localeCompare(b.slot))
    .map(({ slot, band }) => {
      const [room, start] = slot.split("|");
      return `${room} ${clock.format(new Date(start!))} ${band}`;
    });
}
