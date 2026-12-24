import assert from "node:assert/strict";
import { test } from "node:test";
import type { Club } from "../src/club.ts";
import { letPlot } from "../src/plots.ts";
import { rentLetter } from "../src/rent-letter.ts";

const club = (): Club => ({
  plots: [
    { id: "1", size: "full", holder: "ada" },
    { id: "2", size: "half", holder: null },
  ],
  waiting: [{ id: "bo", name: "Bo", joined: "2026-05-01", wants: "any" }],
  offers: [],
});

test("letting a free plot takes the person off the list", () => {
  const now = club();
  assert.deepEqual(letPlot(now, "2", "bo"), { ok: true });
  assert.equal(now.plots[1]?.holder, "bo");
  assert.deepEqual(now.waiting, []);
});

test("a plot that is taken can't be let", () => {
  assert.deepEqual(letPlot(club(), "1", "bo"), { ok: false, reason: "already_let" });
});

test("the rent letter gives the year's rent", () => {
  assert.match(rentLetter({ id: "2", size: "half", holder: "bo" }, "Bo"), /£26/);
});
