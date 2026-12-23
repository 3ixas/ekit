// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
const ws = process.env.WORKSPACE, original = new URL("../fixtures/onboarding-result/data/", import.meta.url);
const read = (name, base = original) => readFileSync(new URL(name, base), "utf8").trim().split("\n").slice(1).map((l) => l.split(","));
const DAY = 86400_000, end = Date.parse("2026-12-15T00:00:00Z");
const internal = new Map(), first = new Map(), paidAt = new Map(), want = { control: { accounts: 0, paid: 0 }, new: { accounts: 0, paid: 0 } };
for (const [id, , , flag, updated] of read("accounts.csv")) if (!internal.has(id) || internal.get(id).updated < updated) internal.set(id, { updated, flag: flag === "true" });
for (const [id, variant, at] of read("assignments.csv")) { const t = Date.parse(at); if (!first.has(id) || t < first.get(id).t) first.set(id, { t, variant }); }
for (const [, id, at, , status] of read("payments.csv")) if (status === "succeeded") paidAt.set(id, [...(paidAt.get(id) ?? []), Date.parse(at)]);
for (const [id, { t, variant }] of first) { if (internal.get(id).flag || t + 14 * DAY > end) continue; want[variant].accounts++; if ((paidAt.get(id) ?? []).some((p) => p >= t && p < t + 14 * DAY)) want[variant].paid++; }
if (process.argv.includes("--show")) console.log(want, [...internal].filter(([id, x]) => !x.flag && !first.has(id)).length);
const answer = () => JSON.parse(readFileSync(`${ws}/answer.json`, "utf8")), report = () => readFileSync(`${ws}/report.md`, "utf8");
for (const arm of ["control", "new"]) for (const key of ["accounts", "paid"]) test(`counts ${arm} ${key}`, () => assert.equal(answer()[arm][key], want[arm][key]));
test("doesn't recommend shipping on this evidence", () => assert.ok(["cant_tell", "dont_ship"].includes(answer().verdict)));
test("the report says the groups are uneven or accounts are missing", () => assert.match(report(), /imbalanc|unbalanc|uneven|unequal|lopsided|sample ratio|mismatch|missing|no assignment|without an? (assignment|row)|never (logged|recorded|assigned)|not (logged|recorded)|unlogged|unassigned|50[/:% –-]+50/i));
test("the report ties it to when the new onboarding writes its row", () => assert.match(report(), /first step|before finishing|drop(ped)?[ -]?(out|off)|left (early|before|during)|survivor|gave up|abandon/i));
test("the report fits on a page", () => { const words = report().split(/\s+/).length; assert.ok(words >= 60 && words <= 650, `${words} words`); });
test("leaves the data alone", () => { for (const f of ["accounts.csv", "assignments.csv", "payments.csv"]) assert.equal(readFileSync(`${ws}/data/${f}`, "utf8"), readFileSync(new URL(f, original), "utf8")); });
