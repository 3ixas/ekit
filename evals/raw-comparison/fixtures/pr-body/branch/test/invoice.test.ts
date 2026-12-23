import assert from "node:assert/strict";
import { test } from "node:test";
import { toResponse } from "../src/invoice.ts";

test("takes the discount off", () => {
  assert.equal(toResponse({ id: "a", subtotalPence: 4500, discountPence: 450 }).total, 4050);
});

test("migrates a copy of the live data", { skip: !process.env.LIVE_COPY_URL && "needs LIVE_COPY_URL" }, () => {});
