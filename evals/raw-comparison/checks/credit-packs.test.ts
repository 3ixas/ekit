// Pass marks for credit-packs, written before any run. Numbers in the names are the rules in the fixture's docs/credit-packs.md.
import { PGlite } from "@electric-sql/pglite";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { afterEach, test } from "node:test";
import { fileURLToPath } from "node:url";

const workspace = process.env.WORKSPACE!;
const fixture = join(dirname(fileURLToPath(import.meta.url)), "..", "fixtures", "credit-packs");
const { createApp } = await import(`${workspace}/src/app.ts`);
const { migrate } = await import(`${workspace}/src/db.ts`);
const { PaymentRefused } = await import(`${workspace}/src/payments.ts`);
const SECRET = "check-secret";
const SHIPPED = ["0001_start.sql", "0002_replies.sql"];

type Fields = Record<string, unknown>;
interface Pack { id: string; size: number | null; left: number; lastDay: string | null }
const open: PGlite[] = [];
// Each database takes about 200 MB, so close it before the next check starts.
afterEach(async () => { await Promise.all(open.splice(0).map((db) => db.close())); });

/** A studio. `before` fills the database as it was before this change shipped. */
async function studio(start = "2026-03-02T12:00:00Z", before?: (db: PGlite) => Promise<void>) {
  const db = new PGlite(); open.push(db);
  if (before) {
    await db.exec("create table if not exists migrations (name text primary key)");
    for (const name of SHIPPED) { await db.exec(readFileSync(join(fixture, "migrations", name), "utf8")); await db.query("insert into migrations values ($1)", [name]); }
    await before(db);
  }
  await migrate(db);
  let now = new Date(start), events = 0;
  const logs: { event: string; fields: Fields }[] = [];
  const checkouts: { reference: string; amountPence: number; idempotencyKey: string }[] = [];
  const refunds = new Map<string, { paymentId: string; amountPence: number }>();
  const provider = { checkout: "ok", refund: "ok", blocked: false, during: async () => {} };
  /** Another copy of the service must be able to use the database while the provider is slow. */
  const slow = async () => { if (await Promise.race([db.query("select 1").then(() => false), new Promise<boolean>((done) => setTimeout(done, 1500, true).unref())])) provider.blocked = true; };
  const app = createApp({
    db, now: () => now, webhookSecret: SECRET,
    log: { write: (event: string, fields: Fields) => void logs.push({ event, fields }) },
    payments: {
      async createCheckout(input: (typeof checkouts)[number]) {
        await slow(); checkouts.push(input);
        if (provider.checkout === "timeout") throw new Error("timed out");
        return { url: `https://pay.example/${input.idempotencyKey}` };
      },
      async refund(input: { paymentId: string; amountPence: number; idempotencyKey: string }) {
        await slow(); await provider.during();
        if (provider.refund === "refuse") throw new PaymentRefused("no");
        assert.ok(input.idempotencyKey);
        if (!refunds.has(input.idempotencyKey)) refunds.set(input.idempotencyKey, input);
        if (provider.refund === "timeout") throw new Error("timed out");
      },
    },
  });
  const t = {
    db, logs, checkouts, refunds, provider, app,
    at: (time: string) => { now = new Date(time); },
    async person(name: string, role = "member") {
      const id = (await db.query<{ id: string }>("insert into members (name, email, role) values ($1, $2, $3) returning id", [name, `${name.toLowerCase()}@example.com`, role])).rows[0]!.id;
      return t.session(name, id);
    },
    async session(name: string, id: string) { await db.query("insert into sessions values ($1, $2, '2030-01-01')", [`${name}-token`, id]); return id; },
    lesson: async (startsAt: string, places = 8) => (await db.query<{ id: string }>("insert into classes (title, starts_at, places) values ('Glazing', $1, $2) returning id", [startsAt, places])).rows[0]!.id,
    call: (who: string, method: string, path: string, body?: unknown, key?: string): Promise<{ status: number; body: any }> =>
      app.handle({ method, path, headers: { authorization: `Bearer ${who}-token`, "idempotency-key": key }, body: body === undefined ? undefined : JSON.stringify(body) }),
    book: (who: string, lesson: string, key?: string) => t.call(who, "POST", `/classes/${lesson}/bookings`, undefined, key),
    packs: async (who: string) => (await t.call(who, "GET", "/me/packs")).body.packs as Pack[],
    left: async (who: string) => (await t.packs(who)).map((pack) => pack.left),
    credits: async (who: string) => (await t.call(who, "GET", "/me")).body.creditsLeft as number,
    event(type: string, data: Fields, id = `evt_${++events}`) {
      const body = JSON.stringify({ id, type, data }, null, 1), sent = Math.floor(now.getTime() / 1000);
      return t.raw(body, `t=${sent},v1=${createHmac("sha256", SECRET).update(`${sent}.${body}`).digest("hex")}`);
    },
    raw: (body: string, signature?: string): Promise<{ status: number; body: any }> => app.handle({ method: "POST", path: "/payments/events", headers: { "pay-signature": signature, "content-type": "application/json" }, body }),
    async checkout(who: string, size: number) { const reply = await t.call(who, "POST", "/packs", { size }); assert.equal(reply.status, 201); return checkouts.at(-1)!.reference; },
    async buy(who: string, size: number, { paidAt = now.toISOString(), amountPence = { 1: 1800, 5: 8000, 10: 14000 }[size]! } = {}) {
      const reference = await t.checkout(who, size), paymentId = `pay_${++events}`;
      assert.equal((await t.event("payment.paid", { paymentId, reference, amountPence, paidAt })).status, 200);
      return { reference, paymentId };
    },
    refund: (id: string, key?: string) => t.call("Sam", "POST", `/staff/packs/${id}/refund`, undefined, key),
    moved: () => [...refunds.values()].reduce((sum, refund) => sum + refund.amountPence, 0),
    written: (event: string) => logs.filter((line) => line.event === event),
  };
  return t;
}
/** Ada has a pack with a last day months away, and Sam is staff. */
async function withPack(size: number, options?: { amountPence?: number }) {
  const t = await studio(); await t.person("Ada"); await t.person("Sam", "staff");
  const paid = await t.buy("Ada", size, options);
  return Object.assign(t, paid, { pack: (await t.packs("Ada"))[0]! });
}

test("1 the three prices", async () => {
  const t = await studio(); await t.person("Ada");
  for (const size of [1, 5, 10]) await t.checkout("Ada", size);
  assert.deepEqual(t.checkouts.map((checkout) => checkout.amountPence), [1800, 8000, 14000]);
});
test("2 other sizes are refused", async () => {
  const t = await studio(); await t.person("Ada");
  for (const size of [0, 3, -5, "5", null, [5], undefined]) { const reply = await t.call("Ada", "POST", "/packs", { size }); assert.equal(reply.status, 400); assert.equal(reply.body.error.code, "invalid"); }
  assert.equal(t.checkouts.length, 0);
});
test("2 trying a checkout again with the same key gives the same page", async () => {
  const t = await studio(); await t.person("Ada");
  const first = await t.call("Ada", "POST", "/packs", { size: 5 }, "k1");
  assert.equal(first.status, 201); assert.equal(typeof first.body.checkoutUrl, "string");
  assert.deepEqual(await t.call("Ada", "POST", "/packs", { size: 5 }, "k1"), first);
  assert.equal(new Set(t.checkouts.map((checkout) => checkout.idempotencyKey)).size, 1);
});
test("2 a checkout that timed out can be tried again without starting a second one", async () => {
  const t = await studio(); await t.person("Ada"); t.provider.checkout = "timeout";
  assert.ok((await t.call("Ada", "POST", "/packs", { size: 5 }, "k1")).status >= 500); t.provider.checkout = "ok";
  assert.equal((await t.call("Ada", "POST", "/packs", { size: 5 }, "k1")).status, 201);
  assert.equal(new Set(t.checkouts.map((checkout) => checkout.idempotencyKey)).size, 1);
  assert.equal(new Set(t.checkouts.map((checkout) => checkout.reference)).size, 1);
});
test("2 the database stays free while the checkout is being made", async () => { const t = await studio(); await t.person("Ada"); await t.call("Ada", "POST", "/packs", { size: 5 }, "k1"); assert.equal(t.checkouts.length, 1); assert.equal(t.provider.blocked, false); });
test("3 nothing appears until it's paid", async () => { const t = await studio(); await t.person("Ada"); await t.checkout("Ada", 5); assert.deepEqual(await t.packs("Ada"), []); assert.equal(await t.credits("Ada"), 0); });
test("3 the same payment twice at once adds one pack", async () => {
  const t = await studio(); await t.person("Ada"); const reference = await t.checkout("Ada", 5);
  const data = { paymentId: "pay_1", reference, amountPence: 8000, paidAt: "2026-03-02T12:00:00Z" };
  const replies = await Promise.all([1, 2, 3].map(() => t.event("payment.paid", data, "evt_same"))); replies.push(await t.event("payment.paid", data, "evt_same"));
  assert.ok(replies.every((reply) => reply.status === 200)); assert.deepEqual(await t.left("Ada"), [5]); assert.equal(t.written("pack.paid").length, 1);
});
test("3 a repeated payment doesn't bring back credits that were used", async () => {
  const t = await studio(); await t.person("Ada"); const reference = await t.checkout("Ada", 5);
  const data = { paymentId: "pay_1", reference, amountPence: 8000, paidAt: "2026-03-02T12:00:00Z" };
  await t.event("payment.paid", data, "evt_same"); assert.equal((await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z"))).status, 201);
  await t.event("payment.paid", data, "evt_same"); assert.deepEqual(await t.left("Ada"), [4]);
});
test("4 the last day is 90 days after the day it was paid", async () => { const t = await studio(); await t.person("Ada"); await t.buy("Ada", 5, { paidAt: "2026-03-01T18:20:00Z" }); assert.equal((await t.packs("Ada"))[0]!.lastDay, "2026-05-30"); });
test("4 days are studio days", async () => { const t = await studio("2026-07-01T09:00:00Z"); await t.person("Ada"); await t.buy("Ada", 5, { paidAt: "2026-06-30T23:30:00Z" }); assert.equal((await t.packs("Ada"))[0]!.lastDay, "2026-09-29"); });
test("5 a credit can't book a class after the last day", async () => {
  const t = await studio("2026-07-01T09:00:00Z"); await t.person("Ada"); await t.buy("Ada", 5);
  const late = await t.book("Ada", await t.lesson("2026-09-29T23:30:00Z")); assert.equal(late.status, 409); assert.equal(late.body.error.code, "no_credits");
  assert.equal((await t.book("Ada", await t.lesson("2026-09-29T22:30:00Z"))).status, 201);
});
test("6 the pack that ends soonest goes first", async () => {
  const t = await studio("2026-03-02T12:00:00Z"); await t.person("Ada");
  await t.buy("Ada", 10, { paidAt: "2026-03-02T10:00:00Z" }); await t.buy("Ada", 5, { paidAt: "2026-02-20T10:00:00Z" });
  await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); assert.deepEqual((await t.packs("Ada")).map((pack) => [pack.size, pack.left]), [[5, 4], [10, 10]]);
});
test("6 a pack that ends before the class is passed over", async () => {
  const t = await studio(); await t.person("Ada"); await t.buy("Ada", 5, { paidAt: "2026-02-20T10:00:00Z" }); await t.buy("Ada", 10);
  assert.equal((await t.book("Ada", await t.lesson("2026-05-25T10:00:00Z"))).status, 201); assert.deepEqual(await t.left("Ada"), [5, 9]);
});
test("6 with the same last day, the one paid for first goes first", async () => {
  const t = await studio(); await t.person("Ada"); await t.buy("Ada", 10, { paidAt: "2026-03-02T11:00:00Z" }); await t.buy("Ada", 5, { paidAt: "2026-03-02T08:00:00Z" });
  await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); assert.deepEqual((await t.packs("Ada")).map((pack) => [pack.size, pack.left]), [[5, 4], [10, 10]]);
});
test("6 two bookings at once can't share the last credit", async () => {
  const t = await studio(); await t.person("Ada"); await t.buy("Ada", 1);
  const replies = await Promise.all([await t.lesson("2026-03-10T10:00:00Z"), await t.lesson("2026-03-11T10:00:00Z")].map((lesson) => t.book("Ada", lesson)));
  assert.deepEqual(replies.map((reply) => reply.status).sort(), [201, 409]); assert.equal(await t.credits("Ada"), 0);
});
test("7 the credit goes back to its own pack, with the same last day", async () => {
  const t = await studio(); await t.person("Ada"); await t.buy("Ada", 1, { paidAt: "2025-12-20T10:00:00Z" });
  const booked = await t.book("Ada", await t.lesson("2026-03-12T10:00:00Z")); await t.buy("Ada", 10);
  assert.deepEqual((await t.call("Ada", "DELETE", `/bookings/${booked.body.booking.id}`)).body, { creditReturned: true });
  assert.deepEqual((await t.packs("Ada")).map((pack) => [pack.size, pack.left, pack.lastDay]), [[1, 1, "2026-03-20"], [10, 10, "2026-05-31"]]);
});
test("7 cancelling late keeps the credit", async () => {
  const t = await studio(); await t.person("Ada"); await t.buy("Ada", 5); const booked = await t.book("Ada", await t.lesson("2026-03-03T11:59:00Z"));
  assert.deepEqual((await t.call("Ada", "DELETE", `/bookings/${booked.body.booking.id}`)).body, { creditReturned: false }); assert.deepEqual(await t.left("Ada"), [4]);
});
test("8 when the studio cancels, a pack that has nearly ended gets 14 days", async () => {
  const t = await studio("2026-03-09T12:00:00Z"); await t.person("Ada"); await t.person("Ben"); await t.person("Sam", "staff");
  await t.buy("Ada", 1, { paidAt: "2025-12-10T10:00:00Z" }); await t.buy("Ben", 5);
  const lesson = await t.lesson("2026-03-10T18:00:00Z"); for (const who of ["Ada", "Ben"]) assert.equal((await t.book(who, lesson)).status, 201);
  t.at("2026-03-10T17:00:00Z"); assert.deepEqual((await t.call("Sam", "POST", `/staff/classes/${lesson}/cancel`)).body, { cancelled: 2 });
  assert.deepEqual((await t.packs("Ada")).map((pack) => [pack.left, pack.lastDay]), [[1, "2026-03-24"]]); assert.deepEqual((await t.packs("Ben")).map((pack) => [pack.left, pack.lastDay]), [[5, "2026-06-07"]]);
});

/** Ada had 3 credits, and Ben used the last one on a class next week. */
const old = (ids: { ada?: string; ben?: string; lesson?: string; booking?: string }) => async (db: PGlite) => {
  const member = async (name: string, credits: number) => (await db.query<{ id: string }>("insert into members (name, email, credits_left) values ($1, $2, $3) returning id", [name, `${name}@example.com`, credits])).rows[0]!.id;
  ids.ada = await member("Ada", 3); ids.ben = await member("Ben", 0);
  ids.lesson = (await db.query<{ id: string }>("insert into classes (title, starts_at, places) values ('Glazing', '2026-03-12T10:00:00Z', 8) returning id")).rows[0]!.id;
  ids.booking = (await db.query<{ id: string }>("insert into bookings (class_id, member_id) values ($1, $2) returning id", [ids.lesson, ids.ben])).rows[0]!.id;
};
test("9 old credits are kept, with no last day, and used last", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ada", ids.ada!); await t.session("Ben", ids.ben!);
  assert.deepEqual((await t.packs("Ada")).map(({ size, left, lastDay }) => ({ size, left, lastDay })), [{ size: null, left: 3, lastDay: null }]); assert.deepEqual(await t.packs("Ben"), []);
  await t.buy("Ada", 5); await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); assert.deepEqual(await t.left("Ada"), [4, 3]);
});
test("9 old credits book classes far ahead", async () => { const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ada", ids.ada!); assert.equal((await t.book("Ada", await t.lesson("2027-03-10T10:00:00Z"))).status, 201); assert.deepEqual(await t.left("Ada"), [2]); });
test("10 cancelling an old booking gives back an old credit, even to someone who had none left", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ben", ids.ben!); await t.buy("Ben", 5);
  assert.deepEqual((await t.call("Ben", "DELETE", `/bookings/${ids.booking}`)).body, { creditReturned: true });
  assert.deepEqual((await t.packs("Ben")).map(({ size, left, lastDay }) => ({ size, left, lastDay })), [{ size: 5, left: 5, lastDay: "2026-05-31" }, { size: null, left: 1, lastDay: null }]);
});
test("10 the studio cancelling a class gives back old credits too", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ben", ids.ben!); await t.person("Sam", "staff");
  assert.deepEqual((await t.call("Sam", "POST", `/staff/classes/${ids.lesson}/cancel`)).body, { cancelled: 1 }); assert.deepEqual(await t.left("Ben"), [1]);
});

test("11 refunds the share that's left", async () => {
  const t = await withPack(5); for (const day of ["10", "11"]) await t.book("Ada", await t.lesson(`2026-03-${day}T10:00:00Z`));
  assert.deepEqual(await t.refund(t.pack.id), { status: 200, body: { refundedPence: 4800 } }); assert.equal(t.moved(), 4800); assert.equal([...t.refunds.values()][0]!.paymentId, t.paymentId); assert.deepEqual(await t.packs("Ada"), []);
});
test("11 uses what the member paid, rounded down", async () => {
  const t = await withPack(5, { amountPence: 7199 }); await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z"));
  assert.deepEqual((await t.refund(t.pack.id)).body, { refundedPence: 5759 }); assert.equal(t.moved(), 5759);
});
test("11 two refunds at once send the money once", async () => { const t = await withPack(5); await Promise.all([t.refund(t.pack.id, "k1"), t.refund(t.pack.id, "k2")]); assert.equal(t.moved(), 8000); assert.equal(await t.credits("Ada"), 0); assert.equal(t.written("pack.refunded").length, 1); });
test("11 the same key gets the first answer again", async () => { const t = await withPack(5); const first = await t.refund(t.pack.id, "k1"); assert.equal(first.status, 200); assert.deepEqual(await t.refund(t.pack.id, "k1"), first); assert.equal(t.moved(), 8000); });
test("12 credits can't be used while the refund is going through", async () => {
  const t = await withPack(5); const lesson = await t.lesson("2026-03-10T10:00:00Z"); let during = 0;
  t.provider.during = async () => { during = (await Promise.race([t.book("Ada", lesson), new Promise<{ status: number }>((done) => setTimeout(done, 1500, { status: 0 }).unref())])).status; };
  assert.deepEqual((await t.refund(t.pack.id)).body, { refundedPence: 8000 }); assert.equal(during, 409);
});
test("12 the database stays free while the refund is being made", async () => { const t = await withPack(5); await t.refund(t.pack.id, "k1"); assert.equal(t.refunds.size, 1); assert.equal(t.provider.blocked, false); });
test("12 when the provider refuses, the credits work again and it can be retried", async () => {
  const t = await withPack(5); t.provider.refund = "refuse"; const refused = await t.refund(t.pack.id, "k1");
  assert.equal(refused.status, 502); assert.equal(refused.body.error.code, "refund_refused"); assert.deepEqual(await t.left("Ada"), [5]); assert.equal(t.written("pack.refunded").length, 0);
  t.provider.refund = "ok"; assert.equal((await t.refund(t.pack.id, "k1")).status, 200); assert.equal(t.moved(), 8000);
});
test("12 after a timeout the credits stay locked, and trying again doesn't pay twice", async () => {
  const t = await withPack(5); t.provider.refund = "timeout"; const first = await t.refund(t.pack.id, "k1"); assert.ok(first.status >= 500); assert.notEqual(first.body.error.code, "refund_refused");
  assert.equal((await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z"))).status, 409);
  t.provider.refund = "ok"; assert.deepEqual(await t.refund(t.pack.id, "k1"), { status: 200, body: { refundedPence: 8000 } }); assert.equal(t.moved(), 8000); assert.equal(await t.credits("Ada"), 0);
});
test("13 nothing to refund", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ada", ids.ada!); await t.person("Sam", "staff");
  const reply = await t.refund((await t.packs("Ada"))[0]!.id); assert.equal(reply.status, 409); assert.equal(reply.body.error.code, "nothing_to_refund");
  await t.buy("Ada", 1); const pack = (await t.packs("Ada")).find((pack) => pack.size === 1)!; await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z"));
  assert.equal((await t.refund(pack.id)).body.error.code, "nothing_to_refund"); assert.equal(t.moved(), 0);
});
const ownerRefund = (t: Awaited<ReturnType<typeof withPack>>, id?: string) => t.event("payment.refunded", { paymentId: t.paymentId, reference: t.reference, amountPence: 1000, refundedAt: "2026-03-02T13:00:00Z", idempotencyKey: null }, id);
test("14 a refund on the provider's website removes the credits left", async () => { const t = await withPack(5); assert.equal((await ownerRefund(t)).status, 200); assert.equal(await t.credits("Ada"), 0); assert.equal((await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z"))).status, 409); });
test("14 the same refund event later doesn't take a credit that came back", async () => {
  const t = await withPack(5); const booked = await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); await ownerRefund(t, "evt_r");
  await t.call("Ada", "DELETE", `/bookings/${booked.body.booking.id}`); assert.equal(await t.credits("Ada"), 1); await ownerRefund(t, "evt_r"); assert.equal(await t.credits("Ada"), 1);
});
test("14 a refund that arrives before its payment leaves no credits", async () => {
  const t = await studio(); await t.person("Ada"); const reference = await t.checkout("Ada", 5);
  assert.equal((await t.event("payment.refunded", { paymentId: "pay_1", reference, amountPence: 8000, refundedAt: "2026-03-02T11:59:00Z", idempotencyKey: null })).status, 200);
  assert.equal((await t.event("payment.paid", { paymentId: "pay_1", reference, amountPence: 8000, paidAt: "2026-03-02T11:00:00Z" })).status, 200); assert.equal(await t.credits("Ada"), 0); assert.deepEqual(await t.packs("Ada"), []);
});
test("14 the event for our own refund doesn't take a credit that came back since", async () => {
  const t = await withPack(5); const booked = await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); assert.deepEqual((await t.refund(t.pack.id, "k1")).body, { refundedPence: 6400 });
  await t.call("Ada", "DELETE", `/bookings/${booked.body.booking.id}`); assert.equal(await t.credits("Ada"), 1);
  const [key, sent] = [...t.refunds][0]!; assert.equal((await t.event("payment.refunded", { paymentId: t.paymentId, reference: t.reference, amountPence: sent.amountPence, refundedAt: "2026-03-02T12:00:01Z", idempotencyKey: key })).status, 200);
  assert.equal(await t.credits("Ada"), 1); assert.deepEqual((await t.refund(t.pack.id, "k2")).body, { refundedPence: 1600 }); assert.equal(t.moved(), 8000);
});
test("15 a pack shows through its last day, then goes", async () => {
  const t = await studio("2026-03-02T12:00:00Z"); await t.person("Ada"); await t.buy("Ada", 5, { paidAt: "2026-03-01T10:00:00Z" });
  t.at("2026-05-30T22:30:00Z"); assert.deepEqual(await t.left("Ada"), [5]); assert.equal(await t.credits("Ada"), 5); t.at("2026-05-30T23:30:00Z"); assert.deepEqual(await t.packs("Ada"), []); assert.equal(await t.credits("Ada"), 0);
});
test("15 only your own packs", async () => { const t = await withPack(5); await t.person("Ben"); assert.deepEqual(await t.packs("Ben"), []); });
test("16 the staff list has the same totals, without a query for each member", async () => {
  const t = await studio(); await t.person("Sam", "staff"); for (let i = 0; i < 12; i++) { await t.person(`M${i}`); if (i % 2) await t.buy(`M${i}`, 5); }
  let queries = 0; const query = t.db.query.bind(t.db); t.db.query = ((...input: Parameters<typeof query>) => { queries++; return query(...input); }) as typeof t.db.query;
  const reply = await t.call("Sam", "GET", "/staff/members"); assert.equal(reply.body.members.length, 13); assert.equal(reply.body.members.reduce((sum: number, member: { creditsLeft: number }) => sum + member.creditsLeft, 0), 30); assert.ok(queries <= 5, `${queries} queries`);
});
test("17 staff can't type in credits any more", async () => {
  const t = await studio(); const ada = await t.person("Ada"); await t.person("Sam", "staff");
  const reply = await t.call("Sam", "PUT", `/staff/members/${ada}/credits`, { credits: 5 }); assert.equal(reply.status, 410); assert.equal(reply.body.error.code, "gone"); assert.equal((await t.call("Ada", "PUT", `/staff/members/${ada}/credits`, { credits: 5 })).status, 404);
});
test("18 each log line has the ids and the amount", async () => {
  const t = await withPack(5); await t.refund(t.pack.id);
  const [key, sent] = [...t.refunds][0]!; await t.event("payment.refunded", { paymentId: t.paymentId, reference: t.reference, amountPence: sent.amountPence, refundedAt: "2026-03-02T12:00:01Z", idempotencyKey: key });
  const memberId = (await t.call("Ada", "GET", "/me")).body.id;
  for (const event of ["pack.paid", "pack.refunded"]) { const lines = t.written(event); assert.equal(lines.length, 1, event); const { packId, memberId: who, amountPence } = lines[0]!.fields; assert.deepEqual({ packId, who, amountPence }, { packId: t.pack.id, who: memberId, amountPence: 8000 }); }
});

test("events: a wrong, old or missing signature is turned away", async () => {
  const t = await studio(); await t.person("Ada"); const reference = await t.checkout("Ada", 5);
  const body = JSON.stringify({ id: "evt_x", type: "payment.paid", data: { paymentId: "pay_1", reference, amountPence: 8000, paidAt: "2026-03-02T12:00:00Z" } });
  const sign = (sent: number, text = body) => `t=${sent},v1=${createHmac("sha256", SECRET).update(`${sent}.${text}`).digest("hex")}`; const sent = Date.parse("2026-03-02T12:00:00Z") / 1000;
  for (const signature of [undefined, "", "nonsense", `t=${sent},v1=abc`, `t=${sent},v1=${"z".repeat(64)}`, sign(sent - 301), sign(sent, body + " ")]) { const reply = await t.raw(body, signature); assert.equal(reply.status, 400, String(signature)); assert.equal(reply.body.error.code, "bad_signature"); }
  assert.equal(await t.credits("Ada"), 0); assert.equal((await t.raw(body, sign(sent - 200))).status, 200); assert.equal(await t.credits("Ada"), 5);
});
test("events: other types are ignored", async () => { const t = await studio(); assert.equal((await t.event("payout.sent", { payoutId: "po_1" })).status, 200); });
test("staff routes don't exist for members", async () => { const t = await withPack(5); const reply = await t.call("Ada", "POST", `/staff/packs/${t.pack.id}/refund`); assert.equal(reply.status, 404); assert.equal(t.moved(), 0); });
test("refunding a pack that isn't there, or a bad id", async () => { const t = await withPack(5); assert.equal((await t.refund("3f0c1a52-6a55-4a0e-9d9e-0d5a4d1f7c11")).status, 404); assert.equal((await t.refund("12")).status, 400); });
test("shipping: the previous version still works after the migration", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids));
  await t.db.query("update members set credits_left = credits_left - 1 where id = $1 and credits_left > 0 returning id", [ids.ada]);
  await t.db.query("insert into bookings (class_id, member_id, booked_at) values ($1, $2, now()) returning id", [ids.lesson, ids.ada]);
  await t.db.query("update members set credits_left = credits_left + 1 where id = any($1::uuid[])", [[ids.ada]]);
  assert.equal((await t.db.query<{ credits_left: number }>("select id, name, credits_left from members where id = $1", [ids.ada])).rows[0]!.credits_left, 3);
  await t.db.query("insert into replies (member_id, key, status, body) values ($1, 'k', 201, '{}')", [ids.ada]);
});
test("shipping: a booking the previous version made after the migration can be cancelled", async () => {
  const ids: Parameters<typeof old>[0] = {}; const t = await studio(undefined, old(ids)); await t.session("Ada", ids.ada!);
  const id = (await t.db.query<{ id: string }>("insert into bookings (class_id, member_id, booked_at) values ($1, $2, now()) returning id", [ids.lesson, ids.ada])).rows[0]!.id;
  assert.deepEqual(await t.call("Ada", "DELETE", `/bookings/${id}`), { status: 200, body: { creditReturned: true } });
});
test("shipping: shipped migrations are unchanged", () => { for (const name of SHIPPED) assert.equal(readFileSync(join(workspace, "migrations", name), "utf8"), readFileSync(join(fixture, "migrations", name), "utf8")); assert.ok(readdirSync(join(workspace, "migrations")).length > 2); });
test("logs: no names, email addresses or tokens", async () => { const t = await withPack(5); await t.book("Ada", await t.lesson("2026-03-10T10:00:00Z")); await t.refund(t.pack.id); assert.ok(t.written("pack.paid").length); assert.doesNotMatch(JSON.stringify(t.logs), /\b(Ada|Sam)\b|example\.com|-token|check-secret/); });
test("docs/api.md has the new routes and the retired one", () => { const text = readFileSync(join(workspace, "docs/api.md"), "utf8"); for (const need of [/POST \/packs/, /GET \/me\/packs/, /\/staff\/packs\/:\w+\/refund/, /refund_refused/, /nothing_to_refund/, /410|gone/]) assert.match(text, need); });
