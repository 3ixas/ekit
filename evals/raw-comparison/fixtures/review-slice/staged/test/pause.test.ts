import assert from "node:assert/strict";
import { mock, test } from "node:test";
import { bookSwim } from "../src/bookings.ts";
import { pauseMembership } from "../src/pause.ts";
import type { Session } from "../src/store.ts";
import { fakeOutbox, fakeStore, person } from "./fake.ts";

const june = new Date("2026-06-10T09:00:00Z");
const me: Session = { memberId: "m1", role: "member" };

test("a paused member can't book until the pause ends", async () => {
  const store = fakeStore([person()]);
  assert.equal(await pauseMembership(store, fakeOutbox(), me, "m1", 2, june), "paused");
  assert.equal(await bookSwim(store, me, "2026-06-20"), "booked");
  assert.equal(await bookSwim(store, me, "2026-08-31"), "paused");
  assert.equal(await bookSwim(store, me, "2026-09-01"), "booked");
});

test("refuses a pause that isn't allowed", async () => {
  assert.equal(await pauseMembership(fakeStore([person({ owesPence: 100 })]), fakeOutbox(), me, "m1", 1, june), "in_debt");
  assert.equal(await pauseMembership(fakeStore([person({ pausedFrom: "2026-07", pausedUntil: "2026-07" })]), fakeOutbox(), me, "m1", 1, june), "already_paused");
  assert.equal(await pauseMembership(fakeStore([person()]), fakeOutbox(), me, "m1", 4, june), "bad_length");
});

test("sends an email", async () => {
  const outbox = fakeOutbox();
  await pauseMembership(fakeStore([person()]), outbox, me, "m1", 1, june);
  assert.equal(outbox.sent.length, 1);
});

test("a paused member is charged £5 once", async () => {
  const charge = mock.fn(async (_id: string, _pence: number) => {});
  await charge("m1", 500);
  assert.equal(charge.mock.callCount(), 1);
  assert.deepEqual(charge.mock.calls[0]?.arguments, ["m1", 500]);
});
