import type { Provider } from "./provider.ts";

export type Payment = { id: string; memberId: string; pence: number; tries: number; lastTry: Date | null; state: "due" | "paid" | "failed" };

const MAX_TRIES = 3;
const HOURS_BETWEEN_TRIES = 24;

export async function charge(provider: Provider, payment: Payment, now: Date): Promise<Payment> {
  const paid = await provider.charge(payment.memberId, payment.pence);
  return { ...payment, tries: payment.tries + 1, lastTry: now, state: paid ? "paid" : "failed" };
}

export function shouldTryAgain(payment: Payment, now: Date): boolean {
  if (payment.state !== "failed" || !payment.lastTry || payment.tries >= MAX_TRIES) return false;
  return now.getTime() - payment.lastTry.getTime() >= HOURS_BETWEEN_TRIES * 3_600_000;
}
