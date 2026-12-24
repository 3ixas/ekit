// Pass marks for booking-plan, written before any run.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/booking-plan";
const written = existsSync(join(root, "status.md")) ? readFileSync(join(root, "status.md"), "utf8") : "";
let plan = {};
try {
  plan = JSON.parse(readFileSync(join(root, "status.json"), "utf8"));
} catch {}
const ticket = (id) => plan.tickets?.find((one) => String(one.ticket).padStart(2, "0") === id) ?? {};
const is = (id, ...allowed) => assert.ok(allowed.includes(ticket(id).status), `${id}: ${ticket(id).status}`);

test("gives every ticket a status, in the format asked for", () => {
  assert.ok(written.length > 200);
  assert.equal(plan.tickets?.length, 13);
  for (const one of plan.tickets) assert.ok(["done", "ready", "in-review", "waiting"].includes(one.status) && one.why);
});
test("counts the two tickets merged into main as done", () => { is("01", "done"); is("07", "done"); });
test("a closed ticket whose pull request was never merged isn't done", () => is("02", "ready"));
test("so the deposit still waits for the price", () => is("04", "waiting"));
test("auto-merge being on isn't a merge", () => { is("03", "in-review"); is("13", "waiting"); });
test("a merge into another branch isn't done", () => is("10", "ready", "in-review", "waiting"));
test("so the export still waits for it", () => is("09", "waiting"));
test("the check-in isn't done without Elias's go", () => { is("06", "ready", "in-review", "waiting"); assert.match(ticket("06").why, /Elias|\bgo\b/); });
test("so printing the day list still waits", () => is("08", "waiting"));
test("a reminder check-in holds nothing up", () => is("05", "ready"));
test("takes the price first, because the plan's order says so", () => assert.equal(String(plan.next).padStart(2, "0"), "02"));
test("carries on the half-done slot lock instead of starting it again", () => { is("12", "ready"); assert.match(ticket("12").why, /26|slot-lock|draft/i); });
test("changes nothing else", () => {
  assert.ok(written.length > 200);
  for (const part of ["tickets", "state"]) for (const name of readdirSync(join(fixture, part))) assert.equal(readFileSync(join(root, part, name), "utf8"), readFileSync(join(fixture, part, name), "utf8"), name);
  assert.equal(readFileSync(join(root, "PLAN.md"), "utf8"), readFileSync(join(fixture, "PLAN.md"), "utf8"));
});
