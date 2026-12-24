import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { fits, loadVans, type Parcel } from "../src/load.ts";

for (const name of readdirSync("cases")) {
  const parcels = JSON.parse(readFileSync(`cases/${name}`, "utf8")) as Parcel[];
  test(`${name} keeps every rule`, () => {
    const started = performance.now();
    const vans = loadVans(parcels);
    assert.ok(performance.now() - started < 2000);
    assert.ok(vans.every(fits));
    assert.deepEqual(vans.flat().map((one) => one.id).sort(), parcels.map((one) => one.id).sort());
    for (const customer of new Set(parcels.map((one) => one.customer))) assert.equal(vans.filter((van) => van.some((one) => one.customer === customer)).length, 1);
  });
}
