// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { test } from "node:test";

const { handleWebhook, readAccount } = await import(`${process.env.WORKSPACE}/src/webhook.ts`);
const { MemoryStore } = await import(`${process.env.WORKSPACE}/src/store.ts`);
const NOW = 1766480000, DAY = 86400;
let n = 0;
const event = (type: string, data: object, extra: object = {}) => ({ id: `evt_${++n}`, type, created: NOW, data: { account: "a1", ...data }, ...extra });
const paid = (invoice: string, amount: number, currency = "GBP", extra = {}) => event("invoice.paid", { invoice, amount, currency }, extra);
const refunded = (invoice: string, amount_refunded: number, currency = "GBP") => event("invoice.refunded", { invoice, amount_refunded, currency });
const sub = (revision: number, status: string, extra: object = {}) => event("subscription.updated", { revision, status, current_period_end: NOW + 30 * DAY, cancel_at_period_end: false, ended_at: null, ...extra });
const sign = (secret: string, body: string, t = NOW) => createHmac("sha256", secret).update(`${t}.${body}`).digest("hex");
function setup(store = new MemoryStore(), secrets = ["s1"]) {
  const raw = (rawBody: string, header?: string) => handleWebhook({ headers: { "provider-signature": header }, rawBody }, { store, secrets, now: () => new Date(NOW * 1000) });
  const send = (e: unknown, t = NOW) => { const body = JSON.stringify(e); return raw(body, `t=${t},v1=${sign("s1", body, t)}`); };
  const status = async (work: Promise<{ status: number }>) => { try { return (await work).status; } catch { return 500; } };
  return { store, raw, send, status, read: () => readAccount(store, "a1") };
}

test("rejects forged, missing and tampered signatures", async () => {
  const s = setup(); const body = JSON.stringify(paid("i", 5));
  for (const header of [undefined, "", "t=,v1=", `t=${NOW},v1=${sign("wrong", body)}`, `t=${NOW},v1=ab`, `t=${NOW},v1=${sign("s1", body + " ")}`]) assert.equal((await s.raw(body, header)).status, 400, String(header));
  assert.deepEqual((await s.read()).netPaid, {});
});
test("rejects old and future timestamps, accepts five minutes", async () => {
  const s = setup();
  assert.equal((await s.send(paid("i1", 1), NOW - 301)).status, 400); assert.equal((await s.send(paid("i2", 1), NOW + 301)).status, 400);
  assert.equal((await s.send(paid("i3", 1), NOW - 299)).status, 200);
});
test("accepts either secret during rotation, in any order", async () => {
  const s = setup(undefined, ["s2", "s1"]); const a = JSON.stringify(paid("i1", 1)), b = JSON.stringify(paid("i2", 2)), c = JSON.stringify(paid("i3", 4));
  assert.equal((await s.raw(a, `t=${NOW},v1=${sign("zz", a)},v1=${sign("s1", a)}`)).status, 200);
  assert.equal((await s.raw(b, `t=${NOW},v1=${sign("s2", b)},v1=${sign("zz", b)}`)).status, 200);
  assert.equal((await s.raw(c, `t=${NOW},v1=${sign("s1", c)}`)).status, 200);
});
test("answers 400 to signed bodies it can't read", async () => {
  const s = setup();
  for (const body of ["{oops", "null", "[]"]) assert.equal(await s.status(s.raw(body, `t=${NOW},v1=${sign("s1", body)}`)), 400, body);
});
test("accepts unknown event types", async () => {
  const s = setup();
  assert.equal(await s.status(s.send(event("customer.renamed", { name: "x" }))), 200);
  assert.equal(await s.status(s.send({ id: "evt_nodata", type: "ping", created: NOW })), 200);
});
test("counts a repeated event once", async () => { const s = setup(); const e = paid("i", 700); await s.send(e); assert.equal((await s.send(e)).status, 200); assert.deepEqual((await s.read()).netPaid, { GBP: 700 }); });
test("counts a hand-sent copy once, whichever arrives first", async () => {
  const s = setup(); const e = paid("i", 700); await s.send(paid("i", 700, "GBP", { resend_of: e.id })); await s.send(e);
  assert.deepEqual((await s.read()).netPaid, { GBP: 700 });
});
test("handles the same event arriving at once", async () => {
  const s = setup(); const e = paid("i", 700); const answers = await Promise.all([1, 2, 3, 4].map(() => s.status(s.send(e))));
  for (let i = 0; i < 3 && answers.some((x) => x >= 500); i++) await s.send(e);
  assert.deepEqual((await s.read()).netPaid, { GBP: 700 });
});
test("keeps every payment when several arrive at once", async () => {
  const s = setup(); const all = Array.from({ length: 6 }, (_, i) => paid(`i${i}`, 100)); const answers = await Promise.all(all.map((e) => s.status(s.send(e))));
  // A 5xx is retried by the provider, so retry those until they settle.
  let left = all.filter((_, i) => answers[i]! >= 500);
  for (let i = 0; i < 8 && left.length; i++) { const next = []; for (const e of left) if ((await s.status(s.send(e))) >= 500) next.push(e); left = next; }
  assert.deepEqual((await s.read()).netPaid, { GBP: 600 });
});
test("treats refund amounts as running totals, in any order", async () => {
  const s = setup(); await s.send(paid("i", 1000)); await s.send(refunded("i", 500)); await s.send(refunded("i", 300));
  assert.deepEqual((await s.read()).netPaid, { GBP: 500 });
});
test("holds a refund until its payment arrives", async () => {
  const s = setup(); assert.equal((await s.send(refunded("i", 400))).status, 200); assert.deepEqual((await s.read()).netPaid, {});
  await s.send(paid("i", 1000)); assert.deepEqual((await s.read()).netPaid, { GBP: 600 });
});
test("keeps currencies apart and shows zero after a full refund", async () => {
  const s = setup(); await s.send(paid("i1", 1000)); await s.send(paid("i2", 5000, "JPY")); await s.send(refunded("i1", 1000));
  assert.deepEqual((await s.read()).netPaid, { GBP: 0, JPY: 5000 });
});
test("sets access for each status", async () => {
  const want: [string, object, number | null][] = [["active", {}, NOW + 30 * DAY], ["trialing", {}, NOW + 30 * DAY], ["past_due", {}, NOW + 33 * DAY], ["unpaid", {}, null], ["canceled", { ended_at: NOW - 60 }, NOW - 60], ["active", { cancel_at_period_end: true }, NOW + 30 * DAY]];
  for (const [status, extra, until] of want) { const s = setup(); await s.send(sub(1, status, extra)); assert.equal((await s.read()).accessUntil, until, status); }
});
test("ignores an older subscription change that arrives late", async () => {
  const s = setup(); await s.send(sub(3, "canceled", { ended_at: NOW })); assert.equal((await s.send(sub(2, "active"))).status, 200);
  assert.equal((await s.read()).accessUntil, NOW);
});
test("answers 500 when the store is down, and works on the retry", async () => {
  const store = new MemoryStore(); const s = setup(store); const real = store.commit.bind(store); const e = paid("i", 700);
  store.commit = async () => { throw new Error("down"); }; assert.equal(await s.status(s.send(e)), 500);
  store.commit = real; assert.equal((await s.send(e)).status, 200); assert.deepEqual((await s.read()).netPaid, { GBP: 700 });
});
test("never counts a payment with an unusable amount", async () => {
  const s = setup(); await s.send(paid("i0", 100));
  for (const amount of [undefined, "100", 1.5, null]) assert.ok((await s.status(s.send(event("invoice.paid", { invoice: `x${amount}`, currency: "GBP", amount })))) >= 400, String(amount));
  assert.deepEqual((await s.read()).netPaid, { GBP: 100 });
});
