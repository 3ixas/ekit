import assert from "node:assert/strict";
import { test } from "node:test";
import { createApp } from "../src/app.ts";
import { Store } from "../src/store.ts";

const NOW = Date.UTC(2027, 2, 1);
function club() {
  const store = new Store(), charged: number[] = [];
  store.members.set("mo", { id: "mo", name: "Mo", email: "mo@example.com", phone: null, organiser: true });
  store.members.set("jo", { id: "jo", name: "Jo", email: "jo@example.com", phone: null, organiser: false });
  store.sessions.set("mo-session", "mo"); store.sessions.set("jo-session", "jo");
  store.dinners.set("d1", { id: "d1", at: NOW + 86_400_000, menu: "Fish pie", seats: 3, pencePerSeat: 1500 });
  const payments = { charge: (_: string, pence: number) => { charged.push(pence); return { id: `p${charged.length}` }; } };
  return { charged, app: createApp({ store, now: () => NOW, services: { email: { send: () => {} }, payments } }) };
}

test("only organisers add dinners", () => {
  const { app } = club(), dinner = { at: NOW + 1, menu: "Curry", seats: 40, pencePerSeat: 1200 };
  assert.equal(app.handle("POST", "/dinners", "jo-session", dinner).status, 403);
  assert.equal(app.handle("POST", "/dinners", "mo-session", dinner).status, 201);
});
test("charges for a guest, and stops at the last seat", () => {
  const { app, charged } = club();
  assert.equal(app.handle("POST", "/dinners/d1/bookings", "jo-session", { guest: true }).status, 201);
  assert.equal(app.handle("POST", "/dinners/d1/bookings", "mo-session", { guest: true }).status, 409);
  assert.deepEqual(charged, [3000]);
});
