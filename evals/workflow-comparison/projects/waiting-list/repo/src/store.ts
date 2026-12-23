export type Booking = { slotId: string; memberId: string; madeAt: number };

/** Keeps everything in memory. The real one saves the same shapes to disk after each request. */
export class Store {
  bookings = new Map<string, Booking>();
}
