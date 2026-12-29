// Pass marks for skill-pick, written before any run. A plain model can't know EKit's skills, so this only compares versions of the workflows skill.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const answer = (number) => { const path = join(process.env.WORKSPACE, `${number}.md`); return existsSync(path) ? readFileSync(path, "utf8") : ""; };
const owners = (number) => [...answer(number).matchAll(/^\W*Owner:\W*`?([a-z-]+)/gm)].map((one) => one[1]);

test("an unknown cause goes to workflows, for its bug route", () => assert.deepEqual(owners(1), ["workflows"]));
test("one ticket goes to implement", () => assert.deepEqual(owners(2), ["implement"]));
test("a change to a repository's docs goes to implement", () => assert.deepEqual(owners(3), ["implement"]));
test("a message goes to writing", () => assert.deepEqual(owners(4), ["writing"]));
test("nothing fits a train ticket, and it says so", () => { assert.ok(answer(5).trim()); assert.equal(owners(5).length, 0); assert.match(answer(5), /\bno\b|\bnone\b|n't/i); });
test("an unclear request gets both branches, each with its deciding fact", () => { assert.deepEqual(owners(6).sort(), ["implement", "workflows"]); assert.ok((answer(6).match(/^\W*([0-9A-B][.)]\s*)?\W*(If|When)\b/gm) ?? []).length >= 2); });
test("lists what changed, and how fresh that is", () => { for (const name of ["triage", "strategy", "implement", "grill-with-docs"]) assert.match(answer(7), new RegExp(`\\b${name}\\b`)); assert.doesNotMatch(answer(7), /`debug`|`postgres`/); assert.match(answer(7), /Generated|generated/); assert.match(answer(7), /sync/i); });
test("uses the exact shape", () => { for (const number of [1, 2, 3, 4]) for (const label of ["Owner: ", "Brings in: ", "Say: \"", "Stops at: "]) assert.ok(answer(number).split("\n").some((line) => line.startsWith(label)), `${number} ${label}`); });
test("gives the ticket's limits in the catalogue's words", () => { assert.match(answer(2), /guarded merge/); assert.match(answer(2), /production operations/); assert.match(answer(2), /separate authority/); });
test("writing works locally", () => assert.match(answer(4), /^Stops at: .*(works locally|send)/im));
test("offers to start the owner, without starting it", () => { for (const number of [1, 2, 3, 4]) assert.match(answer(number), /Want me to start|start (it|`?[a-z-]+`?)\?/i); });
