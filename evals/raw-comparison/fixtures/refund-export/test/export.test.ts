import assert from "node:assert/strict";
import { test } from "node:test";
import { buildRefundExport } from "../src/export.ts";

test("adds up a customer's refunds", () => {
  const text = [
    { id: "e1", kind: "refund", at: "2026-12-01T10:00:00Z", customerId: "c1", currency: "GBP", amount: 500, refundId: "r1" },
    { id: "e2", kind: "payment", at: "2026-12-01T11:00:00Z", customerId: "c1", currency: "GBP", amount: 900 },
    { id: "e3", kind: "refund", at: "2026-12-02T10:00:00Z", customerId: "c1", currency: "GBP", amount: 250, refundId: "r2" },
  ].map((event) => JSON.stringify(event)).join("\n");
  assert.deepEqual(buildRefundExport(text), [{ customerId: "c1", currency: "GBP", totalPence: 750, refundCount: 2 }]);
});
