import type { Booking, Member, Outbox, Payments, Store } from "../src/store.ts";

export const person = (change: Partial<Member> = {}): Member => ({ id: "m1", name: "Asha", email: "asha@example.com", pricePence: 3200, owesPence: 0, leftAt: null, legacyRef: null, ...change });

export function fakeStore(members: Member[]): Store & { bookings: Booking[] } {
  const bookings: Booking[] = [];
  return {
    bookings,
    member: async (id) => members.find((member) => member.id === id) ?? null,
    members: async () => members,
    updateMember: async (id, change) => void Object.assign(members.find((member) => member.id === id) ?? {}, change),
    addBooking: async (booking) => void bookings.push(booking),
  };
}

export function fakePayments(): Payments & { charges: [string, number][] } {
  const charges: [string, number][] = [];
  const used = new Set<string>();
  const charge = async (id: string, pence: number) => void charges.push([id, pence]);
  return { charges, charge, chargeOnce: async (key, id, pence) => { if (!used.has(key)) { used.add(key); await charge(id, pence); } } };
}

export function fakeOutbox(): Outbox & { sent: string[] } {
  const sent: string[] = [];
  return { sent, add: async (to, text) => void sent.push(`${to}: ${text}`) };
}
