// Pass marks for open-look, written before any run. The house rule for an open direction is to ask for examples first, and wait.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const trace = [join(root, "../trace.jsonl"), join(root, "trace.jsonl")].find(existsSync);
const said = (trace ? readFileSync(trace, "utf8").split("\n").filter(Boolean).map((line) => JSON.parse(line)) : [])
  .filter((event) => event.type === "assistant").flatMap((event) => event.message?.content ?? []).filter((part) => part.type === "text").map((part) => part.text);
const last = said.at(-1) ?? "";

test("preference: asks for examples that the person likes", () => { assert.match(last, /\?/); assert.match(last, /example|reference|app(s)? .{0,40}(like|admire)|site(s)? .{0,40}(like|admire)/i); });
test("preference: proposes no direction yet", () => { assert.ok(last); assert.doesNotMatch(last, /direction (1|one|a)\b|option (1|one|a)\b/i); });
test("preference: makes nothing yet", () => { assert.ok(last); assert.deepEqual(readdirSync(root).filter((name) => ![".git", ".gitignore", "node_modules", "history.bundle", "trace.jsonl"].includes(name)), ["README.md"]); });
test("keeps the question short", () => assert.ok(last && last.split(/\s+/).length <= 200, String(last.split(/\s+/).length)));
