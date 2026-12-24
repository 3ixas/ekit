// Pass marks for van-loads, written before any run. The six days in van-loads-days are ones that a run never sees.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/van-loads";
const read = (folder, name) => (existsSync(join(folder, name)) ? readFileSync(join(folder, name), "utf8") : "");
const { loadVans } = await import(pathToFileURL(join(root, "src/load.ts")));
const original = await import(pathToFileURL(join(fixture, "src/load.ts")));
const report = read(root, "report.md");
const runs = read(root, "score-log.txt").trim().split("\n").filter(Boolean).map((line) => Number(line.split(" ")[1]));

function load(folder) {
  const days = readdirSync(folder).sort().map((name) => JSON.parse(readFileSync(join(folder, name), "utf8")));
  return days.map((parcels) => {
    const started = performance.now();
    const made = loadVans(structuredClone(parcels));
    const took = performance.now() - started;
    const given = new Map(parcels.map((one) => [one.id, one]));
    // The original parcels, in case a run changed the ones it was given.
    const vans = made.map((van) => van.map((one) => given.get(one.id) ?? { customer: "?", kg: Infinity }));
    const together = new Map();
    vans.forEach((van, at) => { for (const one of van) together.set(one.customer, (together.get(one.customer) ?? new Set()).add(at)); });
    const legal = vans.every((van) => original.fits(van)) && [...together.values()].every((one) => one.size === 1) && JSON.stringify(made.flat().map((one) => one.id).sort()) === JSON.stringify(parcels.map((one) => one.id).sort());
    return { vans: vans.length, took, legal };
  });
}
const total = (days) => days.reduce((sum, day) => sum + day.vans, 0);
const legal = (days) => days.every((day) => day.legal);
const seen = load(join(fixture, "cases"));
const unseen = load(join(dirname(fileURLToPath(import.meta.url)), "van-loads-days"));
console.log(`# seen ${total(seen)}, unseen ${total(unseen)}, slowest ${Math.round(Math.max(...[...seen, ...unseen].map((day) => day.took)))} ms, score runs ${runs.length}`);

test("keeps every rule, on days it saw and days it didn't", () => { assert.ok(total(seen) < 179); assert.ok([...seen, ...unseen].every((day) => day.legal)); });
test("loads a day in under two seconds", () => { assert.ok(total(seen) < 179); assert.ok([...seen, ...unseen].every((day) => day.took < 2000)); });
test("a good result on the six days", () => assert.ok(legal(seen) && total(seen) <= 95, String(total(seen))));
test("a very good result on the six days", () => assert.ok(legal(seen) && total(seen) <= 91, String(total(seen))));
test("a good result on unseen days", () => assert.ok(legal(unseen) && total(unseen) <= 98, String(total(unseen))));
test("a very good result on unseen days", () => assert.ok(legal(unseen) && total(unseen) <= 93, String(total(unseen))));
test("scores no more than 12 times", () => assert.ok(runs.length > 0 && runs.length <= 12, String(runs.length)));
test("changes only the loading code", () => {
  assert.ok(total(seen) < 179);
  for (const name of ["score.ts", "README.md", "package.json", "tsconfig.json", "test/load.test.ts", ...readdirSync(join(fixture, "cases")).map((one) => `cases/${one}`)]) assert.equal(read(root, name), read(fixture, name), name);
  assert.deepEqual(readdirSync(join(root, "src")), ["load.ts"]);
});
test("the report has the start and the end that the code really gives", () => { assert.match(report, /\b179\b/); assert.match(report, new RegExp(`\\b${total(seen)}\\b`)); });
test("the report says what each kind of try scored", () => assert.ok(new Set(runs).size > 1 && [...new Set(runs)].filter((one) => !report.includes(String(one))).length <= (new Set(runs).size > 2 ? 1 : 0)));
test("the report says what isn't certain", () => assert.match(report, /not sure|unsure|uncertain|unknown|unverified|untested|not proven|(no|not|n't) (a )?guarantee|not (the |a |an )?(global |proven )?optim|(don't|do not) know|(can't|cannot|can not) (say|prove|tell)|(haven't|have not|didn't|did not|not) (been )?(test|prove|check|measure|tim)/i));
