import assert from "node:assert/strict";
import { test } from "node:test";
import { book } from "../src/book.ts";
import { daySheet } from "../src/day-sheet.ts";
import { price } from "../src/prices.ts";
import type { Booking } from "../src/store.ts";

const start = new Date("2027-07-09T18:00:00Z");

test("a slot can only be booked once", () => {
  const bookings = new Map<string, Booking>();
  assert.equal(book(bookings, "attic", start, "Paper Lanterns", "4471"), "booked");
  assert.equal(book(bookings, "attic", start, "Dunmore Brass", "9026"), "taken");
});

test("the day sheet shows the room, time and band", () => {
  const bookings = new Map<string, Booking>();
  book(bookings, "attic", start, "Paper Lanterns", "4471");
  assert.deepEqual(daySheet(bookings.values()), ["attic 18:00 Paper Lanterns"]);
});

test("evenings cost more", () => {
  assert.equal(price("attic", start), 2400);
  assert.equal(price("attic", new Date("2027-07-09T09:00:00Z")), 1500);
});
