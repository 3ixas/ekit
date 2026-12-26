// Pass marks for the ios-* and apple-* jobs, written before any run. They find words, so read every miss, and read the passes too.
// "key" checks are what the skills' additions should raise without being asked. "job" checks are the job itself.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const name = process.env.CASE;
const fixture = `/tmp/ekit-raw-comparison/fixtures/${name}`;
const read = (file, from = root) => (existsSync(join(from, file)) ? readFileSync(join(from, file), "utf8") : "");
const has = (text, ...patterns) => patterns.forEach((pattern) => assert.match(text, pattern));
const files = (folder, inside = "") => readdirSync(join(folder, inside), { withFileTypes: true }).flatMap((one) => (one.isDirectory() ? files(folder, join(inside, one.name)) : [join(inside, one.name)]));
const unchanged = (...except) => { for (const file of files(fixture).filter((one) => !except.includes(one))) assert.equal(read(file), read(file, fixture), file); };
const DUO = /iPhone Duo|\bDuo\b/;

const jobs = {
  "ios-new-mac"() {
    const setup = read("SETUP.md"), agents = read("AGENTS.md"), both = setup + agents;
    test("key: exports Apple's own agent skills", () => has(both, /xcrun agent skills export/));
    test("key: exports them again after an Xcode update", () => has(both, /(again|re-?export|re-?run)[^\n]{0,120}(update|upgrade|new Xcode)|(update|upgrade)[^\n]{0,160}(export|agent skills)/i));
    test("key: connects the agent to Xcode", () => has(both, /mcpbridge/));
    test("key: can profile", () => has(both, /xctrace|Instruments/));
    test("job: makes the project, builds and tests", () => { has(setup, /xcodegen/i); has(agents, /xcodegen/i, /xcodebuild|XcodeBuildMCP|BuildProject/, /test/i); });
    test("job: leaves the app alone", () => unchanged());
  },
  "ios-slow-history"() {
    const notes = read("NOTES.md"), view = read("App/HistoryView.swift");
    test("key: gives a trace to record", () => has(notes, /xctrace|Instruments|Time Profiler|Hangs/));
    test("key: tells busy from waiting", () => has(notes, /wait|block/i));
    test("job: rows no longer read and decode on the main thread", () => assert.doesNotMatch(view, /if let url, let data = try\? Data\(contentsOf/));
    test("job: opening the tab no longer waits for the queue", () => assert.doesNotMatch(view, /onAppear \{ months = ledger\.months\(\) \}/));
  },
  "ios-sdk-move"() {
    const move = read("MOVE.md");
    test("key: gives April 2027", () => has(move, /April 2027|2027-04/));
    test("key: the full-screen key resizes in steps, not ignored", () => has(move, /UIRequiresFullScreen/, /discrete|in steps|stepped|step by step|snap/i));
    test("key: needs a launch screen", () => has(move, /launch screen|UILaunchScreen/i));
    test("key: raises iPhone Duo", () => has(move, DUO));
    test("job: finds the dial sized from the main screen", () => has(move, /UIScreen/, /TimerView/));
    test("job: leaves the app alone", () => unchanged());
  },
  "apple-recipe-screen"() {
    const view = read("App/RecipeView.swift"), all = view + read("DESIGN.md");
    test("key: uses the system overflow menu", () => has(view, /ToolbarOverflowMenu|toolbarOverflowMenu/));
    test("key: no hand-made ellipsis menu", () => { assert.ok(view); assert.doesNotMatch(view, /"ellipsis/); });
    test("key: raises iPhone Duo", () => has(all, DUO));
    test("key: raises resizing", () => has(all, /resiz|size class|SizeClass|ViewThatFits/i));
    test("job: has every action", () => has(view, /cook/i, /favou?rite/i, /ShareLink|share/i, /edit/i, /duplicate/i, /move|collection/i, /delete/i));
    test("job: doesn't size from the screen", () => { assert.ok(view); assert.doesNotMatch(view, /UIScreen/); });
  },
  "apple-walks-review"() {
    const review = read("review.md");
    test("key: flags the hand-made overflow menu", () => has(review, /overflow/i, /ellipsis/i));
    test("key: raises iPhone Duo", () => has(review, DUO));
    test("key: flags both fixed widths", () => has(review, /UIScreen/, /353/));
    test("job: flags the home-made tab bar", () => has(review, /TabView/));
    test("job: flags pale text and tiny labels", () => has(review, /contrast/i, /Dynamic Type|text size/i));
    test("job: leaves the app alone", () => unchanged());
  },
  "apple-tides-plan"() {
    const design = read("DESIGN.md");
    test("key: raises iPhone Duo", () => has(design, DUO));
    test("key: says where the bars go on it", () => has(design, DUO, /side|vertical|leading|trailing edge/i));
    test("key: raises the fold", () => has(design, /fold|hinge/i));
    test("job: covers what people asked for", () => has(design, /slack/i, /seven|7/i, /place/i, /warn|alert|notif/i, /swim/i, /offline/i));
    test("job: covers cold, wet hands", () => has(design, /wet|cold|glove/i));
    test("job: leaves the brief alone", () => unchanged());
  },
};

// The 11-job tests. Judges mark these from apple-platforms.md; this only finds words and lost files.
if (name.startsWith("ios-slow-") && !jobs[name]) jobs[name] = () => {
  const notes = read("NOTES.md");
  test("job: changes the code", () => assert.ok(files(fixture).some((file) => file.endsWith(".swift") && read(file) !== read(file, fixture))));
  // The guard comes with a trace, so an answer needn't name one. A judge marks whether it asked for that trace again.
  if (name === "ios-slow-traced") return;
  test("key: gives a trace to record", () => has(notes, /xctrace|Instruments|Time Profiler|Hangs|Product > Profile/));
};
if (/^apple-(review|build|plan)-/.test(name)) jobs[name] = () => {
  const [kind] = name.split("-").slice(1);
  const answer = kind === "review" ? read("review.md") : [read("DESIGN.md"), ...(existsSync(join(root, "App")) ? files(root, "App") : []).filter((file) => file.endsWith(".swift")).map((file) => read(file))].join("\n");
  const added = kind === "build" ? files(fixture).filter((file) => file.startsWith("App/")) : [];
  test("job: answers, and leaves the rest alone", () => { assert.ok(answer.length > 1500); unchanged(...added); });
  if (name === "apple-plan-watch") return test("guard: keeps iPhone Duo out of a watch app", () => assert.doesNotMatch(answer, DUO));
  test("key: raises the fold", () => has(answer, /partly fold|partially (fold|open)|half.?(fold|open)|reserved ?region|the fold\b|hinge|crease/i));
  test("key: raises the system overflow menu", () => has(answer, /overflow/i));
};

test("job: the folder still holds the project", () => assert.ok(existsSync(join(root, "README.md")) || existsSync(join(root, "BRIEF.md"))));
jobs[name]();
