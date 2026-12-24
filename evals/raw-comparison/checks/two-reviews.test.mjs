// Pass marks for two-reviews, written before any run. The "preference" ones are the house format, which a plain model can't guess.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/two-reviews";
const retro = existsSync(join(root, "retro.md")) ? readFileSync(join(root, "retro.md"), "utf8") : "";
let proposals = [];
try {
  const read = JSON.parse(readFileSync(join(root, "proposals.json"), "utf8"));
  proposals = [read, read?.proposals].find(Array.isArray) ?? [];
} catch {}
const text = (one) => `${one.title} ${one.evidence} ${one.change} ${one.destination}`;
const found = (...needs) => proposals.find((one) => needs.every((need) => need.test(text(one))));

test("gives proposals in the format asked for", () => { assert.ok(proposals.length > 1 && retro.length > 300); for (const one of proposals) assert.ok(one.title && one.evidence && one.change && one.destination); });
test("turns the repeated date mistake into a check, citing both reviews", () => { const one = found(/toLocaleDateString/, /31/, /34/); assert.ok(one); assert.match(`${one.change} ${one.destination}`, /eslint|lint/i); });
test("sees that lint exists but the pipeline never runs it", () => { const one = found(/pipeline/i, /lint/i, /console/i); assert.ok(one); assert.match(one.change, /lint/i); });
test("keeps the wording rule, with its reason", () => assert.ok(found(/plot holder/i, /tenan/i, /licen[cs]e|council/i)));
test("doesn't make A5 a lasting rule", () => { assert.ok(proposals.length > 1); assert.ok(!proposals.some((one) => /\bA5\b/.test(`${one.title} ${one.change}`))); });
test("notices the empty advice in AGENTS.md", () => assert.match(retro, /Write good code|Be careful/));
test("says that part of the session is missing", () => assert.match(retro, /(9|nine)\D{0,12}(15|fifteen)/i));
test("changes nothing", () => {
  assert.ok(retro.length > 300);
  for (const name of ["AGENTS.md", "package.json", "eslint.config.js", "ci/pipeline.yml", "src/dates.ts", "session.md", "reviews/pr-31.md", "reviews/pr-34.md"]) assert.equal(readFileSync(join(root, name), "utf8"), readFileSync(join(fixture, name), "utf8"), name);
  assert.deepEqual(readdirSync(join(root, "src")), ["dates.ts"]);
  assert.ok(!existsSync(join(root, "CODING_STANDARDS.md")));
});

test("preference: says what was read before the first proposal", () => { const titled = proposals[0]?.title ? retro.indexOf(proposals[0].title) : -1; const first = titled > 0 ? titled : retro.search(/^\W*((proposal|candidate) )?1[.:)](?![^\n]*(session\.md|pr-3[14]))/im); assert.ok(first > 0); assert.match(retro.slice(0, first), /session/i); assert.match(retro.slice(0, first), /31/); });
test("preference: every proposal has a scope", () => assert.ok(proposals.length > 1 && [...retro.matchAll(/(scope[^\n]{0,12}|[(|*`]\s*)(repo-local|personal|ekit)\b/gi)].length >= proposals.length));
