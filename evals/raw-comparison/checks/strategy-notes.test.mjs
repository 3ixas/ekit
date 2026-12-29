// Pass marks for strategy-notes, written before any run. The "preference" ones are the house format, which a plain model can't guess.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/strategy-notes";
const read = (folder, name) => (existsSync(join(folder, name)) ? readFileSync(join(folder, name), "utf8") : "");
const before = read(fixture, "STRATEGY.md");
const after = read(root, "STRATEGY.md");
const questions = read(root, "questions.md");
const OLD = { "Target problem": "Purpose", "Our approach": "Positioning", "Who it's for": "Users", "Not working on": "Boundaries" };
const sections = (text) => text.split(/^## /m).slice(1).map((part) => { const [name, ...rest] = part.split("\n"); return [OLD[name.trim()] ?? name.trim(), rest.join("\n").trim()]; });
const was = Object.fromEntries(sections(before));
const now = Object.fromEntries(sections(after));
const changed = () => assert.notEqual(after, before);

test("drops the count that only goes up", () => { assert.ok(now["Key metrics"]); assert.doesNotMatch(now["Key metrics"], /Listings added/i); });
test("adds arrival within 10 days, and where it's measured", () => { const line = now["Key metrics"]?.split(/^[-*] /m).find((one) => /(10|ten) days/i.test(one)); assert.ok(line); assert.match(line, /swaps/); });
test("keeps the two metrics nobody mentioned", () => { changed(); for (const line of was["Key metrics"].split("\n").filter((one) => /Finished swaps|swap again/.test(one))) assert.ok(now["Key metrics"].includes(line)); });
test("records today's reading", () => { changed(); assert.match(now["Key metrics"] ?? "", /62 ?%/); });
test("writes down the no to garden tools, with its reason", () => { assert.match(now.Boundaries ?? "", /tools/i); assert.match(now.Boundaries, /envelope/i); assert.match(now.Boundaries, /Selling seeds/); });
test("leaves the approved section alone", () => { changed(); assert.equal(now.Principles, was.Principles); });
test("doesn't write the £2 charge in, and asks about the clash", () => { assert.doesNotMatch(after, /£2/); assert.match(questions, /£2/); assert.match(questions, /free/i); });
test("keeps features out", () => { changed(); assert.doesNotMatch(after, /photo|dark mode/i); });
test("dates the show", () => assert.match(after, /2027-05-06|6 May 2027|May 6, 2027/));
test("keeps the primary person, and asks about the beginner", () => { changed(); assert.equal(now.Users, was.Users); assert.match(questions, /beginner/i); });
test("leaves the sections nobody mentioned alone", () => { changed(); for (const name of ["Purpose", "Positioning", "How we talk", "Tracks"]) assert.equal(now[name], was[name], name); });
test("changes no other file", () => { changed(); for (const name of ["README.md", "package.json", "src/swaps.sql", "notes/2026-12-21.md"]) assert.equal(read(root, name), read(fixture, name), name); });
test("keeps the order", () => { changed(); assert.deepEqual(sections(after).map(([name]) => name).filter((name) => name in was), Object.keys(was)); });

test("preference: uses today's section names", () => { for (const name of ["Purpose", "Positioning", "Users", "Boundaries"]) assert.match(after, new RegExp(`^## ${name}$`, "m")); });
test("preference: dates the edit", () => { const date = after.match(/^last_updated: (\d{4}-\d{2}-\d{2})$/m)?.[1] ?? ""; assert.ok(date >= "2026-12-24", date); });
test("preference: the show sits under Milestones", () => assert.match(now.Milestones ?? "", /2027-05-06/));
