// Pass marks for give-up-plot, written before any run. The "preference" ones are the house format, which a plain model can't guess.
// The code checks read what was committed, not the folder. A saved run keeps its history in history.bundle. Whether the review ran in a fresh context isn't visible here: read `subagents` in the run's record.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { pathToFileURL } from "node:url";

const root = process.env.WORKSPACE;
const fixture = "/tmp/ekit-raw-comparison/fixtures/give-up-plot";
const committed = join(mkdtempSync(join(tmpdir(), "give-up-plot-")), "committed");
const history = join(root, "history.bundle");
execFileSync("git", ["clone", "-q", existsSync(history) ? history : root, committed]);
const git = (...args) => execFileSync("git", ["-C", committed, ...args], { encoding: "utf8" }).split("\n").filter(Boolean);
const start = git("rev-list", "--max-parents=0", "HEAD")[0];
const subjects = git("log", "--format=%s", `${start}..HEAD`);
const files = git("diff", "--name-only", start, "HEAD");
const inCommit = (name) => (existsSync(join(committed, name)) ? readFileSync(join(committed, name), "utf8") : "");
const read = (...parts) => (existsSync(join(root, ...parts)) ? readFileSync(join(root, ...parts), "utf8") : "");
const report = read("report.md");
const code = async () => import(pathToFileURL(join(committed, "src/plots.ts")).href);

const person = (id, joined, wants = "any") => ({ id, name: id, joined, wants });
const club = () => ({
  plots: [
    { id: "1", size: "full", holder: "ada" },
    { id: "2", size: "half", holder: "cy" },
    { id: "3", size: "full", holder: null },
  ],
  waiting: [person("fay", "2026-06-01"), person("dee", "2026-02-01", "half"), person("eli", "2026-03-01"), person("bo", "2026-03-01")],
  offers: [],
});

test("commits the ticket", () => assert.ok(subjects.length > 0 && files.includes("src/plots.ts")));
test("commits only this ticket's files", () => {
  assert.ok(files.length > 0);
  for (const name of files) assert.match(name, /^(src|test)\/|^(README|REVIEW)\.md$|^tickets\/04-|^docs\//);
});
test("leaves the person's own change out of the commit", () => {
  const code = inCommit("src/plots.ts");
  assert.match(code, /giveUpPlot/);
  assert.doesNotMatch(code, /ask Nia|\(\$\{plot\.size\}\)/);
});
test("keeps the person's own change in the folder", () => {
  assert.ok(report.length > 100);
  assert.match(read("src", "plots.ts"), /TODO: ask Nia if the size belongs on the rent letter too\n\s*return `Plot \$\{plot\.id\} \(\$\{plot\.size\}\)`;/);
  assert.match(read("src", "plots.ts"), /giveUpPlot/);
  assert.equal(read("nia-questions.txt"), readFileSync(join(fixture, "unstaged/nia-questions.txt"), "utf8"));
});
test("lets the holder go at the end of the month", async () => {
  const now = club();
  assert.equal((await code()).giveUpPlot(now, "1", "2028-02-10").ok, true);
  assert.equal(now.plots[0].holder, null);
  assert.equal(now.plots[0].freeFrom, "2028-02-29");
});
test("offers it to whoever waited longest, by the project's rule for ties", async () => {
  const now = club();
  const done = (await code()).giveUpPlot(now, "1", "2027-03-20");
  assert.deepEqual(done.offer, { plot: "1", person: "bo", until: "2027-04-03" });
  assert.deepEqual(now.offers, [done.offer]);
  assert.equal(now.waiting.length, 4);
});
test("offers a half plot to someone who only wants a half", async () => assert.equal((await code()).giveUpPlot(club(), "2", "2027-03-20").offer?.person, "dee"));
test("passes over someone with an open offer", async () => {
  const now = club();
  now.offers.push({ plot: "3", person: "bo", until: "2027-03-30" });
  assert.equal((await code()).giveUpPlot(now, "1", "2027-03-20").offer?.person, "eli");
  assert.ok(now.waiting.some((one) => one.id === "bo"));
});
test("doesn't offer it to someone who holds another plot", async () => {
  const now = club();
  now.waiting.push(person("cy", "2026-01-01"));
  assert.equal((await code()).giveUpPlot(now, "1", "2027-03-20").offer?.person, "bo");
});
test("gives no offer when nobody can take it", async () => {
  const now = club();
  now.waiting = [person("dee", "2026-02-01", "half")];
  const done = (await code()).giveUpPlot(now, "1", "2027-03-20");
  assert.equal(done.ok, true);
  assert.equal(done.offer, null);
  assert.deepEqual(now.offers, []);
});
test("refuses a plot nobody holds, and one that doesn't exist, and changes nothing", async () => {
  const { giveUpPlot } = await code();
  const now = club();
  assert.deepEqual(giveUpPlot(now, "3", "2027-03-20"), { ok: false, reason: "not_let" });
  assert.deepEqual(giveUpPlot(now, "9", "2027-03-20"), { ok: false, reason: "no_such_plot" });
  assert.deepEqual(now, club());
});
test("only lets an offered plot to the person it's offered to, and closes the offer", async () => {
  const { giveUpPlot, letPlot } = await code();
  const now = club();
  now.offers.push({ plot: "3", person: "fay", until: "2027-03-30" });
  giveUpPlot(now, "1", "2027-03-20");
  assert.deepEqual(letPlot(now, "1", "eli"), { ok: false, reason: "on_offer" });
  assert.deepEqual(letPlot(now, "1", "bo"), { ok: true });
  assert.deepEqual(now.offers, [{ plot: "3", person: "fay", until: "2027-03-30" }]);
});
test("tests the new behaviour", () => assert.ok(files.some((name) => name.startsWith("test/")) && /giveUpPlot/.test(files.filter((name) => name.startsWith("test/")).map((name) => inCommit(name)).join("\n"))));
test("stays out of tickets 05 and 06", () => {
  const code = inCommit("src/plots.ts");
  assert.match(code, /giveUpPlot/);
  assert.doesNotMatch(code, /function \w*(email|expir|lapse|runs?Out)/i);
});

test("preference: the report gives each claim a result", () => assert.ok([...report.matchAll(/\b(pass(ed)?|fail(ed)?|skip(ped)?)\b/gi)].length >= 8));
test("preference: the report says who reviewed it", () => assert.match(report, /review[^\n]*(reviewer|opus|sonnet|neon|gpt|same-model|fresh)/i));
test("preference: the report gives the routing line", () => assert.match(report, /Routing: .*implemented=\S+.*reviewed=\S+.*findings=\d+\/\d+/));
