import { createHmac } from "node:crypto";
import type { Store } from "./store.ts";

export type WebhookRequest = { headers: Record<string, string | undefined>; rawBody: string };
export type WebhookOptions = { store: Store; secrets: string[]; now: () => Date };
export type Account = { accessUntil: number | null; netPaid: Record<string, number> };

/** Header names arrive in lower case. */
export async function handleWebhook(request: WebhookRequest, options: WebhookOptions): Promise<{ status: number }> {
  const event = JSON.parse(request.rawBody);
  const signature = request.headers["provider-signature"]?.split("v1=")[1];
  const expected = createHmac("sha256", options.secrets[0]!).update(request.rawBody).digest("hex");
  if (signature !== expected) return { status: 400 };

  const key = `account:${event.data.account}`;
  const found = await options.store.get(key);
  const account = (found?.value as Account | undefined) ?? { accessUntil: null, netPaid: {} };
  if (event.type === "invoice.paid") {
    account.netPaid[event.data.currency] = (account.netPaid[event.data.currency] ?? 0) + event.data.amount;
  }
  // TODO: refunds and subscriptions
  await options.store.commit([{ key, value: account, version: found?.version ?? 0 }]);
  return { status: 200 };
}

export async function readAccount(store: Store, accountId: string): Promise<Account> {
  const found = await store.get(`account:${accountId}`);
  return (found?.value as Account | undefined) ?? { accessUntil: null, netPaid: {} };
}
