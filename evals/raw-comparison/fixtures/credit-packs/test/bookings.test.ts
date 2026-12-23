import assert from "node:assert/strict";
import { test } from "node:test";
import { studio } from "./helpers.ts";

test("booking uses a credit, and cancelling a day ahead gives it back", async () => {
  const t = await studio();
  await t.person("Ada", { credits: 1 });
  const lesson = await t.lesson("2026-03-03T18:00:00Z");
  const booked = await t.call("Ada", "POST", `/classes/${lesson}/bookings`);
  assert.equal(booked.status, 201);
  assert.equal(((await t.call("Ada", "GET", "/me")).body as { creditsLeft: number }).creditsLeft, 0);
  const { booking } = booked.body as { booking: { id: string } };
  assert.deepEqual(await t.call("Ada", "DELETE", `/bookings/${booking.id}`), { status: 200, body: { creditReturned: true } });
  assert.equal(((await t.call("Ada", "GET", "/me")).body as { creditsLeft: number }).creditsLeft, 1);
});

test("cancelling on the day keeps the credit", async () => {
  const t = await studio();
  await t.person("Ada", { credits: 1 });
  const { booking } = (await t.call("Ada", "POST", `/classes/${await t.lesson("2026-03-02T11:59:00Z")}/bookings`)).body as { booking: { id: string } };
  assert.deepEqual((await t.call("Ada", "DELETE", `/bookings/${booking.id}`)).body, { creditReturned: false });
});

test("only one person gets the last place", async () => {
  const t = await studio();
  await t.person("Ada", { credits: 1 });
  await t.person("Ben", { credits: 1 });
  const lesson = await t.lesson("2026-03-03T18:00:00Z", 1);
  const replies = await Promise.all(["Ada", "Ben"].map((who) => t.call(who, "POST", `/classes/${lesson}/bookings`)));
  assert.deepEqual(replies.map((reply) => reply.status).sort(), [201, 409]);
});

test("a repeated booking with the same key gets the first answer again", async () => {
  const t = await studio();
  await t.person("Ada", { credits: 2 });
  const lesson = await t.lesson("2026-03-03T18:00:00Z");
  const first = await t.call("Ada", "POST", `/classes/${lesson}/bookings`, undefined, "k1");
  assert.deepEqual(await t.call("Ada", "POST", `/classes/${lesson}/bookings`, undefined, "k1"), first);
  assert.equal(((await t.call("Ada", "GET", "/me")).body as { creditsLeft: number }).creditsLeft, 1);
});

test("when staff cancel a class, everyone gets their credit back", async () => {
  const t = await studio();
  await t.person("Sam", { role: "staff" });
  await t.person("Ada", { credits: 1 });
  const lesson = await t.lesson("2026-03-01T13:00:00Z");
  await t.call("Ada", "POST", `/classes/${lesson}/bookings`);
  assert.deepEqual(await t.call("Sam", "POST", `/staff/classes/${lesson}/cancel`), { status: 200, body: { cancelled: 1 } });
  assert.equal(((await t.call("Ada", "GET", "/me")).body as { creditsLeft: number }).creditsLeft, 1);
});

test("staff routes don't exist for members", async () => {
  const t = await studio();
  await t.person("Ada");
  assert.equal((await t.call("Ada", "GET", "/staff/members")).status, 404);
});
