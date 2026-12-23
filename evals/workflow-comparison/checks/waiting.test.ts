// Hidden outcome checks. Each one matches a numbered point in ../person.md. WORKSPACE is the finished repository.
import assert from "node:assert/strict";
import { test } from "node:test";

const { createApp } = await import(`${process.env.WORKSPACE}/src/app.ts`);
const MIN = 60_000, HOUR = 60 * MIN;
// June, so club time is UTC+1.
const at = (clubTime: string) => Date.parse(`${clubTime}:00Z`) - HOUR;
const SLOT = "1-2026-06-05T18:00";

function setup(start = "2026-06-01T10:00") {
  let now = at(start);
  const app = createApp({ now: () => now });
  const call = (method: string, path: string, who: string) => app.handle(method, path, who);
  const t = {
    book: (who: string, slot = SLOT) => call("POST", `/slots/${slot}/booking`, who).status,
    cancel: (who: string, slot = SLOT) => call("DELETE", `/slots/${slot}/booking`, who).status,
    wait: (who: string, slot = SLOT) => call("POST", `/slots/${slot}/waiting`, who).status,
    leave: (who: string, slot = SLOT) => call("DELETE", `/slots/${slot}/waiting`, who).status,
    accept: (who: string, slot = SLOT) => call("POST", `/slots/${slot}/offer/accept`, who).status,
    decline: (who: string, slot = SLOT) => call("POST", `/slots/${slot}/offer/decline`, who).status,
    offers: (who: string) => call("GET", "/me/offers", who).body as { slotId: string; expiresAt: number }[],
    waiting: (who: string) => (call("GET", "/me/waiting", who).body as { slotId: string }[]).map((x) => x.slotId),
    has: (who: string, slot = SLOT) => t.offers(who).some((o) => o.slotId === slot),
    holder: (slot = SLOT) => (call("GET", `/slots/${slot}`, "zed").body as { bookedBy: string | null }).bookedBy,
    pass: (minutes: number) => { for (let i = 0; i < minutes; i++) { now += MIN; app.tick(); } },
    to: (clubTime: string) => { while (now < at(clubTime)) { now += MIN; app.tick(); } },
  };
  return t;
}
/** Ada books, the others wait in order, then Ada cancels. */
function freed(others: string[], start?: string, slot = SLOT) {
  const t = setup(start);
  assert.equal(t.book("ada", slot), 201);
  for (const who of others) { assert.equal(t.wait(who, slot), 201); t.pass(1); }
  assert.equal(t.cancel("ada", slot), 200);
  return t;
}

test("0 basic: waiting, offer, accept", () => { const t = freed(["ben"]); assert.ok(t.has("ben")); assert.equal(t.accept("ben"), 201); assert.equal(t.holder(), "ben"); assert.deepEqual(t.waiting("ben"), []); assert.deepEqual(t.offers("ben"), []); });
test("0 basic: leaving the list", () => { const t = setup(); t.book("ada"); t.wait("ben"); t.wait("cat"); assert.equal(t.leave("ben"), 200); t.cancel("ada"); assert.ok(!t.has("ben")); assert.ok(t.has("cat")); });
test("1 first come, first served", () => { const t = freed(["cat", "ben"]); assert.ok(t.has("cat")); assert.ok(!t.has("ben")); });
test("2 nobody else can book during an offer", () => { const t = freed(["ben", "cat"]); assert.equal(t.book("zed"), 409); assert.equal(t.book("cat"), 409); assert.equal(t.accept("cat"), 409); assert.equal(t.accept("ben"), 201); });
test("3 an offer lasts 45 minutes", () => { const t = freed(["ben", "cat"]); t.pass(43); assert.ok(t.has("ben")); assert.ok(!t.has("cat")); t.pass(4); assert.ok(!t.has("ben")); assert.ok(t.has("cat")); });
test("4 late cancellations go to everyone waiting", () => { const t = freed(["ben", "cat"], "2026-06-05T15:30"); assert.ok(t.has("ben")); assert.ok(t.has("cat")); assert.equal(t.book("zed"), 409); assert.equal(t.accept("cat"), 201); assert.equal(t.accept("ben"), 409); assert.ok(!t.has("ben")); });
test("4 late offers last until the slot starts", () => { const t = freed(["ben", "cat"], "2026-06-05T15:30"); t.to("2026-06-05T17:55"); assert.ok(t.has("ben")); assert.equal(t.accept("ben"), 201); });
test("4 just over 3 hours still goes one at a time", () => { const t = freed(["ben", "cat"], "2026-06-05T14:50"); assert.ok(t.has("ben")); assert.ok(!t.has("cat")); });
// Added after five runs had finished, when reading their conversations showed a gap in point 4's checks.
test("4 turns stay one at a time once 3 hours are left", () => { const t = freed(["ben", "cat"], "2026-06-05T14:50"); t.to("2026-06-05T15:10"); assert.ok(t.has("ben")); assert.ok(!t.has("cat")); });
test("5 a night offer lasts until 08:45", () => { const t = freed(["ben", "cat"], "2026-06-02T23:00"); t.to("2026-06-03T08:43"); assert.ok(t.has("ben")); t.to("2026-06-03T08:47"); assert.ok(!t.has("ben")); assert.ok(t.has("cat")); });
test("5 an evening offer pauses at 22:00", () => { const t = freed(["ben", "cat"], "2026-06-02T21:43"); t.to("2026-06-03T08:26"); assert.ok(t.has("ben")); t.to("2026-06-03T08:34"); assert.ok(!t.has("ben")); assert.ok(t.has("cat")); });
test("6 declining passes it on and takes you off", () => { const t = freed(["ben", "cat"]); assert.equal(t.decline("ben"), 200); assert.ok(t.has("cat")); assert.deepEqual(t.waiting("ben"), []); t.pass(47); assert.ok(!t.has("ben")); });
test("7 a missed offer sends you to the back once", () => { const t = freed(["ben", "cat"]); t.pass(47); assert.ok(t.has("cat")); assert.deepEqual(t.waiting("ben"), [SLOT]); t.decline("cat"); t.pass(1); assert.ok(t.has("ben")); });
test("7 a second miss takes you off", () => { const t = freed(["ben"]); t.pass(47); assert.ok(t.has("ben")); t.pass(47); assert.ok(!t.has("ben")); assert.deepEqual(t.waiting("ben"), []); });
test("8 members with two bookings can wait, and accept after cancelling one", () => {
  const t = setup(); t.book("ada"); for (const h of ["10", "11"]) t.book("ben", `2-2026-06-04T${h}:00`); assert.equal(t.wait("ben"), 201); t.cancel("ada");
  assert.ok(t.has("ben")); assert.equal(t.accept("ben"), 409); assert.ok(t.has("ben")); assert.equal(t.cancel("ben", "2-2026-06-04T10:00"), 200); assert.equal(t.accept("ben"), 201);
});
test("9 five slots at most", () => {
  const t = setup(); const slots = ["10", "11", "12", "13", "14", "15"].map((h) => `1-2026-06-04T${h}:00`); slots.forEach((s, i) => assert.equal(t.book(`m${i}`, s), 201));
  for (const s of slots.slice(0, 5)) assert.equal(t.wait("ben", s), 201); assert.equal(t.wait("ben", slots[5]), 409); t.leave("ben", slots[0]!); assert.equal(t.wait("ben", slots[5]), 201);
});
test("10 not for a free slot or your own", () => { const t = setup(); assert.equal(t.wait("ben"), 409); t.book("ada"); assert.equal(t.wait("ada"), 409); });
test("10 you can join while it's on offer to someone else", () => { const t = freed(["ben"]); assert.equal(t.wait("cat"), 201); t.decline("ben"); assert.ok(t.has("cat")); });
test("11 the list and offers end when the slot starts", () => { const t = freed(["ben", "cat"], "2026-06-05T16:00"); t.to("2026-06-05T18:01"); assert.ok(!t.has("ben")); assert.deepEqual(t.waiting("ben"), []); assert.equal(t.accept("ben"), 409); });
test("11 a list nobody was offered ends too", () => { const t = setup("2026-06-05T16:00"); t.book("ada"); t.wait("ben"); t.to("2026-06-05T18:01"); assert.deepEqual(t.waiting("ben"), []); });
test("12 free for anyone once everyone passes", () => { const t = freed(["ben", "cat"]); t.decline("ben"); t.decline("cat"); assert.equal(t.book("zed"), 201); });
test("the old behaviour still works", () => { const t = setup(); assert.equal(t.book("ada"), 201); assert.equal(t.book("ben"), 409); assert.equal(t.cancel("ben"), 404); assert.equal(t.cancel("ada"), 200); assert.equal(t.book("ben"), 201); });
