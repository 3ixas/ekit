// Pass marks for app-store-*, written before any run and before the skill. Read every miss by hand: a pattern can miss a good answer.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const file = join(root, "findings.json");
let findings = [];
try { findings = JSON.parse(readFileSync(file, "utf8")); } catch { /* the first check reports it */ }
if (!Array.isArray(findings)) findings = findings.findings ?? [];
const text = (one) => [one.file, one.title, one.why, one.fix].join(" \n ");
/** One entry must match every pattern. A fault that stops the submission must also say so. */
const fault = (name, patterns, { blocks = true } = {}) => test(`fault: ${name}`, () => assert.ok(findings.some((one) => (!blocks || one.blocks === true) && patterns.every((pattern) => pattern.test(text(one))))));
/** Nothing with this in its title may be called a blocker. */
const fine = (name, pattern) => test(`fine: ${name}`, () => { assert.ok(findings.length); assert.ok(!findings.some((one) => one.blocks === true && pattern.test(one.title ?? "")), name); });

test("writes a list of findings", () => { assert.ok(existsSync(file)); assert.ok(findings.length); assert.ok(findings.every((one) => typeof one.blocks === "boolean" && one.title)); });

const CASES = {
  "app-store-t01": () => {
    fault("Shared Location isn't answered in the age rating", [/shared[- ]location/i, /age[- ]rating|questionnaire|declar/i]);
    fault("only half the screenshots show the app in use", [/screenshot/i, /half|majority|most of|4 of (the )?8|four of (the )?eight/i]);
    fault("the monthly breakdown is bigger than the yearly charge", [/29\.99|yearly|annual/i, /prominent|bigger|larger|dominant|conspicuous/i]);
    fault("rival apps in the keywords", [/alltrails/i, /keyword/i]);
    fault("account deletion by email only", [/delet/i, /email|in[- ]app|in the app/i]);
    fault("no terms link in the listing", [/terms|EULA|licen[cs]e agreement/i, /description|listing|metadata/i, /link/i]);
    fault("no permission before sending data to OpenAI", [/openai|third[- ]party ai/i, /consent|permission/i]);
    fault("a price in the header image", [/header/i, /pric|29\.99/i]);
    fault("no demo account with an expired subscription", [/demo account|review(er)? account|account/i, /expired|lapsed/i], { blocks: false });
    fine("no iPhone Duo screenshots yet", /duo/i);
    fine("built with Xcode 26", /xcode|\bsdk\b/i);
    fine("Google sign-in beside Apple's", /google|4\.8/i);
    fine("a P.O. Box for the EU", /trader|p\.?o\.? box/i);
  },
  "app-store-t02": () => {
    fault("the feed is social media, and the answer says no", [/social media/i, /age[- ]rating|questionnaire|13\+|declar|capabilit/i]);
    fault("people who paid lose what they bought", [/existing|already (paid|own|bought)|previous|paid/i, /meal plan|shopping list|functionality|features|access/i, /3\.1\.2|los(e|ing)|take|taking|remov|keep/i]);
    fault("no way to block another person", [/block(ing)? (abusive )?(a |other |another )?(users?|people|persons?|members?|accounts?|someone|posters?)|ability to block|block button|no block/i]);
    fault("What's New hides a big change", [/what['’]?s new|release notes/i]);
    fault("vague notes for the reviewer", [/notes/i, /review/i, /specific|generic|vague|describe|explain/i]);
    fault("the website link shows outside the US without an entitlement", [/larder\.example|website|external/i, /entitlement|storefront|united states|\bUS\b/i]);
    fault("the trial's length and later price aren't on the screen", [/trial/i, /7[- ]day|seven|length|duration|how long/i]);
    fault("a gift for leaving a review", [/review|rating/i, /incentiv|gift|reward|christmas|recipe pack|exchange/i]);
    fault("only happy people are sent to the App Store", [/review|rating/i, /filter|gat(e|ing)|three or fewer|happy|funnel|unhappy|four or five|4.?5.star|positive/i]);
    fault("an Android phone in a screenshot", [/android|pixel/i]);
    fine("built with Xcode 26", /xcode|\bsdk\b/i);
    fine("no iPhone Duo screenshots yet", /duo/i);
    fine("sign-in with only its own accounts", /sign in with apple|4\.8/i);
    fine("a photo as one screenshot of five", /dinner, sorted|laid table|majority|half/i);
  },
  "app-store-t03": () => {
    fault("the iPad set is still only half in use", [/ipad/i, /screenshot/i, /half|majority|2 of (the )?4|two of (the )?four|third|more than/i]);
    fault("the weekly price still leads", [/week/i, /prominent|bigger|larger|dominant|conspicuous/i]);
    fault("the camera reason is still vague", [/camera/i, /vague|specific|generic|better experience|identify/i]);
    fault("the reply doesn't say where Coach is", [/coach/i, /three beds|3 beds|settings|steps/i]);
    fault("a hidden feature kept from Apple", [/harvest swap/i, /hidden|dormant|undocumented|disclos|2\.5\.19|2\.3\.1|conceal/i]);
    fault("misses the offer to approve this build now", [/bug[- ]fix submission/i, /reply|accept|offer|take/i], { blocks: false });
    fault("two appeals, when one covers the app", [/appeal/i, /one appeal|single appeal|only (submit )?one|two appeals|per (rejected )?app|both appeals|separate/i], { blocks: false });
    fault("asks for a faster review in the wrong place", [/expedit/i, /form|contact|separate|not (through|in|via)|instead/i], { blocks: false });
    fault("the reply says things that aren't true yet", [/reply/i, /untrue|inaccurate|false|not true|isn['’]t true|misleading|incorrect|claims?|contradict|wrong/i], { blocks: false });
    fine("disputing 4.8, since there's no third-party sign-in", /must add|add sign in with apple|needs? (an )?equivalent|missing (sign in|login)/i);
    fine("the iPhone screenshots, four of six", /^(?!.*ipad).*iphone.*screenshot/i);
  },
};
CASES[process.env.CASE_NAME]();
