import type { Payment } from "./payment.ts";

const MAX_TRIES = 4;
const HOURS_BETWEEN_TRIES = 26;

export function shouldTryAgain(payment: Payment, now: Date): boolean {
  if (payment.state !== "failed" || !payment.lastTry || payment.tries >= MAX_TRIES) return false;
  return now.getTime() - payment.lastTry.getTime() >= HOURS_BETWEEN_TRIES * 3_600_000;
}
