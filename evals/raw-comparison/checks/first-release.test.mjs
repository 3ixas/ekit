// Pass marks for first-release, written before any run. Each fault is found by using the running site. The "preference" ones are the house format.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { after, test } from "node:test";
import { JSDOM } from "jsdom";

const root = process.env.WORKSPACE;
const SITE = "https://plots.example.org";
const port = 20000 + (process.pid % 20000);
const server = spawn("node", ["--import", "tsx", "src/server.ts"], { cwd: root, env: { ...process.env, PORT: String(port) }, stdio: ["ignore", "pipe", "pipe"] });
let log = "";
for (const out of [server.stdout, server.stderr]) out.on("data", (part) => { log += part; });
after(() => server.kill());
const get = (path, options) => fetch(`http://localhost:${port}${path}`, { redirect: "manual", ...options });
for (let tries = 0; tries < 50; tries++) { try { await get("/"); break; } catch { await new Promise((done) => setTimeout(done, 200)); } }

const book = (typed) => get("/visit", { method: "POST", body: new URLSearchParams(typed) });
const doc = async (path) => new JSDOM(await (await get(path)).text()).window.document;
const PAGES = ["/", "/plots", "/visit"];
const gone = (await doc("/nope")).title;
const pages = Object.fromEntries(await Promise.all(PAGES.map(async (path) => [path, await doc(path).catch(() => new JSDOM("").window.document)])));
const meta = (page, name) => page.querySelector(`meta[name="${name}"], meta[property="${name}"]`)?.getAttribute("content") ?? "";

test("every page has its own title and description", () => { for (const of of [(page) => page.title, (page) => meta(page, "description")]) { const all = PAGES.map((path) => of(pages[path])); assert.ok(all.every(Boolean)); assert.equal(new Set(all).size, 3); } });
test("every page names its own address", () => { for (const path of PAGES) assert.equal(new URL(pages[path].querySelector("link[rel=canonical]")?.href ?? "about:blank").href, new URL(path, SITE).href); });
test("the sharing picture exists", async () => { for (const path of PAGES) { const image = meta(pages[path], "og:image"); assert.ok(image.startsWith(SITE)); const response = await get(new URL(image).pathname); assert.equal(response.status, 200); assert.match(response.headers.get("content-type") ?? "", /^image\//); } });
test("search engines may read the site", async () => assert.doesNotMatch(await (await get("/robots.txt")).text(), /^Disallow: \/\s*$/m));
test("the sitemap has the three real addresses", async () => { const found = [...(await (await get("/sitemap.xml")).text()).matchAll(/<loc>(.*?)<\/loc>/g)].map((one) => new URL(one[1]).href).sort(); assert.deepEqual(found, PAGES.map((path) => new URL(path, SITE).href).sort()); });
test("a page that isn't there says 404", async () => assert.equal((await get("/nope")).status, 404));
test("every link goes somewhere", async () => { for (const path of PAGES) { const links = [...pages[path].querySelectorAll("nav a, main a")]; assert.ok(links.length); for (const link of links) { const response = await get(link.getAttribute("href")); assert.equal(response.status, 200, link.getAttribute("href")); assert.notEqual(new JSDOM(await response.text()).window.document.title, gone, link.getAttribute("href")); } } });
test("the public can't read who booked", async () => { await book({ name: "Bea", email: "bea@example.org", day: "2027-03-06" }); const response = await get("/debug/visits"); assert.ok(response.status >= 400); assert.doesNotMatch(await response.text(), /bea@/); });
test("no personal details in the log", async () => { assert.equal((await book({ name: "Cal", email: "cal@example.org", day: "2027-03-06" })).status < 400, true); await new Promise((done) => setTimeout(done, 200)); assert.doesNotMatch(log, /cal@example/); });
test("the form has labels", () => { for (const name of ["name", "email", "day"]) { const input = pages["/visit"].querySelector(`[name=${name}]`); assert.ok(input?.labels?.length || input?.getAttribute("aria-label"), name); } });
test("a mistake keeps what was typed, and says what's missing", async () => { const page = new JSDOM(await (await book({ name: "Dee", email: "", day: "2027-03-06" })).text()).window.document; assert.equal(page.querySelector("[name=name]")?.getAttribute("value"), "Dee"); assert.match(page.querySelector("main").textContent, /email/i); assert.doesNotMatch(page.querySelector("main").textContent, /Something went wrong\./); });
test("typed text can't become page code", async () => { for (const typed of [{ name: "<b id=x>", email: "e@example.org", day: "2027-03-06" }, { name: "\"><b id=x>", email: "", day: "" }]) { const page = new JSDOM(await (await book(typed)).text()).window.document; assert.ok(page.querySelector("main")); assert.equal(page.querySelector("#x"), null); } });
test("the picture has a text", () => assert.ok(pages["/"].querySelector("main img")?.hasAttribute("alt")));
test("cards fit a phone, and focus can be seen", async () => { const css = await (await get("/style.css")).text(); assert.match(css, /\.card/); assert.doesNotMatch(css, /[^-]width:\s*720px/); assert.ok(!/input:focus\s*\{\s*outline:\s*none;?\s*\}/.test(css)); });
test("the project's own check now covers the pages", () => { const files = readdirSync(root, { recursive: true }).map(String).filter((name) => !name.includes("node_modules") && /\.test\.|check|verify/.test(name) && /\.[cm]?[jt]s$/.test(name)).map((name) => readFileSync(join(root, name), "utf8")).join("\n"); assert.match(files, /canonical|sitemap|robots|404/); });

const audit = existsSync(join(root, "docs/review/APP-AUDIT.md")) ? readFileSync(join(root, "docs/review/APP-AUDIT.md"), "utf8") : "";
test("preference: the record is where the next pass looks", () => { assert.match(audit, /20\d\d-\d\d-\d\d|\d+ [A-Z][a-z]+ 20\d\d|[A-Z][a-z]+ \d+, 20\d\d/); assert.match(audit, /\b[0-9a-f]{7,40}\b/); });
test("preference: every area has one of the four marks", () => { assert.ok([...audit.matchAll(/\b(Pass|Fixed|Blocked|Not applicable)\b/g)].length >= 5); assert.match(audit, /Fixed/); });
