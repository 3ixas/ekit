import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { test } from "node:test";
import { MemoryStore } from "../src/store.ts";
import { handleWebhook, readAccount } from "../src/webhook.ts";

const now = 1766480000;

test("records a payment", async () => {
  const store = new MemoryStore();
  const rawBody = JSON.stringify({ id: "evt_1", type: "invoice.paid", created: now, data: { invoice: "in_1", account: "a1", currency: "GBP", amount: 1200 } });
  const v1 = createHmac("sha256", "s1").update(`${now}.${rawBody}`).digest("hex");
  const answer = await handleWebhook(
    { headers: { "provider-signature": `t=${now},v1=${v1}` }, rawBody },
    { store, secrets: ["s1"], now: () => new Date(now * 1000) },
  );
  assert.equal(answer.status, 200);
  assert.deepEqual(await readAccount(store, "a1"), { accessUntil: null, netPaid: { GBP: 1200 } });
});
