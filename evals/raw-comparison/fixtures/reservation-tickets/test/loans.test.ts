import assert from "node:assert/strict";
import { test } from "node:test";
import { borrow, giveBack } from "../src/loans.ts";
import type { Loan, Store } from "../src/store.ts";

function memory(): Store {
  let loan: Loan | null = null;
  return {
    tool: async (code) => ({ code, name: "Drill", onHold: false }),
    openLoan: async () => loan,
    addLoan: async (next) => void (loan = next),
    closeLoan: async () => void (loan = null),
    setDue: async (_, dueAt) => void (loan && (loan = { ...loan, dueAt })),
    addToOutbox: async () => {},
  };
}
const member = { id: "m1", name: "Ade", email: "ade@example.org", volunteer: false };

test("a tool can be borrowed once until it comes back", async () => {
  const store = memory();
  assert.equal(await borrow(store, member, "D1", new Date()), "borrowed");
  assert.equal(await borrow(store, member, "D1", new Date()), "out");
  assert.equal(await giveBack(store, "D1", new Date()), "returned");
  assert.equal(await borrow(store, member, "D1", new Date()), "borrowed");
});
