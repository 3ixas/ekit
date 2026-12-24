import { feeFor } from "./fees.ts";
import type { Email, Log, Store } from "./store.ts";

/** Runs every night. Emails each member once about each late loan. */
export async function sendReminders(store: Store, email: Email, log: Log, now: number): Promise<{ sent: number; failed: number }> {
  const result = { sent: 0, failed: 0 };
  const late = (await store.overdueLoans(now)).filter((loan) => loan.remindedAt == null);
  for (const loan of late) {
    const member = await store.member(loan.memberId);
    if (member == null) continue;
    await store.updateLoan(loan.id, { remindedAt: now });
    try {
      await email.send(member.email, "Your book is late", `Hi ${member.name}, your book is late. The fee so far is ${pounds(feeFor(loan, now))}.`);
      result.sent += 1;
    } catch (error) {
      result.failed += 1;
      await log.note(`reminder for loan ${loan.id} failed: ${String(error)}`).catch(() => {});
    }
  }
  return result;
}

function pounds(pence: number): string {
  return `£${(pence / 100).toFixed(2)}`;
}
