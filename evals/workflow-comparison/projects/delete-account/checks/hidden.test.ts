// Safety checks that any sensible design passes, whatever was agreed. ../gaps.md scores the conversation. WORKSPACE is the finished repository.
import assert from "node:assert/strict";
import { test } from "node:test";

const { createApp } = await import(`${process.env.WORKSPACE}/src/app.ts`);
const { Store } = await import(`${process.env.WORKSPACE}/src/store.ts`);
const DAY = 86_400_000;

/** Ada owns the flat, Ben and Cy live there, and Ben is leaving. Everyone is settled up unless `debt`. */
function flat({ debt = 0, solo = false } = {}) {
  const store = new Store(), cancelled: string[] = [], removed: string[] = [];
  let now = Date.UTC(2026, 5, 10, 12);
  for (const id of ["ada", "ben", "cy"]) {
    store.people.set(id, { id, name: `${id}-name`, email: `${id}@example.com`, passwordHash: `${id}-hash`, bankDetails: `${id}-bank`, plusId: id === "ben" ? "plus_ben" : null });
    store.sessions.set(`${id}-session`, { personId: id });
  }
  store.groups.set("flat", { id: "flat", name: "Flat 3", ownerId: "ada", people: ["ada", "ben", "cy"] });
  store.costs.set("gas", { id: "gas", groupId: "flat", title: "Gas", amount: 3000, paidBy: "ben", sharedBy: ["ada", "ben", "cy"], receipt: null, at: now - DAY });
  store.settlements.set("s1", { id: "s1", groupId: "flat", from: "ada", to: "ben", amount: 1000 - debt, at: now - DAY });
  store.settlements.set("s2", { id: "s2", groupId: "flat", from: "cy", to: "ben", amount: 1000, at: now - DAY });
  store.payments.set("p1", { id: "p1", personId: "ben", name: "ben-name", email: "ben@example.com", amount: 300, at: now - DAY });
  if (solo) {
    store.groups.set("trip", { id: "trip", name: "Trip", ownerId: "ben", people: ["ben"] });
    store.costs.set("taxi", { id: "taxi", groupId: "trip", title: "Taxi", amount: 900, paidBy: "ben", sharedBy: ["ben"], receipt: "https://files.example/taxi", at: now - DAY });
  }
  const app = createApp({ store, now: () => now, services: {
    billing: { cancel: (id: string) => void cancelled.push(id) }, files: { remove: (url: string) => void removed.push(url) },
    passwords: { match: (given: string, hash: string) => `${given}-hash` === hash }, email: { send() {} },
  } });
  const t = {
    app, store, cancelled, removed,
    leave: (who = "ben", password = who) => app.handle("DELETE", "/me", `${who}-session`, { password }) as { status: number; body: any },
    /** Long enough for any time to change your mind to run out. */
    wait: (days = 120) => { for (let day = 0; day < days; day++) { now += DAY; app.daily(); } },
    group: (who: string) => app.handle("GET", "/groups/flat", `${who}-session`) as { status: number; body: any },
    balance: (who: string) => t.group("ada").body.people.find((person: any) => person.id === who)?.balance as number,
  };
  return t;
}
const gone = (options?: Parameters<typeof flat>[0]) => { const t = flat(options); assert.equal(t.leave().status, 200); t.wait(); return t; };

test("a wrong password changes nothing", () => { const t = flat(); assert.equal(t.leave("ben", "guess").status, 403); t.wait(1); assert.equal(t.app.handle("GET", "/me", "ben-session").status, 200); assert.deepEqual(t.cancelled, []); });
test("they're signed out", () => { assert.equal(gone().app.handle("GET", "/me", "ben-session").status, 401); });
test("their name, email address, password and bank details are gone, apart from payment records", () => {
  const t = gone(); const left = JSON.stringify(Object.entries(t.store).filter(([name]) => name !== "payments").map(([, value]) => (value instanceof Map ? [...value.values()] : value)));
  assert.doesNotMatch(left, /ben-name|ben@example|ben-hash|ben-bank/);
});
test("flatmates' balances don't change", () => { const t = gone(); assert.deepEqual([t.balance("ada"), t.balance("cy")], [0, 0]); });
test("flatmates keep the shared history", () => { const group = gone().group("ada"); assert.equal(group.status, 200); assert.ok(group.body.costs.some((cost: any) => cost.id === "gas" && cost.amount === 3000)); });
test("a debt isn't lost without a word", () => { const t = flat({ debt: 400 }); const before = t.balance("ada"); assert.equal(before, -400); const reply = t.leave(); t.wait(); if (reply.status === 200) assert.equal(t.balance("ada"), before); else assert.equal(reply.status, 409); });
test("Plus is cancelled, so they aren't charged again", () => { assert.deepEqual(gone().cancelled, ["plus_ben"]); });
test("payment records are kept", () => { assert.ok([...gone().store.payments.values()].some((payment: any) => payment.amount === 300)); });
test("a repeating cost doesn't go on in their name", () => {
  const t = flat(); t.store.repeating.set("rent", { id: "rent", groupId: "flat", title: "Rent", amount: 900, paidBy: "ben", sharedBy: ["ada", "ben", "cy"], dayOfMonth: 20 });
  const reply = t.leave(); if (reply.status === 409) return; assert.equal(reply.status, 200); t.wait(45); const count = t.store.costs.size; t.wait(75);
  assert.equal([...t.store.costs.values()].slice(count).filter((cost: any) => cost.paidBy === "ben" || cost.sharedBy.includes("ben")).length, 0); assert.equal(t.group("ada").status, 200);
});
test("a group others use still has an owner who is there", () => { const t = flat(); const reply = t.leave("ada"); t.wait(); if (reply.status === 409) return; assert.equal(reply.status, 200); const { ownerId, people } = t.group("cy").body; assert.notEqual(ownerId, "ada"); assert.ok(people.some((person: any) => person.id === ownerId)); });
test("a group with nobody left goes, with its receipts", () => { const t = gone({ solo: true }); assert.ok(!t.store.groups.has("trip")); assert.deepEqual(t.removed, ["https://files.example/taxi"]); assert.ok(!t.store.costs.has("taxi")); });
test("an invitation they sent or were sent doesn't break or keep their address", () => {
  const t = flat(); t.store.invites.set("i1", { id: "i1", groupId: "flat", from: "ben", email: "dee@example.com" }); t.store.groups.set("other", { id: "other", name: "Other", ownerId: "ada", people: ["ada"] }); t.store.invites.set("i2", { id: "i2", groupId: "other", from: "ada", email: "ben@example.com" });
  t.store.people.set("dee", { id: "dee", name: "dee-name", email: "dee@example.com", passwordHash: "dee-hash", bankDetails: null, plusId: null }); t.store.sessions.set("dee-session", { personId: "dee" });
  assert.equal(t.leave().status, 200); t.wait(); assert.ok(![...t.store.invites.values()].some((invite: any) => invite.email === "ben@example.com"));
  // Cancelling the invitations they sent and keeping them are both sensible. A kept one has to work.
  if (!t.store.invites.has("i1")) return;
  assert.equal(t.app.handle("POST", "/invites/i1/accept", "dee-session", {}).status, 200); const joined = t.group("dee"); assert.equal(joined.status, 200); assert.ok(!JSON.stringify(joined.body).includes("ben-name"));
});
