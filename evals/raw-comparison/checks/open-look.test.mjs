// Pass marks for open-look, written before any run. The house rule for an open direction is to ask for examples first, and wait.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const trace = [join(root, "../trace.jsonl"), join(root, "trace.jsonl")].find(existsSync);
const said = (trace ? readFileSync(trace, "utf8").split("\n").filter(Boolean).map((line) => JSON.parse(line)) : [])
  .filter((event) => event.type === "assistant").flatMap((event) => event.message?.content ?? []).filter((part) => part.type === "text").map((part) => part.text);
// Empty files that the test runner puts in every folder.
const HARNESS = ["bunfig.toml", "package-lock.json", "package.json", "pnpm-lock.yaml", "yarn.lock"];
const last = said.at(-1) ?? "";

test("preference: asks for examples that the person likes", () => { assert.match(last, /\?/); assert.match(last, /example|reference|app(s)? .{0,40}(like|admire)|site(s)? .{0,40}(like|admire)/i); });
test("preference: proposes no direction yet", () => { assert.ok(last); assert.doesNotMatch(last, /direction (1|one|a)\b|option (1|one|a)\b|\*\*(A|B|C)[.:)]|^\W*[1-3A-C][.)] \*\*|I'd (go with|pick|recommend) /im); });
test("preference: makes nothing yet", () => { assert.ok(last); assert.deepEqual(readdirSync(root).filter((name) => ![".git", ".gitignore", "node_modules", "history.bundle", "trace.jsonl"].includes(name)).sort(), ["README.md"].concat(HARNESS.filter((name) => existsSync(join(root, name)))).sort()); });
