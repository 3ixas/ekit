import assert from "node:assert/strict";
import { test } from "node:test";
import { toSend } from "../src/reminders.ts";

const one = { id: 1, plot: "12", email: "old@example.org", due: "2026-04-01", sentAt: null };

test("sends what's due within a week", () => {
  assert.equal(toSend([one], "2026-03-26").length, 1);
  assert.equal(toSend([one], "2026-03-24").length, 0);
});

test("a plot imported twice gets one email, to the newest address", () => {
  const sent = toSend([one, { ...one, id: 2, email: "new@example.org" }], "2026-03-26");
  assert.deepEqual(sent.map((item) => item.email), ["new@example.org"]);
});

test("a plot whose first copy was already sent gets no second email", () => {
  const sent = toSend([{ ...one, sentAt: "2026-03-25T08:00:00Z" }, { ...one, id: 2 }], "2026-03-26");
  assert.equal(sent.length, 0);
});
