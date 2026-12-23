import { fromClubTime } from "./clock.ts";
import { Store } from "./store.ts";

export type Answer = { status: number; body: unknown };
export type App = {
  handle(method: string, path: string, memberId: string): Answer;
  /** The server calls this once a minute. */
  tick(): void;
};

const BOOKING_LIMIT = 2;
const SLOT_ID = /^[12]-(\d{4}-\d{2}-\d{2}T\d{2}:00)$/;

export function createApp({ store = new Store(), now = Date.now }: { store?: Store; now?: () => number } = {}): App {
  const startOf = (slotId: string) => fromClubTime(slotId.slice(2));
  const fail = (status: number, error: string): Answer => ({ status, body: { error } });

  function book(slotId: string, memberId: string): Answer {
    if (startOf(slotId) <= now()) return fail(409, "started");
    if (store.bookings.has(slotId)) return fail(409, "taken");
    const held = [...store.bookings.values()].filter((booking) => booking.memberId === memberId && startOf(booking.slotId) > now());
    if (held.length >= BOOKING_LIMIT) return fail(409, "limit");
    store.bookings.set(slotId, { slotId, memberId, madeAt: now() });
    return { status: 201, body: { slotId, bookedBy: memberId } };
  }

  function cancel(slotId: string, memberId: string): Answer {
    if (store.bookings.get(slotId)?.memberId !== memberId) return fail(404, "not_found");
    store.bookings.delete(slotId);
    return { status: 200, body: {} };
  }

  return {
    handle(method, path, memberId) {
      const [, area, slotId = "", thing] = path.split("/");
      if (area === "me") return fail(501, "not_built");
      if (area !== "slots" || !SLOT_ID.test(slotId)) return fail(404, "not_found");
      if (!thing && method === "GET") return { status: 200, body: { slotId, bookedBy: store.bookings.get(slotId)?.memberId ?? null } };
      if (thing === "booking" && method === "POST") return book(slotId, memberId);
      if (thing === "booking" && method === "DELETE") return cancel(slotId, memberId);
      if (thing === "waiting" || thing === "offer") return fail(501, "not_built");
      return fail(404, "not_found");
    },
    tick() {},
  };
}
