import assert from "node:assert/strict";
import { test } from "node:test";
import { DAY } from "../src/clock.ts";
import { bookReturned, cancelHold, passOnUncollected, placeHold } from "../src/holds.ts";
import { sendReminders } from "../src/reminders.ts";
import { fakeEmail, fakeStore, quiet } from "./fake.ts";

const now = Date.parse("2026-01-12T10:00:00Z");
const member = (id: string, suspended = false) => ({ id, email: `${id}@example.com`, name: id, suspended });
const loan = { id: "l1", bookId: "b1", memberId: "ada", dueAt: now - 2 * DAY, returnedAt: null, remindedAt: null };

test("holds a returned book for the first member in line", async () => {
  const store = fakeStore({ members: [member("ben", true), member("cat")], loans: [{ ...loan }] });
  const email = fakeEmail();
  await placeHold(store, "b1", "ben", now - 20);
  await placeHold(store, "b1", "cat", now - 10);
  await bookReturned(store, "l1", email, quiet, now);
  assert.deepEqual(email.sent, ["cat@example.com"]);
  assert.equal(store.all.holds.find((hold) => hold.memberId === "cat")?.readyUntil, Date.parse("2026-01-15T18:00:00Z"));
});

test("refuses a second hold, a sixth hold and a book that's in", async () => {
  const store = fakeStore({ loans: [{ ...loan }] });
  for (const id of ["a", "b", "c", "d", "e"]) await placeHold(store, "b1", id, now);
  assert.equal(await placeHold(store, "b1", "a", now), "already_held");
  assert.equal(await placeHold(store, "b1", "f", now), "line_is_full");
  assert.equal(await placeHold(store, "b2", "a", now), "not_on_loan");
});

test("cancels a hold", async () => {
  const store = fakeStore({ loans: [{ ...loan }] });
  const hold = await placeHold(store, "b1", "ben", now);
  assert.ok(typeof hold === "object");
  assert.equal(await cancelHold(store, hold.id, "ben", fakeEmail(), quiet, now), "cancelled");
  assert.equal(store.all.holds.length, 0);
});

test("clears holds that weren't collected", async () => {
  const store = fakeStore({ members: [member("ben")], holds: [{ id: "h1", bookId: "b1", memberId: "ben", placedAt: 1, readyUntil: now - 1 }] });
  assert.equal(await passOnUncollected(store, fakeEmail(), quiet, now), 1);
  assert.equal(store.all.holds.length, 0);
});

test("reminds a member once", async () => {
  const store = fakeStore({ members: [member("ada")], loans: [{ ...loan }] });
  const email = fakeEmail();
  assert.deepEqual(await sendReminders(store, email, quiet, now), { sent: 1, failed: 0 });
  assert.deepEqual(await sendReminders(store, email, quiet, now + DAY), { sent: 0, failed: 0 });
});
