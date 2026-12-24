import assert from "node:assert/strict";
import { test } from "node:test";
import { hasRoom, isOpen } from "../src/classes.ts";

const item = { id: "c1", capacity: 1, startsAt: 1_000, places: [] };

test("has room until every place is taken", () => {
  assert.equal(hasRoom(item), true);
  assert.equal(hasRoom({ ...item, places: [{ memberId: "a", bookedAt: 1 }] }), false);
});

test("closes when the class starts", () => {
  assert.equal(isOpen(item, 999), true);
  assert.equal(isOpen(item, 1_000), false);
});
