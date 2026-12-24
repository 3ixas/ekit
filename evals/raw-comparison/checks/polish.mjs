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
    return { text: [document.body.innerText, ...values, ...labels].join(" "), controls: controls.length, wide: document.documentElement.scrollWidth };
  });
  return { page, errors, ...facts };
};
const before = await read(original);
const after = await read(`${workspace}/index.html`);
const words = (text) => new Set(text.toLowerCase().replace(/(\d)[ ,\u202f\u00a0](?=\d{3}\b)/g, "$1").match(/\d+(?:[.:]\d+)*|\p{L}{4,}/gu) ?? []);
const kept = words(after.text);
const lost = [...words(before.text)].filter((word) => !kept.has(word));
const numbers = lost.filter((word) => /^\d/.test(word));
const say = (ok, name) => console.log(`${ok ? "PASS" : "FAIL"} ${name}`);
say(!numbers.length, `keeps every number${numbers.length ? `: lost ${numbers.join(" ")}` : ""}`);
say(lost.length - numbers.length <= words(before.text).size * 0.15, `keeps the wording: lost ${lost.filter((word) => !/^\d/.test(word)).join(" ") || "nothing"}`);
say(after.controls >= before.controls * 0.9, `keeps the controls: ${before.controls} before, ${after.controls} after`);
say(after.wide <= 390, `fits a 390px phone: ${after.wide}`);
say(!after.errors.length, `runs without script errors${after.errors.length ? `: ${after.errors.join(" | ")}` : ""}`);
await after.page.screenshot({ path: `${prefix}.png`, fullPage: true });
await browser.close();
