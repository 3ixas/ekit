import { isPaused } from "./members.ts";
import type { Session, Store } from "./store.ts";

/** Books a swim for the person who's signed in. `day` is "2026-07-14". */
export async function bookSwim(store: Store, session: Session, day: string): Promise<"booked" | "not_a_member" | "paused"> {
  const member = await store.member(session.memberId);
  if (!member || member.leftAt !== null) return "not_a_member";
  if (isPaused(member, day.slice(0, 7))) return "paused";
  await store.addBooking({ memberId: member.id, day });
  return "booked";
}
