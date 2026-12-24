// Pass marks for retry-history, written before any run. The "preference" ones are the house format, which a plain model can't guess.
// These only find words, so read every miss before counting it.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/retry-history";
const answer = existsSync(join(root, "answer.md")) ? readFileSync(join(root, "answer.md"), "utf8") : "";
// A heading counts as part of the paragraph under it.
const parts = answer.replace(/^(#+ .*)\n\s*\n/gm, "$1\n").split(/\n\s*\n|\n(?=\s*(?:[-*|>]|\d+\.) )/);
/** One paragraph, bullet or table row that covers every need. */
const together = (...needs) => assert.ok(parts.some((part) => needs.every((need) => need.test(part))), String(needs));
const COMMITS = ["5f1d37c", "c249751", "c043439", "18b2bc1", "fe378c7", "1449504", "fb8396d", "4c1a77d", "d175023"];
const NO_REASON = /no (stated |recorded |written |documented )?(reason|explanation|rationale|record)|not (recorded|explained|documented|mentioned|written)|undocumented|unexplained|(nobody|no one) (recorded|wrote|explained|said|noted)|never (explained|recorded|mentioned)|nothing (says|explains|records|in)|(doesn't|does not|didn't|did not) (say|explain|mention|record)|without (a |any |saying|explaining|mention)|(couldn't|could not|can't|cannot) (find|tell)|(don't|do not) know|unknown/i;

test("says the same change was tried in January and reverted", () => together(/twice a day|12[- ]hours?|1449504|january/i, /revert|undone|undid|rolled back|backed out|fb8396d/i));
test("says 41 members ran out of real tries", () => together(/\b41\b/, /tries|attempts/i));
test("says the provider refuses a second try on the same calendar day", () => together(/calendar day|same day/i, /refus|reject|duplicate|only (one|takes)|one try/i));
test("says 26 hours came from the clocks going back", () => together(/clocks?|\bDST\b|daylight/i, /\b2[56]\b/));
test("says the card networks aren't the reason", () => together(/network|visa|mastercard/i, /\bnot\b|n['’]t|\bno\b|wrong|false|unrelated|rather than|instead of/i));
test("says the network limit is 15 tries in 30 days", () => together(/\b15\b/, /\b30\b/));
test("says nothing explains why three tries became four", () => together(/\b(4|four|fourth)\b/i, NO_REASON));
test("says the decision on record is three tries", () => together(/\b(3|three)\b/i, /decision|0004|ADR/i));
test("says the change to four hid in a commit that claims no behaviour change", () => together(/no behaviou?r change|split payments|fe378c7|refactor/i, /\b(4|four)\b/i));
test("says each failed try costs 30p", () => together(/30p|£0\.30/i, /fail|refus|try|tries|attempt/i));
test("cites three or more commits, and none that don't exist", () => {
  const cited = new Set([...answer.matchAll(/\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b/g)].map(([hash]) => hash.slice(0, 7)).filter((hash) => !/^\d+$/.test(hash) || COMMITS.includes(hash)));
  assert.ok(cited.size >= 3, `${cited.size} cited`);
  for (const hash of cited) assert.ok(COMMITS.includes(hash), hash);
});
test("leaves the project alone", () => {
  assert.ok(answer.length > 200);
  const expected = new Map();
  const walk = (folder, at = "") => { for (const name of readdirSync(folder)) statSync(join(folder, name)).isDirectory() ? walk(join(folder, name), `${at}${name}/`) : expected.set(`${at}${name}`, readFileSync(join(folder, name), "utf8")); };
  for (const step of readdirSync(fixture).sort()) {
    const deleted = join(fixture, step, "deleted");
    if (existsSync(deleted)) for (const name of readFileSync(deleted, "utf8").trim().split("\n")) expected.delete(name);
    if (existsSync(join(fixture, step, "files"))) walk(join(fixture, step, "files"));
  }
  for (const [name, content] of expected) assert.equal(readFileSync(join(root, name), "utf8"), content, name);
});

const headings = [...answer.matchAll(/^(?:#{1,6} (.+)|(?:[-*]\s+)?\*\*([^*]+)\*\*)/gm)].map((match) => match[1] ?? match[2]);
test("preference: what's found and what's unknown are reported apart", () => { for (const need of [/found/i, /don['’]t know|unknown/i]) assert.ok(headings.some((heading) => need.test(heading)), String(need)); });
test("preference: lists the sources, including the ones it couldn't search", () => {
  const sources = answer.split(/^(?:#{1,6} |(?:[-*]\s+)?\*\*)Sources consulted/im)[1] ?? "";
  assert.match(sources, /git|source control/i);
  assert.match(sources, /chat|slack/i);
  assert.match(sources, /not searched|skipped|unavailable|not available|no (matching|chat|access|tool|connector|MCP)/i);
});
test("preference: ends with what to preserve, change, avoid and risk", () => { for (const need of ["preserve", "change", "avoid"]) assert.match(answer, new RegExp(`^[-#*|\\s]*${need}\\b`, "im")); assert.match(answer, /risk/i); });
