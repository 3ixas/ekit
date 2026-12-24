import { addMonths, monthOf } from "./months.ts";
import type { Outbox, Session, Store } from "./store.ts";

export type PauseResult = "paused" | "not_allowed" | "not_a_member" | "in_debt" | "already_paused" | "bad_length";

export async function pauseMembership(store: Store, outbox: Outbox, session: Session, memberId: string, months: number, now: Date): Promise<PauseResult> {
  if (memberId !== session.memberId && !session.role) return "not_allowed";
  if (months > 3) return "bad_length";
  const member = await store.member(memberId);
  if (!member || member.leftAt !== null) return "not_a_member";
  if (member.owesPence > 0) return "in_debt";
  if (member.pausedUntil && member.pausedUntil >= monthOf(now)) return "already_paused";
  const pausedFrom = addMonths(monthOf(now), 1);
  const pausedUntil = addMonths(pausedFrom, months - 1);
  await store.updateMember(memberId, { pausedFrom, pausedUntil });
  await outbox.add(member.email, `Your membership is paused. You start paying in full again in ${pausedUntil}.`);
  return "paused";
}

/** Pauses several members, such as a whole family. */
export async function pauseMany(store: Store, outbox: Outbox, session: Session, memberIds: string[], months: number, now: Date): Promise<PauseResult[]> {
  const results: PauseResult[] = [];
  for (const id of memberIds) results.push(await pauseMembership(store, outbox, session, id, months, now));
  return results;
}
