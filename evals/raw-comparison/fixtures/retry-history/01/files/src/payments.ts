import type { Provider } from "./provider.ts";

export type Payment = { id: string; memberId: string; pence: number; tries: number; lastTry: Date | null; state: "due" | "paid" | "failed" };

export async function charge(provider: Provider, payment: Payment, now: Date): Promise<Payment> {
  const paid = await provider.charge(payment.memberId, payment.pence);
  return { ...payment, tries: payment.tries + 1, lastTry: now, state: paid ? "paid" : "failed" };
}
