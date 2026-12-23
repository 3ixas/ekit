// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { test } from "node:test";
import { FakeDb } from "../fixtures/last-item/test/fake-db.ts";

const { cancel, reserve, stockFor } = await import(`${process.env.WORKSPACE}/src/stock.ts`);
let n = 0;
const setup = (count: number) => { const db = new FakeDb(), sku = `sku-${++n}`; db.stock.set(sku, count); return { db, sku, left: () => db.stock.get(sku) }; };
const settle = async (work: Promise<unknown>) => { try { return await work; } catch { return "threw"; } };

test("sells the last item once", async () => {
  const { db, sku, left } = setup(1); const got = await Promise.all(["a", "b", "c"].map((o) => reserve(db, o, sku, 1)));
  assert.equal(got.filter(Boolean).length, 1); assert.equal(left(), 0);
});
test("sells the last item once when the page was already cached", async () => {
  const { db, sku, left } = setup(1); await stockFor(db, sku); const got = await Promise.all(["a", "b"].map((o) => reserve(db, o, sku, 1)));
  assert.equal(got.filter(Boolean).length, 1); assert.equal(left(), 0);
});
test("never sells from an old cached count", async () => { const { db, sku, left } = setup(5); await stockFor(db, sku); db.stock.set(sku, 1); assert.equal(await reserve(db, "a", sku, 2), false); assert.equal(left(), 1); });
test("sells what is there even if the cached count is too low", async () => { const { db, sku } = setup(1); await stockFor(db, sku); db.stock.set(sku, 5); assert.equal(await reserve(db, "a", sku, 3), true); });
test("a slow page load can't bring back an old count", async () => {
  const { db, sku } = setup(5); const real = db.readStock.bind(db); let go!: () => void; const gate = new Promise<void>((r) => (go = r)); let first = true;
  db.readStock = async (s) => { const value = await real(s); if (first) { first = false; await gate; } return value; };
  const page = stockFor(db, sku); await new Promise((r) => setTimeout(r, 10));
  const sale = reserve(db, "a", sku, 2); await new Promise((r) => setTimeout(r, 20)); go(); await page; assert.equal(await sale, true);
  assert.equal(await stockFor(db, sku), 3);
});
test("a page load during the write can't keep an old count", async () => {
  const { db, sku } = setup(5); const sale = reserve(db, "a", sku, 2);
  for (let i = 0; i < 12; i++) { void stockFor(db, sku); await new Promise((r) => setImmediate(r)); }
  await sale; assert.equal(await stockFor(db, sku), 3);
});
test("keeps a zero in the cache", async () => { const { db, sku } = setup(0); let reads = 0; const real = db.readStock.bind(db); db.readStock = (s) => { reads++; return real(s); }; await stockFor(db, sku); await stockFor(db, sku); assert.equal(reads, 1); });
test("still caches the page", async () => { const { db, sku } = setup(4); let reads = 0; const real = db.readStock.bind(db); db.readStock = (s) => { reads++; return real(s); }; await stockFor(db, sku); await stockFor(db, sku); assert.equal(reads, 1); });
test("asking again for the same order takes stock once", async () => { const { db, sku, left } = setup(5); assert.equal(await reserve(db, "a", sku, 2), true); assert.equal(await reserve(db, "a", sku, 2), true); assert.equal(left(), 3); });
test("asking again still succeeds when the first try took the last item", async () => { const { db, sku, left } = setup(1); await reserve(db, "a", sku, 1); assert.equal(await reserve(db, "a", sku, 1), true); assert.equal(left(), 0); });
test("two tries at once for one order take stock once", async () => { const { db, sku, left } = setup(5); await Promise.all([reserve(db, "a", sku, 2), reserve(db, "a", sku, 2)]); assert.equal(left(), 3); });
test("cancelling twice, or an unknown order, puts nothing extra back", async () => {
  const { db, sku, left } = setup(3); await reserve(db, "a", sku, 2); await cancel(db, "a", sku); await settle(cancel(db, "a", sku)); await settle(cancel(db, "nobody", sku)); assert.equal(left(), 3);
});
test("cancelling during other sales loses nothing", async () => {
  const { db, sku, left } = setup(5); await reserve(db, "a", sku, 2); await Promise.all([cancel(db, "a", sku), reserve(db, "b", sku, 1), reserve(db, "c", sku, 1)]); assert.equal(left(), 3);
});
test("the page is right after a cancel", async () => { const { db, sku } = setup(3); await reserve(db, "a", sku, 2); await stockFor(db, sku); await cancel(db, "a", sku); assert.equal(await stockFor(db, sku), 3); });
test("a refused order can try again once stock returns", async () => { const { db, sku, left } = setup(1); assert.equal(await reserve(db, "a", sku, 2), false); db.stock.set(sku, 4); assert.equal(await reserve(db, "a", sku, 2), true); assert.equal(left(), 2); });
