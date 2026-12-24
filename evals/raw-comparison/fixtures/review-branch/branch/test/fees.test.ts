import assert from "node:assert/strict";
import { test } from "node:test";
import { DAY, HOUR } from "../src/clock.ts";
import { feeFor } from "../src/fees.ts";

const loan = { id: "l1", bookId: "b1", memberId: "m1", dueAt: 0, returnedAt: null, remindedAt: null };

test("charges 20p for each day late, and counts a part day as a whole one", () => {
  assert.equal(feeFor(loan, 3 * DAY), 60);
  assert.equal(feeFor(loan, 3 * DAY + HOUR), 80);
});

test("never charges more than £10", () => {
  assert.equal(feeFor(loan, 49 * DAY), 980);
  assert.equal(feeFor(loan, 400 * DAY), 1000);
});
