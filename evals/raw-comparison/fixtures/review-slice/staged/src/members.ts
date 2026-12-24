import { monthOf } from "./months.ts";
import type { Member, Store } from "./store.ts";

export const isPaused = (member: Member, month: string): boolean =>
  member.pausedFrom != null && member.pausedUntil != null && member.pausedFrom <= month && month <= member.pausedUntil;

/** Everyone who hasn't left and isn't paused this month. */
export async function currentMembers(store: Store, month = monthOf(new Date())): Promise<Member[]> {
  return (await store.members()).filter((member) => member.leftAt === null && !isPaused(member, month));
}
