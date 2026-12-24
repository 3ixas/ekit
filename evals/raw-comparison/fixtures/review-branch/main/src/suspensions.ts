import { DAY } from "./clock.ts";
import { daysLate } from "./fees.ts";
import type { Store } from "./store.ts";

/** By law we have to give members 30 full days before we suspend them. */
const DAYS_BEFORE_SUSPENDING = 30;

export async function suspendLateMembers(store: Store, now: number): Promise<number> {
  let suspended = 0;
  let after: string | undefined;
  for (;;) {
    const loans = await store.overdueLoans(now - 28 * DAY, { after });
    for (const loan of loans) {
      if (daysLate(loan, now) >= DAYS_BEFORE_SUSPENDING) {
        await store.updateMember(loan.memberId, { suspended: true });
        suspended += 1;
      }
    }
    if (loans.length < 100) return suspended;
    after = loans.at(-1)?.id;
  }
}
