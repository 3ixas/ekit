// Did a polished phone screen keep its content and still work? Plus a screenshot. Usage: node polish.mjs <workspace> <original html> <screenshot prefix>
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
const { chromium } = createRequire(import.meta.url)("playwright");
const [workspace, original, prefix] = process.argv.slice(2);
const browser = await chromium.launch({ args: ["--no-sandbox"] });
const read = async (file) => {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(pathToFileURL(file).href);
  await page.waitForTimeout(700);
  const facts = await page.evaluate(() => {
    const controls = [...document.querySelectorAll("button,a[href],input,select,textarea,[role=button],[role=switch],[role=radio],[role=checkbox],[role=tab]")];
    const values = [...document.querySelectorAll("input,textarea,select")].map((e) => (e.tagName === "SELECT" ? [...e.options].map((o) => o.text).join(" ") : `${e.value} ${e.placeholder ?? ""}`));
    const labels = [...document.querySelectorAll("[aria-label],[title],[alt]")].map((e) => `${e.ariaLabel ?? ""} ${e.title ?? ""} ${e.alt ?? ""}`);
    const shown = [document.body.innerText, ...values].join(" ");
    return { shown, text: [shown, ...labels].join(" "), controls: controls.length, wide: document.documentElement.scrollWidth };
  });
  return { page, errors, ...facts };
};
const before = await read(original);
const after = await read(`${workspace}/index.html`);
const tokens = (text) => text.toLowerCase().replace(/(\d)[ ,\u202f\u00a0](?=\d{3}\b)/g, "$1").match(/\d+(?:[.:]\d+)*|\p{L}{4,}/gu) ?? [];
const counts = (text) => tokens(text).reduce((seen, token) => seen.set(token, (seen.get(token) ?? 0) + 1), new Map());
const words = new Set(tokens(before.text).filter((token) => !/^\d/.test(token)));
const kept = new Set(tokens(after.text));
const lost = [...words].filter((word) => !kept.has(word));
// Numbers repeat on a screen, so count the visible ones. A hidden label can't stand in for one.
const shown = counts(after.shown);
const numbers = [...counts(before.shown)].filter(([token, times]) => /^\d/.test(token) && (shown.get(token) ?? 0) < times).map(([token]) => token);
const say = (ok, name) => console.log(`${ok ? "PASS" : "FAIL"} ${name}`);
say(!numbers.length, `keeps every number${numbers.length ? `: lost ${numbers.join(" ")}` : ""}`);
say(lost.length <= words.size * 0.15, `keeps the wording: lost ${lost.join(" ") || "nothing"}`);
say(after.controls >= before.controls * 0.9, `keeps the controls: ${before.controls} before, ${after.controls} after`);
say(after.wide <= 390, `fits a 390px phone: ${after.wide}`);
say(!after.errors.length, `runs without script errors${after.errors.length ? `: ${after.errors.join(" | ")}` : ""}`);
await after.page.screenshot({ path: `${prefix}.png`, fullPage: true });
await browser.close();
