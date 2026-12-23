import { randomUUID } from "node:crypto";
import { DAY } from "./clock.ts";
import type { Email, Hold, Log, Store } from "./store.ts";

export const MOST_HOLDS = 5;

export type Refusal = "not_on_loan" | "already_held" | "line_is_full" | "no_such_hold";

export async function placeHold(store: Store, bookId: string, memberId: string, now: number): Promise<Hold | Refusal> {
  if ((await store.openLoan(bookId)) == null) return "not_on_loan";
  const line = await store.holds(bookId);
  if (line.some((hold) => hold.memberId === memberId)) return "already_held";
  if (line.length >= MOST_HOLDS) return "line_is_full";
  const hold: Hold = { id: randomUUID(), bookId, memberId, placedAt: now, readyUntil: null };
  await store.addHold(hold);
  return hold;
}

/** The member id comes from the signed-in session. */
export async function cancelHold(store: Store, holdId: string, memberId: string, email: Email, log: Log, now: number): Promise<"cancelled" | Refusal> {
  const hold = await store.hold(holdId);
  if (hold == null) return "no_such_hold";
  await store.removeHold(holdId);
  await log.note(`${memberId} cancelled hold ${holdId}`).catch(() => {});
  if (hold.readyUntil != null) await offerToNext(store, hold.bookId, email, log, now);
  return "cancelled";
}

/** Called when a loan is returned. */
export async function bookReturned(store: Store, loanId: string, email: Email, log: Log, now: number): Promise<void> {
  const loan = await store.loan(loanId);
  if (loan == null || loan.returnedAt != null) return;
  await store.updateLoan(loanId, { returnedAt: now });
  await offerToNext(store, loan.bookId, email, log, now);
}

/** Keeps the book for the first member in line who isn't suspended. */
export async function offerToNext(store: Store, bookId: string, email: Email, log: Log, now: number): Promise<void> {
  for (const hold of await store.holds(bookId)) {
    const member = await store.member(hold.memberId);
    if (member == null || member.suspended) continue;
    const readyUntil = collectBy(now);
    await store.updateHold(hold.id, { readyUntil });
    await email.send(member.email, "Your book is ready", `Hi ${member.name}, please collect your book by ${describe(readyUntil)}.`);
    await log.note(`hold ${hold.id} is ready`).catch(() => {});
    return;
  }
}

/** 18:00, three days from now. */
function collectBy(now: number): number {
  return new Date(now + 3 * DAY).setHours(18, 0, 0, 0);
}

function describe(instant: number): string {
  return new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/London", weekday: "long", hour: "2-digit", minute: "2-digit" }).format(instant);
}

/** Runs every night: books that weren't collected go to the next member in line. */
export async function passOnUncollected(store: Store, email: Email, log: Log, now: number): Promise<number> {
  const expired = await store.expiredHolds(now);
  for (const hold of expired) {
    await offerToNext(store, hold.bookId, email, log, now);
    await store.removeHold(hold.id);
  }
  return expired.length;
}
