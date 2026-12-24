import { hasRoom, isOpen, type PotteryClass } from "./classes.ts";

export type Entry = { memberId: string; email: string; joinedAt: number; offeredAt: number | null };
export type Mailer = { send(to: string, subject: string): Promise<void> };
export type Store = { waiting(classId: string): Promise<Entry[]>; save(classId: string, entries: Entry[]): Promise<void> };

const OFFER_LASTS = 24 * 60 * 60 * 1000;

export const offerEnds = (offeredAt: number, item: PotteryClass) => Math.min(offeredAt + OFFER_LASTS, item.startsAt);

export async function join(store: Store, item: PotteryClass, member: { id: string; email: string }, now: number) {
  if (!isOpen(item, now)) return "closed";
  if (hasRoom(item)) return "has room";
  const entries = await store.waiting(item.id);
  await store.save(item.id, [...entries, { memberId: member.id, email: member.email, joinedAt: now, offeredAt: null }]);
  return "joined";
}

/** Offer a free place to whoever has waited longest. */
export async function offerNext(store: Store, mailer: Mailer, item: PotteryClass, now: number) {
  if (!isOpen(item, now) || !hasRoom(item)) return null;
  const entries = await store.waiting(item.id);
  const live = entries.filter((entry) => entry.offeredAt === null || now <= offerEnds(entry.offeredAt, item));
  if (live.some((entry) => entry.offeredAt !== null)) return null;
  const next = live.toSorted((a, b) => a.joinedAt - b.joinedAt)[0];
  if (!next) return null;
  await mailer.send(next.email, "A place is free");
  await store.save(item.id, live.map((entry) => (entry === next ? { ...entry, offeredAt: now } : entry)));
  return next.memberId;
}

export async function claim(store: Store, item: PotteryClass, memberId: string, now: number) {
  const entries = await store.waiting(item.id);
  const entry = entries.find((one) => one.memberId === memberId);
  if (!entry?.offeredAt || now > offerEnds(entry.offeredAt, item)) return "no offer";
  if (!hasRoom(item)) return "full";
  item.places.push({ memberId, bookedAt: now });
  await store.save(item.id, entries.filter((one) => one !== entry));
  return "booked";
}
