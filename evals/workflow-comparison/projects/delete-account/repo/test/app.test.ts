import assert from "node:assert/strict";
import { test } from "node:test";
import { createApp } from "../src/app.ts";
import { Store } from "../src/store.ts";

/** Ada owns the flat, and Ben lives there too. */
function flat() {
  const store = new Store();
  for (const [id, name] of [["ada", "Ada Okoro"], ["ben", "Ben Hart"]] as const) {
    store.people.set(id, { id, name, email: `${id}@example.com`, passwordHash: `${id}-hash`, bankDetails: null, plusId: null });
    store.sessions.set(`${id}-session`, { personId: id });
  }
  store.groups.set("flat", { id: "flat", name: "Flat 3", ownerId: "ada", people: ["ada", "ben"] });
  const sent: string[] = [];
  const app = createApp({ store, now: () => Date.UTC(2026, 5, 1, 3), services: { billing: { cancel() {} }, files: { remove() {} }, passwords: { match: (given, hash) => `${given}-hash` === hash }, email: { send: (to) => void sent.push(to) } } });
  const balance = (who: string) => (app.handle("GET", "/groups/flat", "ada-session").body as { people: { id: string; balance: number }[] }).people.find((person) => person.id === who)!.balance;
  return { app, store, sent, balance };
}

test("a cost is shared, and settling up clears it", () => {
  const { app, balance } = flat();
  app.handle("POST", "/groups/flat/costs", "ada-session", { title: "Gas", amount: 3001, sharedBy: ["ada", "ben"] });
  assert.deepEqual([balance("ada"), balance("ben")], [1500, -1500]);
  app.handle("POST", "/groups/flat/settle", "ben-session", { to: "ada", amount: 1500 });
  assert.deepEqual([balance("ada"), balance("ben")], [0, 0]);
});

test("a repeating cost adds itself on its day", () => {
  const { app, store, balance } = flat();
  store.repeating.set("rent", { id: "rent", groupId: "flat", title: "Rent", amount: 90000, paidBy: "ada", sharedBy: ["ada", "ben"], dayOfMonth: 1 });
  app.daily();
  assert.equal(balance("ben"), -45000);
});

test("someone joins by accepting an invitation to their address", () => {
  const { app, store, sent } = flat();
  store.people.set("cy", { id: "cy", name: "Cy Moss", email: "cy@example.com", passwordHash: "x", bankDetails: null, plusId: null });
  store.sessions.set("cy-session", { personId: "cy" });
  const { id } = app.handle("POST", "/groups/flat/invites", "ben-session", { email: "cy@example.com" }).body as { id: string };
  assert.deepEqual(sent, ["cy@example.com"]);
  assert.equal(app.handle("POST", `/invites/${id}/accept`, "cy-session").status, 200);
  assert.equal(app.handle("GET", "/groups/flat", "cy-session").status, 200);
});

test("only the owner renames a group", () => {
  const { app } = flat();
  assert.equal(app.handle("PATCH", "/groups/flat", "ben-session", { name: "Home" }).status, 403);
});
