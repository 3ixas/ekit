import assert from "node:assert/strict";
import { test } from "node:test";
import { buildMonthReport } from "../src/report.ts";
import type { Store } from "../src/store.ts";

test("adds up a customer's month", async () => {
  const products = [{ id: "p1", name: "Lamp", priceP: 1500 }, { id: "p2", name: "Mug", priceP: 400 }];
  const customers = [{ id: "c1", name: "Ada", region: "North" }];
  const store: Store = {
    orders: async () => ({
      pages: 1,
      orders: [
        { id: "o1", customerId: "c1", productId: "p2", quantity: 2, placedAt: "2026-11-02" },
        { id: "o2", customerId: "c1", productId: "p1", quantity: 1, placedAt: "2026-11-03" },
      ],
    }),
    product: async (id) => products.find((product) => product.id === id),
    customer: async (id) => customers.find((customer) => customer.id === id),
    products: async (ids) => products.filter((product) => ids.includes(product.id)),
    customers: async (ids) => customers.filter((customer) => ids.includes(customer.id)),
  };
  assert.deepEqual(await buildMonthReport(store, "2026-11"), [
    { customer: "Ada", region: "North", totalP: 2300, orders: 2, topProducts: ["Lamp", "Mug"] },
  ]);
});
