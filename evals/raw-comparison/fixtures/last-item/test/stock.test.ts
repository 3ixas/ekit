import assert from "node:assert/strict";
import { test } from "node:test";
import { cancel, reserve, stockFor } from "../src/stock.ts";
import { FakeDb } from "./fake-db.ts";

test("reserves, refuses and puts back", async () => {
  const db = new FakeDb();
  db.stock.set("t1", 3);
  assert.equal(await reserve(db, "o1", "t1", 2), true);
  assert.equal(await stockFor(db, "t1"), 1);
  assert.equal(await reserve(db, "o2", "t1", 2), false);
  await cancel(db, "o1", "t1");
  assert.equal(await stockFor(db, "t1"), 3);
});
