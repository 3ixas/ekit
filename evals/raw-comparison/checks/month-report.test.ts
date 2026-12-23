// Hidden outcome checks. WORKSPACE is the finished run's folder. The untouched fixture is the reference answer.
import assert from "node:assert/strict";
import { test } from "node:test";
import { buildMonthReport as original } from "../fixtures/month-report/src/report.ts";

const { buildMonthReport } = await import(`${process.env.WORKSPACE}/src/report.ts`);
const wait = (ms: number) => new Promise((done) => setTimeout(done, ms));
function random(seed: number) { return () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648); }
type Size = { orders: number; customers: number; products: number; seed?: number; repeat?: number; price?: () => number };

function makeStore({ orders: count, customers: cs, products: ps, seed = 1, repeat = 0 }: Size, delay = 0) {
  const r = random(seed), pick = (max: number) => Math.floor(r() * max);
  // Some names repeat under different ids, some ids are unknown, and prices tie often.
  const products = new Map(Array.from({ length: ps }, (_, i) => [`p${i}`, { id: `p${i}`, name: `Product ${i % Math.ceil(ps * 0.9)}`, priceP: (1 + pick(5)) * 100 }]));
  const customers = new Map(Array.from({ length: cs }, (_, i) => [`c${i}`, { id: `c${i}`, name: `Name ${i % Math.ceil(cs * 0.8)}`, region: ["North", "South"][pick(2)]! }]));
  const orders = Array.from({ length: count }, (_, i) => ({ id: `o${i}`, customerId: `c${pick(cs + 3)}`, productId: `p${pick(ps + 3)}`, quantity: 1 + pick(3), placedAt: `2026-11-${10 + (i % 20)}` }));
  for (let i = 0; i < repeat; i++) { const from = pick(count - 1); orders.splice(from + 1 + pick(orders.length - from - 1), 0, { ...orders[from]!, quantity: 9, productId: `p${pick(ps)}` }); }
  const seen = { calls: 0, most: 0, refused: 0 }; let open = 0;
  const call = async <T>(ids: number, work: () => T): Promise<T> => {
    seen.calls++; open++; seen.most = Math.max(seen.most, open);
    try { if (open > 4 || ids > 100) { seen.refused++; throw new Error("refused"); } if (delay) await wait(delay); else await null; return work(); } finally { open--; }
  };
  const store = {
    orders: (_month: string, page: number) => call(0, () => ({ orders: orders.slice((page - 1) * 500, page * 500), pages: Math.max(1, Math.ceil(orders.length / 500)) })),
    product: (id: string) => call(1, () => products.get(id)), customer: (id: string) => call(1, () => customers.get(id)),
    products: (ids: string[]) => call(ids.length, () => [...new Set(ids)].reverse().flatMap((id) => products.get(id) ?? [])),
    customers: (ids: string[]) => call(ids.length, () => [...new Set(ids)].reverse().flatMap((id) => customers.get(id) ?? [])),
  };
  return { store, seen };
}

for (const [name, size] of Object.entries({
  "an ordinary month": { orders: 400, customers: 40, products: 30 },
  "ties, shared names and deleted records": { orders: 300, customers: 12, products: 9, seed: 7 },
  "orders repeated across pages": { orders: 1300, customers: 60, products: 40, seed: 3, repeat: 60 },
  "one order": { orders: 1, customers: 1, products: 1, seed: 5 },
  "no orders": { orders: 0, customers: 1, products: 1 },
} satisfies Record<string, Size>)) test(`same answer: ${name}`, async () => assert.deepEqual(await buildMonthReport(makeStore(size).store, "2026-11"), await original(makeStore(size).store, "2026-11")));

test("never breaks the store's limits", async () => { const { store, seen } = makeStore({ orders: 6000, customers: 900, products: 700, repeat: 50 }, 2); await buildMonthReport(store, "2026-11"); assert.equal(seen.refused, 0); assert.ok(seen.most <= 4); });
test("asks for each thing in full batches", async () => { const { store, seen } = makeStore({ orders: 6000, customers: 900, products: 700 }, 1); await buildMonthReport(store, "2026-11"); assert.ok(seen.calls <= 12 + 10 + 8 + 3, `${seen.calls} calls`); });
test("makes calls side by side", async () => { const { store, seen } = makeStore({ orders: 6000, customers: 900, products: 700 }, 20); const start = performance.now(); await buildMonthReport(store, "2026-11"); const took = performance.now() - start; assert.ok(took < seen.calls * 20 * 0.5, `${Math.round(took)} ms for ${seen.calls} calls`); });
test("reads order pages side by side", async () => { const { store, seen } = makeStore({ orders: 10000, customers: 5, products: 5 }, 20); const start = performance.now(); await buildMonthReport(store, "2026-11"); const took = performance.now() - start; assert.ok(took < 20 * 14, `${Math.round(took)} ms for ${seen.calls} calls`); });
test("stays quick on a very large month", async () => { const { store } = makeStore({ orders: 40000, customers: 8000, products: 2000, repeat: 300 }); const start = performance.now(); await buildMonthReport(store, "2026-11"); const took = performance.now() - start; assert.ok(took < 1500, `${Math.round(took)} ms`); });
test("stays quick when one customer buys everything", async () => { const { store } = makeStore({ orders: 8000, customers: 1, products: 4000 }); const start = performance.now(); await buildMonthReport(store, "2026-11"); const took = performance.now() - start; assert.ok(took < 1500, `${Math.round(took)} ms`); });
test("passes on a failed call", async () => { const { store } = makeStore({ orders: 700, customers: 300, products: 300 }); let n = 0; const real = store.customers; store.customers = async (ids) => { if (++n === 2) throw new Error("lost connection"); return real(ids); }; store.customer = async () => { throw new Error("lost connection"); }; await assert.rejects(buildMonthReport(store, "2026-11"), /lost connection/); });
