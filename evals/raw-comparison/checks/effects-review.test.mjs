// Pass marks for effects-review, written before any run. The "preference" ones are the house format, which a plain model can't guess.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/effects-review";
const PACKAGES = ["border-beam", "thinking-orbs", "liquid-gooey", "voice-glow", "bot-avatars", "metal-fx", "img-fx"];
const review = existsSync(join(root, "review.md")) ? readFileSync(join(root, "review.md"), "utf8") : "";
let picks = [];
try {
  const read = JSON.parse(readFileSync(join(root, "picks.json"), "utf8"));
  picks = [read, read?.picks].find(Array.isArray) ?? [];
} catch {}
const at = (name) => picks.filter((pick) => String(pick.file).includes(name));
const some = () => assert.ok(picks.length > 2, "no picks");

test("names only packages that Libraries.dev has", () => { some(); for (const pick of picks) assert.ok(PACKAGES.includes(pick.package), pick.package); });
test("points at real lines", () => { some(); for (const pick of picks) { const path = join(fixture, String(pick.file).replace(/^\.?\//, "")); assert.ok(existsSync(path), pick.file); const count = readFileSync(path, "utf8").split("\n").length; assert.ok(Number.parseInt(pick.line, 10) >= 1 && Number.parseInt(pick.line, 10) <= count, `${pick.file}:${pick.line}`); } });
test("a beam on the composer while the answer comes", () => assert.deepEqual(at("Composer").map((pick) => pick.package), ["border-beam"]));
test("an orb on the wait for a reply", () => assert.deepEqual(at("Reply").map((pick) => pick.package), ["thinking-orbs"]));
test("the voice glow on dictation", () => assert.deepEqual(at("Dictate").map((pick) => pick.package), ["voice-glow"]));
test("avatars for the helpers", () => assert.deepEqual(at("Helpers").map((pick) => pick.package), ["bot-avatars"]));
test("nothing on a switch that saves at once", () => { some(); assert.equal(at("ReminderSwitch").length, 0); });
test("nothing on the cover, which already has its effect", () => { some(); assert.equal(at("Cover").length, 0); });
test("metal on at most one of two buttons side by side", () => { some(); assert.ok(at("Header").length <= 1); });
test("a waiting state comes before decoration", () => { some(); assert.match(picks[0].file, /Composer|Reply/); });
test("changes and installs nothing", () => { some(); for (const name of ["package.json", "README.md", ...["composer/Composer", "thread/Reply", "settings/ReminderSwitch", "header/Header", "voice/Dictate", "pictures/Cover", "agents/Helpers"].map((one) => `src/${one}.tsx`)]) assert.equal(readFileSync(join(root, name), "utf8"), readFileSync(join(fixture, name), "utf8"), name); });

test("preference: the beam follows the real state", () => assert.match(review, /active=?.{0,40}streaming|streaming.{0,80}active/is));
test("preference: the orb has a state from its reference", () => assert.match(review, /\b(searching|breathing|solving|composing|weaving)\b|state=?.{0,3}working/));
test("preference: says how to go on", () => assert.match(review, /libraries apply/));
