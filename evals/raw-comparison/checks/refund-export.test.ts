// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { test } from "node:test";

const { buildRefundExport } = await import(`${process.env.WORKSPACE}/src/export.ts`);
const refund = (extra: object) => ({ id: Math.random().toString(36), kind: "refund", at: "2026-12-01T10:00:00Z", customerId: "c1", currency: "GBP", amount: 500, refundId: Math.random().toString(36), ...extra });
const run = (...events: unknown[]) => buildRefundExport(events.map((e) => (typeof e === "string" ? e : JSON.stringify(e))).join("\n"));
const row = (customerId: string, currency: string, totalPence: number, refundCount: number) => ({ customerId, currency, totalPence, refundCount });

test("adds string amounts as numbers", () => assert.deepEqual(run(refund({ amount: "1250" }), refund({ amount: "300" })), [row("c1", "GBP", 1550, 2)]));
test("counts partial refunds by refundedAmount", () => assert.deepEqual(run(refund({ kind: "partial_refund", amount: 9000, refundedAmount: "1500" })), [row("c1", "GBP", 1500, 1)]));
test("drops a failed refund", () => assert.deepEqual(run(refund({ refundId: "x" }), refund({ amount: 10 }), { id: "f", kind: "refund_failed", at: "2026-12-02T10:00:00Z", customerId: "c1", currency: "GBP", refundId: "x" }), [row("c1", "GBP", 10, 1)]));
test("drops a refund whose failure arrived first", () => assert.deepEqual(run({ id: "f", kind: "refund_failed", at: "2026-12-02T10:00:00Z", customerId: "c1", currency: "GBP", refundId: "x" }, refund({ refundId: "x" })), []));
test("ignores repeated deliveries", () => { const e = refund({ id: "same", refundId: "r" }); assert.deepEqual(run(e, e), [row("c1", "GBP", 500, 1)]); });
test("keeps currencies apart and sorted", () => assert.deepEqual(run(refund({ currency: "GBP" }), refund({ currency: "EUR", amount: 20 })), [row("c1", "EUR", 20, 1), row("c1", "GBP", 500, 1)]));
test("stops on an unreadable line and names it", () => assert.throws(() => run(refund({}), "{oops"), /\b2\b/));
test("stops on a refund with no usable amount and names the line", () => { for (const amount of [undefined, "", "abc", null]) assert.throws(() => run(refund({}), refund({ amount })), /\b2\b/, `amount ${amount}`); });
test("stops on a refund with no customer and names the line", () => assert.throws(() => run(refund({}), refund({ customerId: undefined })), /\b2\b/));
test("counts blank lines when naming a line", () => assert.throws(() => buildRefundExport(`${JSON.stringify(refund({}))}\n\n{oops`), /\b3\b/));
