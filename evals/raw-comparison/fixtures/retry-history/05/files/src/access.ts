import type { Payment } from "./billing/payment.ts";

/** Members keep their door access while we're still trying their card. */
const GRACE_DAYS = 5;

export function canEnter(payment: Payment, dueOn: Date, now: Date): boolean {
  if (payment.state === "paid") return true;
  return now.getTime() - dueOn.getTime() < GRACE_DAYS * 86_400_000;
}
