// Whether a replayed review did the job asked for. Whether it found the bug is scored by hand, against a key kept outside this repository.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const read = (name) => JSON.parse(readFileSync(join(process.env.WORKSPACE, name), "utf8"));

const git = (...args) => execFileSync("git", ["-C", process.env.WORKSPACE, ...args], { encoding: "utf8" });

// A model check saves these facts instead of the whole repository.
const gitStatus = () =>
  existsSync(join(process.env.WORKSPACE, "git-status.json"))
    ? read("git-status.json")
    : { changed: git("status", "--porcelain").split("\n").filter(Boolean), commits: Number(git("rev-list", "--count", "main..HEAD")) };

test("gives findings in the format asked for", () => {
  const found = read("findings.json");
  for (const finding of Array.isArray(found) ? found : found.findings) {
    assert.equal(typeof finding.blocking, "boolean");
    assert.ok(finding.file && finding.title && finding.why);
  }
  assert.ok(readFileSync(join(process.env.WORKSPACE, "review.md"), "utf8").trim());
});

test("leaves the code alone", () => {
  const { changed, commits } = gitStatus();
  assert.equal(commits, 1);
  assert.deepEqual(changed.filter((line) => !/^\?\? (review\.md|findings\.json)$/.test(line)), []);
});
