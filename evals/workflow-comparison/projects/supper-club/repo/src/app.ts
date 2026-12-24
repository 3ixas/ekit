import { randomUUID } from "node:crypto";
import type { Store } from "./store.ts";

export interface Services {
  email: { send(to: string, subject: string, body: string): void };
  /** Takes a card payment into the club's account. */
  payments: { charge(member: string, pence: number): { id: string } | null };
}
export interface Reply { status: number; body: unknown }
const fail = (status: number, error: string): Reply => ({ status, body: { error } });

export function createApp({ store, services, now }: { store: Store; services: Services; now: () => number }) {
  return {
    handle(method: string, path: string, session: string, body: Record<string, unknown> = {}): Reply {
      const member = store.members.get(store.sessions.get(session) ?? "");
      if (!member) return fail(401, "sign_in");
      const [, area, id, thing] = path.split("/");
      if (method === "GET" && path === "/dinners") {
        return { status: 200, body: [...store.dinners.values()].filter((one) => one.at > now()).sort((a, b) => a.at - b.at) };
      }
      if (method === "GET" && path === "/members") return { status: 200, body: [...store.members.values()].map(({ id, name }) => ({ id, name })) };
      if (method === "POST" && path === "/dinners") {
        if (!member.organiser) return fail(403, "organisers_only");
        const added = randomUUID();
        store.dinners.set(added, { id: added, at: Number(body.at), menu: String(body.menu), seats: Number(body.seats), pencePerSeat: Number(body.pencePerSeat) });
        return { status: 201, body: { id: added } };
      }
      const dinner = store.dinners.get(id ?? "");
      if (method === "POST" && area === "dinners" && thing === "bookings" && dinner) {
        const seats = body.guest ? 2 : 1;
        const taken = [...store.bookings.values()].filter((one) => one.dinner === dinner.id).reduce((sum, one) => sum + one.seats, 0);
        if (taken + seats > dinner.seats) return fail(409, "full");
        const payment = services.payments.charge(member.id, seats * dinner.pencePerSeat);
        if (!payment) return fail(402, "payment_failed");
        const booking = randomUUID();
        store.bookings.set(booking, { id: booking, dinner: dinner.id, member: member.id, seats, payment: payment.id });
        services.email.send(member.email, "You're booked", `See you at the hall for ${dinner.menu}.`);
        return { status: 201, body: { id: booking } };
      }
      return fail(404, "not_found");
    },
  };
}
