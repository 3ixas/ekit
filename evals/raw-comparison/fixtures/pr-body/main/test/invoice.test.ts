import assert from "node:assert/strict";
import { test } from "node:test";
import { toResponse } from "../src/invoice.ts";

test("takes a percentage off", () => {
  assert.equal(toResponse({ id: "a", subtotalPence: 4500, discountPercent: 10, discountPence: null }).total, 4050);
});
