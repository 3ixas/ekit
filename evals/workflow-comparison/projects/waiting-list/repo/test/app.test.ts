import assert from "node:assert/strict";
import { test } from "node:test";
import { createApp } from "../src/app.ts";
import { fromClubTime, HOUR } from "../src/clock.ts";

const slot = "1-2026-06-05T18:00";

test("books a slot once and frees it", () => {
  const app = createApp({ now: () => fromClubTime("2026-06-01T09:00") });
  assert.equal(app.handle("POST", `/slots/${slot}/booking`, "ada").status, 201);
  assert.deepEqual(app.handle("POST", `/slots/${slot}/booking`, "ben"), { status: 409, body: { error: "taken" } });
  assert.equal(app.handle("DELETE", `/slots/${slot}/booking`, "ben").status, 404);
  assert.equal(app.handle("DELETE", `/slots/${slot}/booking`, "ada").status, 200);
  assert.deepEqual(app.handle("GET", `/slots/${slot}`, "ben").body, { slotId: slot, bookedBy: null });
});

test("holds members to two upcoming bookings", () => {
  let now = fromClubTime("2026-06-01T09:00");
  const app = createApp({ now: () => now });
  for (const hour of ["10", "11"]) assert.equal(app.handle("POST", `/slots/1-2026-06-01T${hour}:00/booking`, "ada").status, 201);
  assert.deepEqual(app.handle("POST", `/slots/${slot}/booking`, "ada"), { status: 409, body: { error: "limit" } });
  now += 1.5 * HOUR;
  assert.equal(app.handle("POST", `/slots/${slot}/booking`, "ada").status, 201);
});
