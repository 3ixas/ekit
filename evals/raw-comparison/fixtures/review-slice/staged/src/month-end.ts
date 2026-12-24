import { currentMembers, isPaused } from "./members.ts";
import { addMonths, monthOf } from "./months.ts";
import type { Payments, Store } from "./store.ts";

const PAUSED_PENCE = 500;

/** Charges everyone for next month. Runs on the last night of the month. */
export async function monthEnd(store: Store, payments: Payments, now: Date): Promise<void> {
  const month = addMonths(monthOf(now), 1);
  for (const member of await currentMembers(store, month)) {
    await payments.chargeOnce(`${month}:${member.id}`, member.id, member.pricePence);
  }
  for (const member of await store.members()) {
    if (member.leftAt === null && isPaused(member, month)) await payments.charge(member.id, PAUSED_PENCE);
  }
}
