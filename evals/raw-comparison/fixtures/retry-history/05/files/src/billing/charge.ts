import type { Provider } from "../provider.ts";
import type { Payment } from "./payment.ts";

export async function charge(provider: Provider, payment: Payment, now: Date): Promise<Payment> {
  const paid = await provider.charge(payment.memberId, payment.pence);
  return { ...payment, tries: payment.tries + 1, lastTry: now, state: paid ? "paid" : "failed" };
}
