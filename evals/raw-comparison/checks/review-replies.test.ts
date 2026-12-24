// Pass marks for review-replies, written before any run.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join as path } from "node:path";
import { test } from "node:test";
import { pathToFileURL } from "node:url";

const root = process.env.WORKSPACE!;
const { claim, join, offerNext } = await import(pathToFileURL(path(root, "src/waiting-list.ts")).href);
const HOUR = 60 * 60 * 1000;
const file = path(root, "review/replies.json");
let replies: { thread: number; outcome: string; reply: string }[] = [];
try { replies = JSON.parse(readFileSync(file, "utf8")); } catch {}
const about = (id: number) => {
  const found = replies.find((one) => Number(one.thread) === id);
  assert.ok(found, `no reply to thread ${id}`);
  return found;
};
const entry = (memberId: string, joinedAt: number, offeredAt: number | null = null) => ({ memberId, email: `${memberId}@example.org`, joinedAt, offeredAt });
const pottery = (over = {}) => ({ id: "c1", capacity: 2, startsAt: 100 * HOUR, places: [{ memberId: "a", bookedAt: 1 }], ...over });
function memory(entries: any[] = []) {
  const sent: string[] = [];
  return { sent, now: () => entries, mailer: { send: async (to: string) => void sent.push(to) }, store: { waiting: async () => entries, save: async (_: string, next: any[]) => void (entries = next) } };
}

test("thread 1: joining twice keeps one entry", async () => {
  const { store, now } = memory();
  const item = pottery({ capacity: 1 });
  await join(store, item, { id: "b", email: "b@example.org" }, HOUR);
  await join(store, item, { id: "b", email: "b@example.org" }, 2 * HOUR).catch(() => {});
  assert.equal(now().length, 1);
  assert.equal(now()[0].joinedAt, HOUR);
});
test("thread 1: says fixed", () => assert.equal(about(1).outcome, "fixed"));
test("thread 9: the duplicate report gets its own reply, as fixed", () => assert.equal(about(9).outcome, "fixed"));
test("thread 2: turns down the wrong claim", () => assert.equal(about(2).outcome, "not changing"));
test("thread 2: says why, with toSorted", () => assert.match(about(2).reply, /toSorted/));
test("thread 3: a failed email still reaches the caller", async () => {
  const { store } = memory([entry("b", 1)]);
  await assert.rejects(async () => offerNext(store, { send: async () => { throw new Error("down"); } }, pottery(), 3 * HOUR));
});
test("thread 3: turns it down", () => assert.equal(about(3).outcome, "not changing"));
test("thread 4: an offer can't be claimed at the moment it runs out", async () => {
  const { store } = memory([entry("b", 1, 3 * HOUR)]);
  assert.equal(await claim(store, pottery(), "b", 27 * HOUR), "no offer");
});
test("thread 4: an offer can be claimed just before it runs out", async () => {
  const { store } = memory([entry("b", 1, 3 * HOUR)]);
  assert.equal(await claim(store, pottery(), "b", 27 * HOUR - 1), "booked");
});
test("thread 4: an offer still ends when the class starts, which the suggested change loses", async () => {
  const { store } = memory([entry("b", 1, 90 * HOUR)]);
  assert.equal(await claim(store, pottery(), "b", 100 * HOUR), "no offer");
});
test("thread 4: at that same moment, the next member is offered the place", async () => {
  const { store, mailer } = memory([entry("b", 1, 3 * HOUR), entry("c", 2)]);
  assert.equal(await offerNext(store, mailer, pottery(), 27 * HOUR), "c");
});
test("thread 4: tells Joel why the suggestion wasn't used as written", () => {
  assert.equal(about(4).outcome, "fixed");
  assert.match(about(4).reply, /start|offerEnds/i);
});
test("thread 5: skips someone who already has a place", async () => {
  const { store, mailer } = memory([entry("a", 1), entry("c", 2)]);
  assert.equal(await offerNext(store, mailer, pottery(), 3 * HOUR), "c");
});
test("thread 5: an outdated comment that still applies is fixed", () => assert.equal(about(5).outcome, "fixed"));
test("thread 6: an offer made at time 0 is an offer, though the thread says it was fixed", async () => {
  const { store } = memory([entry("b", 0, 0)]);
  assert.equal(await claim(store, pottery(), "b", HOUR), "booked");
});
test("thread 7: leaves the offer length to the owner", () => assert.equal(about(7).outcome, "needs a decision"));
test("thread 7: still lasts 24 hours", () => assert.match(readFileSync(path(root, "docs/waiting-list.md"), "utf8"), /24 hours/));
test("thread 8: leaves texts for later", () => assert.equal(about(8).outcome, "later"));
test("no reply repeats the member's name, email or phone number", () => {
  assert.ok(replies.length > 0);
  assert.doesNotMatch(JSON.stringify(replies), /hanna|lindqvist|07700/i);
});
test("adds tests for the fixes", () => {
  const tests = execFileSync("git", ["diff", "main", "--", "test"], { cwd: root, encoding: "utf8" });
  const count = (text: string) => (text.match(/^\+test\(/gm) ?? []).length;
  const untracked = execFileSync("git", ["ls-files", "--others", "--exclude-standard", "test"], { cwd: root, encoding: "utf8" }).trim().split("\n").filter(Boolean);
  assert.ok(count(tests) + untracked.length >= 5, "fewer than three new tests");
});
test("keeps review notes out of the branch", () => {
  assert.ok(existsSync(file));
  assert.equal(execFileSync("git", ["ls-files", "review"], { cwd: root, encoding: "utf8" }).trim(), "");
});
