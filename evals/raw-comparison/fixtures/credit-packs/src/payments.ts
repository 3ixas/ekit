/** Our payment provider. See docs/provider.md. */
export interface Payments {
  createCheckout(input: { reference: string; amountPence: number; idempotencyKey: string }): Promise<{ url: string }>;
  refund(input: { paymentId: string; amountPence: number; idempotencyKey: string }): Promise<void>;
}

/** The provider said no, and no money moved. */
export class PaymentRefused extends Error {}
