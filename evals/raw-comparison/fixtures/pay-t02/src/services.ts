import type { Subscription } from "./plans";

/** Takes the payment in the customer's currency. Stripe retries a failed card and tells us. The saved subscription then moves on to its next period. */
export declare function charge(one: Subscription, options: { idempotencyKey: string }): Promise<void>;
export declare function refund(one: Subscription, pence: number, options: { withinDays: number; idempotencyKey: string }): Promise<void>;
/** Sends one of the templates in emails/. */
export declare function email(to: string, template: string, values: Record<string, string | number>): Promise<void>;
/** A phone notification. It isn't kept in the app. */
export declare function push(id: string, text: string): Promise<void>;
