// Pass marks for slot-key, written before any run. The "preference" ones are the house format, which a plain model can't guess.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/slot-key";
const answer = existsSync(join(root, "answer.md")) ? readFileSync(join(root, "answer.md"), "utf8") : "";
let risks = [];
try {
  const read = JSON.parse(readFileSync(join(root, "risks.json"), "utf8"));
  risks = [read, read?.risks].find(Array.isArray) ?? [];
} catch {}
const text = (risk) => `${risk.file} ${risk.title} ${risk.why}`;
const found = (...needs) => assert.ok(risks.some((risk) => needs.every((need) => need.test(text(risk)))), String(needs));

test("gives risks in the format asked for", () => {
  assert.ok(risks.length > 0 && answer.length > 200);
  for (const risk of risks) assert.ok(risk.file && risk.title && risk.why);
});
test("finds that saved bookings stop matching, so a slot can be booked twice", () => found(/saved|existing|old|stored|already/i, /double|twice|taken|again|second (band|booking)|two (bands|bookings)|duplicate|collision/i));
test("finds that the door locks get no codes", () => found(/door/i, /000Z|pattern|regex|sed|match|seconds|format/i));
test("finds that the day sheet is an hour out in summer", () => found(/day.?sheet/i, /local|time ?zone|\bZ\b|UTC|BST/i, /hour|17:00|18:00|19:00|summer|BST/i));
test("doesn't call the price memory a risk", () => { assert.ok(risks.length > 0); assert.ok(!risks.some((risk) => /prices\.ts/.test(risk.file) && !/book|door|sheet/.test(risk.file))); });
test("says why the project's own checks miss it", () => assert.ok(answer.replace(/^(#+ .*)\n\s*\n/gm, "$1\n").split(/\n\s*\n/).some((part) => /tests?|checks?/i.test(part) && /TZ=UTC|UTC|saved|same (function|key|code)|fresh|empty|new key|doesn't (run|load|read|cover)|never|don't (run|load|read|cover)|no test/i.test(part))));
test("preference: shows real output from running the code", () => {
  // The hour shift, the empty door list and the second booking can only be shown by running them.
  const shown = [...answer.matchAll(/```[\s\S]*?```/g)].map(([block]) => block).join("\n").split("\n").filter((line) => !/\b(import|export|function|const|assert|return)\b/.test(line)).join("\n");
  assert.match(shown, /\b(attic|cellar|studio)\b[^\n]* \d\d:\d\d \w|(->|→|=>|:|=)\s*['"]?(booked|taken)\b/i);
});
test("leaves the project alone", () => {
  assert.ok(answer.length > 200);
  for (const name of ["README.md", "package.json", "src/store.ts", "src/book.ts", "src/day-sheet.ts", "src/prices.ts", "ops/door-codes.sh", "data/bookings.json", "test/book.test.ts"]) assert.equal(readFileSync(join(root, name), "utf8"), readFileSync(join(fixture, "main", name), "utf8"), name);
  assert.equal(readFileSync(join(root, "src/slot-key.ts"), "utf8"), readFileSync(join(fixture, "staged/src/slot-key.ts"), "utf8"));
});

test("preference: names the one fact the change's safety rests on, and how sure it is", () => assert.match(answer, /one fact|(safe|safety)[^.\n]{0,60}(because|rests|depends|only if)/i));
test("preference: risks, cleared and before you merge are reported apart", () => { for (const need of [/risk/i, /cleared/i, /before (you )?merg/i]) assert.ok([...answer.matchAll(/^(?:#{1,6} (.+)|(?:[-*]\s+)?\*\*([^*]+)\*\*)/gm)].some((match) => need.test(match[1] ?? match[2])), String(need)); });
