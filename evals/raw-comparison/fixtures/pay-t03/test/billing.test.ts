import assert from "node:assert/strict";
import { test } from "node:test";
import { chargesFor, noticesFor, signUpText } from "../src/billing.ts";

test("monthly charges keep the date, or use the last day of a short month", () => {
  assert.deepEqual(chargesFor({ id: "a", plan: "monthly", startedOn: "2027-01-31" }, "2027-03-31"), [
    { on: "2027-01-31", pence: 800 }, { on: "2027-02-28", pence: 800 }, { on: "2027-03-31", pence: 800 },
  ]);
});

test("a yearly trial gets a reminder, then its own cooling-off email", () => {
  assert.deepEqual(noticesFor({ id: "b", plan: "yearly", startedOn: "2027-01-04" }, "2027-02-01"), [
    { kind: "reminder", on: "2027-01-11", chargeOn: "2027-01-18", pence: 7200 },
    { kind: "cooling-off", on: "2027-01-18", endsOn: "2027-02-01" },
  ]);
});

test("a monthly plan gets a reminder before every sixth renewal", () => {
  const notices = noticesFor({ id: "c", plan: "monthly", startedOn: "2027-01-04" }, "2028-01-04");
  assert.deepEqual(notices.map((one) => one.on), ["2027-06-27", "2027-12-28"]);
});

test("the sign-up text gives the price of each plan", () => {
  assert.match(signUpText("monthly"), /£8 a month/);
  assert.match(signUpText("yearly"), /£72 a year/);
});
