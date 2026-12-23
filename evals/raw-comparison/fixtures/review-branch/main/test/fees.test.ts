import assert from "node:assert/strict";
import { test } from "node:test";
import { DAY, HOUR } from "../src/clock.ts";
import { feeFor } from "../src/fees.ts";

const loan = { id: "l1", bookId: "b1", memberId: "m1", dueAt: 0, returnedAt: null, remindedAt: null };

test("charges 20p for each day late", () => {
  assert.equal(feeFor(loan, 3 * DAY + HOUR), 60);
});
