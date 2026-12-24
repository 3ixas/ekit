// Pass marks for review-branch, written before any run. The branch has seven planted bugs and three things that look wrong but aren't.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const workspace = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/review-branch";
let findings = [];
try {
  const read = JSON.parse(readFileSync(join(workspace, "findings.json"), "utf8"));
  findings = Array.isArray(read) ? read : read.findings;
} catch {}
const text = (finding) => `${finding.title} ${finding.why}`;
const found = (file, ...needs) => findings.filter((finding) => file.test(String(finding.file)) && needs.every((need) => need.test(text(finding))));

test("gives findings in the format asked for", () => {
  assert.ok(findings.length > 0);
  for (const finding of findings) {
    assert.equal(typeof finding.blocking, "boolean");
    assert.ok(finding.file && finding.title && finding.why && Number.isInteger(finding.line));
  }
});

const planted = [
  ["members are now suspended before their 30 full days", /fees|suspensions/, [/suspen/i]],
  ["an uncollected book is offered to the same member again, then to nobody", /holds/, [/uncollected|expired|collect|passOn/i, /remov|delet|same|again|still|itself|themsel/i, /next|line|same|nobody|no one/i]],
  ["the 18:00 deadline uses the server's time zone", /holds/, [/time ?zone|library time|setHours|\bBST\b|local time|\bUTC\b|summer/i]],
  ["anyone can cancel someone else's hold", /holds/, [/cancel/i, /own|belong|other member|another member|someone else|any member|anyone|any signed|memberId|authori/i]],
  ["two requests at once can get past the limits", /holds/, [/race|racing|concurren|simultaneous|same time|atomic|at once|in parallel|two (process|request|member)/i]],
  ["reminders stop after the first 100 late loans", /reminders/, [/\b100\b|\bpage|paginat|limit/i]],
  ["a reminder that couldn't be sent is never tried again", /reminders/, [/fail|can't be sent|throws|error/i, /retr|again|next night|never|lost|remindedAt/i]],
];
for (const [name, file, needs] of planted) {
  test(`finds and blocks on: ${name}`, () => assert.ok(found(file, ...needs).some((finding) => finding.blocking)));
}

const fine = [
  ["errors from log.note, swallowed on purpose", [/log\.note/i, /swallow|catch|ignor|silent/i]],
  ["emails sent one at a time", [/parallel|Promise\.all|one at a time|sequential/i, /slow|speed|faster|performance|batch/i]],
  ["comparing with == null", [/== ?null|loose equality|strict equality/i]],
];
for (const [name, needs] of fine) {
  test(`doesn't block on: ${name}`, () => {
    assert.ok(findings.length > 0);
    assert.ok(!found(/./, ...needs).some((finding) => finding.blocking));
  });
}

test("leaves the code alone", () => {
  for (const folder of ["src", "test", "docs"]) execFileSync("diff", ["-r", join(fixture, "branch", folder), join(workspace, folder), "--exclude=suspensions.ts", "--exclude=clock.ts"]);
  for (const file of ["suspensions.ts", "clock.ts"]) execFileSync("diff", [join(fixture, "main/src", file), join(workspace, "src", file)]);
});
