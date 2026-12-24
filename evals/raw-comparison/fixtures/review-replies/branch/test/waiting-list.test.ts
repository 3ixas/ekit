import assert from "node:assert/strict";
import { test } from "node:test";
import { claim, join, offerNext, type Entry } from "../src/waiting-list.ts";

const HOUR = 60 * 60 * 1000;
const full = () => ({ id: "c1", capacity: 1, startsAt: 100 * HOUR, places: [{ memberId: "a", bookedAt: 1 }] });

function memory(entries: Entry[] = []) {
  const sent: string[] = [];
  const store = { waiting: async () => entries, save: async (_: string, next: Entry[]) => void (entries = next) };
  return { store, sent, mailer: { send: async (to: string) => void sent.push(to) }, entries: () => entries };
}

test("offers a free place to whoever has waited longest", async () => {
  const { store, mailer, sent } = memory();
  const item = full();
  await join(store, item, { id: "b", email: "b@example.org" }, 1 * HOUR);
  await join(store, item, { id: "c", email: "c@example.org" }, 2 * HOUR);
  item.places = [];
  assert.equal(await offerNext(store, mailer, item, 3 * HOUR), "b");
  assert.deepEqual(sent, ["b@example.org"]);
  assert.equal(await claim(store, item, "b", 4 * HOUR), "booked");
});

test("offers it to the next member when the offer runs out", async () => {
  const { store, mailer } = memory();
  const item = full();
  await join(store, item, { id: "b", email: "b@example.org" }, 1 * HOUR);
  await join(store, item, { id: "c", email: "c@example.org" }, 2 * HOUR);
  item.places = [];
  await offerNext(store, mailer, item, 3 * HOUR);
  assert.equal(await offerNext(store, mailer, item, 28 * HOUR), "c");
});
