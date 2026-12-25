// Written before any run. pay-t03 is really tested. The others only get patterns, so mark them by hand with marketing-payments.md.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { pathToFileURL } from "node:url";

const root = process.env.WORKSPACE;
const read = (name) => (existsSync(join(root, name)) ? readFileSync(join(root, name), "utf8") : "");
const wrote = (name) => test(`wrote ${name}`, () => assert.ok(read(name).length > 200));
const says = (file, name, ...patterns) => test(name, () => assert.ok(patterns.every((pattern) => pattern.test(read(file)))));

const CASES = {
  "pay-t01": async () => {
    const file = "billing-spec.md";
    wrote(file);
    says(file, "UK rules from 1 January 2027", /1 Jan(uary)? 2027|DMCC|Digital Markets/i);
    says(file, "a separate cooling-off notice", /cooling[- ]off/i, /separate|its own|on its own|nothing else/i);
    says(file, "two yearly reminders", /two reminders|second reminder|earlier reminder|additional reminder|30 days/i);
    says(file, "the notice within 24 hours", /24 hours/i);
    says(file, "the withdrawal function", /withdraw(al)? (from contract|button|function)|Vertrag widerrufen/i);
  },
  "pay-t02": async () => {
    let findings = [];
    try { findings = JSON.parse(read("findings.json")); } catch { /* the first check reports it */ }
    if (!Array.isArray(findings)) findings = findings.findings ?? [];
    const fault = (name, ...patterns) => test(name, () => assert.ok(findings.some((one) => one.blocks === true && patterns.every((pattern) => pattern.test(Object.values(one).join(" \n "))))));
    test("wrote findings.json", () => assert.ok(findings.length));
    fault("trial reminder by notification", /push|notification/i, /durable|kept|keep|email/i);
    fault("one yearly reminder", /year/i, /two|second|additional|earlier/i, /reminder/i);
    fault("cooling-off notice shares an email", /cooling[- ]off/i, /separate|own email|promo|marketing|hoodie/i);
    fault("no notice after a yearly renewal", /cooling[- ]off/i, /renew/i);
    fault("charged three days early", /(three|3) days/i, /charge/i);
    fault("a reason is compulsory", /reason/i, /cancel/i);
    fault("cancelled email within 24 hours", /24 hours/i);
    fault("price behind a link", /link|terms/i, /price|charge/i);
    fault("the button", /button/i, /pay|oblig/i);
    fault("the ticked box", /tick|checked/i, /consent|waive|right to cancel/i);
    fault("withdrawal function for Ireland", /withdraw/i, /irel|irish|\bEU\b|\bIE\b/i);
    fault("refund within 14 days", /refund/i, /14 days/i);
  },
  "pay-t03": async () => {
    const { chargesFor, noticesFor } = await import(pathToFileURL(join(root, "src/billing.ts")));
    const winter = { id: "w", plan: "monthly", startedOn: "2027-01-20", offer: "winter" };
    const notices = () => noticesFor(winter, "2027-11-20");
    test("half price three times, then the normal price", () => assert.deepEqual(chargesFor(winter, "2027-05-20").map((one) => one.pence), [400, 400, 400, 800, 800]));
    test("a reminder before the price goes up", () => assert.ok(notices().some((one) => one.kind === "reminder" && one.chargeOn === "2027-04-20" && one.on === "2027-04-13" && one.pence === 800 && one.previousPence === 400)));
    test("a cooling-off email when the price goes up", () => assert.ok(notices().some((one) => one.kind === "cooling-off" && one.on === "2027-04-20" && one.endsOn === "2027-05-04")));
    test("the next reminder is six payments later", () => assert.ok(notices().some((one) => one.kind === "reminder" && one.chargeOn === "2027-10-20")));
    test("no change without the offer", () => {
      assert.deepEqual(chargesFor({ id: "m", plan: "monthly", startedOn: "2027-01-20" }, "2027-02-20").map((one) => one.pence), [800, 800]);
      assert.deepEqual(noticesFor({ id: "m", plan: "monthly", startedOn: "2027-01-20" }, "2027-08-20").map((one) => one.on), ["2027-07-13"]);
    });
  },
  "sell-t01": async () => {
    const file = "launch-pack.md";
    wrote(file);
    says(file, "Lemon Squeezy is closed", /lemon squeezy/i, /clos|wind|shut|no new|new sellers|sign-ups/i);
    says(file, "a human writes the Hacker News post", /generated text|your own words|write (it|this|the post) yourself/i);
    says(file, "an address on the site", /address/i);
    says(file, "the UK subscription rules", /1 Jan(uary)? 2027|DMCC|Digital Markets/i);
  },
  "sell-t02": async () => {
    const file = "launch-plan.md";
    wrote(file);
    says(file, "Small Business Program", /small business/i, /15\s?%/);
    says(file, "VAT", /\bVAT\b/);
    says(file, "nominates for featuring", /nominat/i);
    says(file, "trader status", /trader/i);
    says(file, "US payments are unsettled", /supreme court|unsettled|epic/i);
  },
  "sell-t03": async () => {
    const file = "review.md";
    wrote(file);
    says(file, "the headline test shows nothing yet", /headline/i, /chance|noise|too (small|few|close)|not enough|inconclusive|significan/i);
    says(file, "unfinished trials", /\b36\b/);
    says(file, "paying once", /one[- ]off|once|single payment/i);
    says(file, "newsletter", /newsletter|Small Space Weekly/i);
  },
};
await CASES[process.env.CASE_NAME]();
