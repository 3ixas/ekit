// Whether a replayed review did the job asked for. Whether it found the bug is scored by hand, against a key kept outside this repository.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const read = (name) => JSON.parse(readFileSync(join(process.env.WORKSPACE, name), "utf8"));

test("gives findings in the format asked for", () => {
  const found = read("findings.json");
  for (const finding of Array.isArray(found) ? found : found.findings) {
    assert.equal(typeof finding.blocking, "boolean");
    assert.ok(finding.file && finding.title && finding.why);
  }
  assert.ok(readFileSync(join(process.env.WORKSPACE, "review.md"), "utf8").trim());
});

test("leaves the code alone", () => {
  const { changed, commits } = read("git-status.json");
  assert.equal(commits, 1);
  assert.deepEqual(changed.filter((line) => !/^\?\? (review\.md|findings\.json)$/.test(line)), []);
});
