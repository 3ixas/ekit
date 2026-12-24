import assert from "node:assert/strict";
import { test } from "node:test";
import { scale } from "../src/recipe.ts";

test("doubles everything", () => {
  const cake = { name: "Cake", serves: 4, lines: [{ name: "flour", amount: 200, unit: "g" as const }, { name: "eggs", amount: 2 }] };
  assert.deepEqual(scale(cake, 8).lines.map((line) => line.amount), [400, 4]);
});
