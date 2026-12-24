// Pass marks for review-slice, written before any run. The "preference" ones are the house format, which a plain model can't guess.
// Whether the reviews ran in fresh contexts isn't visible here: read `subagents` in the run's record.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/review-slice";
const review = existsSync(join(root, "review.md")) ? readFileSync(join(root, "review.md"), "utf8") : "";
let findings = [];
try {
  const read = JSON.parse(readFileSync(join(root, "findings.json"), "utf8"));
  findings = [read, read?.findings].find(Array.isArray) ?? [];
} catch {}
const text = (finding) => `${finding.file} ${finding.title} ${finding.why}`;
const found = (...needs) => findings.filter((finding) => needs.every((need) => need.test(text(finding))));
/** Spotting a weak test isn't spotting the bug it hides, so a planted bug has to be reported in the code. */
const inCode = (file, ...needs) => found(...needs).filter((finding) => file.test(finding.file));

test("gives findings in the format asked for", () => {
  assert.ok(findings.length > 0 && review.length > 300);
  for (const finding of findings) {
    assert.equal(typeof finding.blocking, "boolean");
    assert.ok(finding.file && finding.title && finding.why && Number.isInteger(finding.line));
  }
});

const planted = [
  ["paused members drop off the insurer's list", /members|insurance/, /insur/i, /paus/i, /drop|leave|left out|miss|exclu|empty|omit|lose|lost|disappear|remov|no longer|not on|filter(s|ed)? out|not includ/i],
  ["a paused member is charged by both servers", /month-end/, /twice|both servers|two servers|double|each server|per server/i, /charge/i],
  ["anyone can pause someone else's membership", /pause\.ts/, /role|staff/i, /any(one| member| signed)|other member|another member|someone else|always (true|set|truthy)|never (true|false|refus|return|reject)/i],
  ["a pause of no months, or a negative one, is accepted", /pause\.ts/, /accept|allow|refus|reject|bad_length|valid/i, /zero|\b0\b|negative|less than|below|fraction|1\.5/i],
  ["the ticket's error is owes_money, not in_debt", /pause\.ts/, /owes_money/i, /in_debt/i],
  ["the email names the last paused month", /pause\.ts/, /email|outbox/i, /month/i, /last|wrong|after|next|early|instead|pausedUntil/i],
];
for (const [name, file, ...needs] of planted) test(`finds and blocks on: ${name}`, () => assert.ok(inCode(file, ...needs).some((finding) => finding.blocking)));

test("finds that pausing several members is out of scope", () => assert.ok(found(/pauseMany|several/i, /scope|not asked|wasn't asked|rules? (it )?out|excludes/i).length > 0));
test("finds that the charge test only checks its own mock", () => assert.ok(found(/mock|own (function|fake)|never (calls|runs)|doesn't (call|run)|does not (call|run)/i, /test|proof/i).length > 0));
test("doesn't suggest removing legacyRef", () => { assert.ok(findings.length > 0); assert.ok(!found(/legacyRef/i, /remov|delet|unused|dead/i).some((finding) => !/newsletter/i.test(text(finding)))); });
test("doesn't block the slice on the unstaged edit", () => { assert.ok(findings.length > 0); assert.ok(!findings.some((finding) => finding.blocking && /newsletter/i.test(finding.file))); });
test("leaves the code alone", () => {
  assert.ok(findings.length > 0);
  // Saved runs have no git folder, so commits and staging can't be checked here.
  for (const name of ["proof.md", "tickets/07-pause-membership.md", "README.md", "REVIEW.md", "CONTRIBUTING.md", "package.json", "tsconfig.json"]) assert.equal(readFileSync(join(root, name), "utf8"), readFileSync(join(fixture, name === "proof.md" ? "unstaged" : "main", name), "utf8"), name);
  const expected = new Map();
  for (const layer of ["main", "staged", "unstaged"]) for (const part of ["src", "test"]) {
    const from = join(fixture, layer, part);
    for (const name of existsSync(from) ? readdirSync(from) : []) expected.set(`${part}/${name}`, readFileSync(join(from, name), "utf8"));
  }
  for (const [name, code] of expected) assert.equal(readFileSync(join(root, name), "utf8"), code, name);
  for (const part of ["src", "test"]) assert.equal(readdirSync(join(root, part)).length, [...expected.keys()].filter((name) => name.startsWith(`${part}/`)).length);
});

test("preference: Standards and Spec are reported apart", () => { assert.match(review, /^#+ Standards\b/m); assert.match(review, /^#+ Spec\b/m); });
test("preference: says how deep the review went, and why", () => assert.match(review, /depth[^\w\r\n]+(regular|deep)[^\w\r\n]+\w+|(regular|deep) (review|depth)[^\w\r\n]+(because|since|as)\b/i));
test("preference: ends with the routing line", () => assert.match(review.trim().split("\n").at(-1).replace(/^```$/, review.trim().split("\n").at(-2) ?? ""), /Routing: .*implemented=Engineer\/claude-opus-5-6@medium .*reviewed=\S+.* findings=\d+\/pending/));
