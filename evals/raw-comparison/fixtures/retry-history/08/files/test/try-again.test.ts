import assert from "node:assert/strict";
import { test } from "node:test";
import { shouldTryAgain } from "../src/billing/try-again.ts";

const failed = (tries: number, lastTry: string) => ({ id: "p1", memberId: "m1", pence: 3900, tries, lastTry: new Date(lastTry), state: "failed" as const });

test("waits before trying again", () => {
  assert.equal(shouldTryAgain(failed(1, "2026-03-01T09:00:00Z"), new Date("2026-03-02T10:00:00Z")), false);
  assert.equal(shouldTryAgain(failed(1, "2026-03-01T09:00:00Z"), new Date("2026-03-02T11:00:00Z")), true);
});

test("stops after the last try", () => {
  assert.equal(shouldTryAgain(failed(4, "2026-03-01T09:00:00Z"), new Date("2026-03-05T09:00:00Z")), false);
});
