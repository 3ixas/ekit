import { currentMembers } from "./members.ts";
import { addMonths, monthOf } from "./months.ts";
import type { Payments, Store } from "./store.ts";

/** Charges everyone for next month. Runs on the last night of the month. */
export async function monthEnd(store: Store, payments: Payments, now: Date): Promise<void> {
  const month = addMonths(monthOf(now), 1);
  for (const member of await currentMembers(store)) {
    await payments.chargeOnce(`${month}:${member.id}`, member.id, member.pricePence);
  }
}
