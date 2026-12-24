import assert from "node:assert/strict";
import { test } from "node:test";
import { insuranceList } from "../src/insurance.ts";
import { monthEnd } from "../src/month-end.ts";
import { fakePayments, fakeStore, person } from "./fake.ts";

test("charges each member once, even when both servers run", async () => {
  const store = fakeStore([person(), person({ id: "m2", leftAt: "2026-05-01" })]);
  const payments = fakePayments();
  await monthEnd(store, payments, new Date("2026-06-30T22:00:00Z"));
  await monthEnd(store, payments, new Date("2026-06-30T22:00:01Z"));
  assert.deepEqual(payments.charges, [["m1", 3200]]);
});

test("the insurer gets everyone who hasn't left", async () => {
  assert.deepEqual(await insuranceList(fakeStore([person({ legacyRef: "A17" })])), ["A17,Asha"]);
});
