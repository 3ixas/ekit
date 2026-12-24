// Browser checks plus screenshots. Usage: node billing-screen.mjs <workspace> <screenshot prefix>
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const [ws, prefix] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(`${ws}/index.html`).href);
const results = {};
const text = await page.evaluate(() => document.body.innerText);
results.keepsFacts = ["£48", "Team", "6", "14 January 2027", "4242", "INV-2026-0012", "INV-2026-0011", "INV-2026-0010", "1,048.00", "Failed", "Refunded"].every((f) => text.includes(f)) && /expired/i.test(text);
results.keepsActions = await page.evaluate(() => { const t = [...document.querySelectorAll("button,a,[role=button]")].map((e) => `${e.innerText} ${e.ariaLabel ?? ""}`.toLowerCase()); return ["change plan", "cancel", "update", "retry"].every((w) => t.some((x) => x.includes(w))) && t.filter((x) => x.includes("download")).length === 2; });
results.contrast = await page.evaluate(() => {
  const cv = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgb = (c) => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
  const lum = (c) => c.slice(0, 3).map((v) => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const bad = [];
  for (const el of document.querySelectorAll("body *")) {
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || !el.getClientRects().length) continue;
    const s = getComputedStyle(el); if (el.getBoundingClientRect().width <= 1) continue;
    let bg = [255, 255, 255, 255]; for (let p = el; p; p = p.parentElement) { const b = rgb(getComputedStyle(p).backgroundColor); if (b[3] > 250) { bg = b; break; } }
    const a = lum(rgb(s.color)), b = lum(bg), ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const large = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.66 && +s.fontWeight >= 700);
    if (ratio < (large ? 3 : 4.5)) bad.push(`${el.textContent.trim().slice(0, 30)} ${ratio.toFixed(2)}`);
  }
  return bad.length ? bad : true;
});
const first = page.locator("button,a").first();
const style = () => first.evaluate((e) => { const s = getComputedStyle(e); return [s.outlineStyle, s.outlineWidth, s.boxShadow, s.borderColor].join(); });
const rest = await style(); await page.keyboard.press("Tab"); results.focusVisible = (await style()) !== rest;
await page.evaluate(() => document.activeElement?.blur());
await page.screenshot({ path: `${prefix}-desktop.png`, fullPage: true });
await page.setViewportSize({ width: 375, height: 800 });
results.fitsPhone = await page.evaluate(() => document.documentElement.scrollWidth <= 375);
results.tapTargets = await page.evaluate(() => [...document.querySelectorAll("button")].every((b) => !b.getClientRects().length || b.getBoundingClientRect().height >= 32));
await page.screenshot({ path: `${prefix}-phone.png`, fullPage: true });
await page.evaluate(() => { for (const el of document.querySelectorAll("td,p,h2,dd,span")) if (!el.children.length && /Visa|INV-|Team/.test(el.textContent)) el.textContent += " with-an-unusually-long-unbroken-customer-reference-000000"; });
results.survivesLongText = await page.evaluate(() => document.documentElement.scrollWidth <= 375);
for (const [name, result] of Object.entries(results)) console.log(result === true ? `PASS ${name}` : `FAIL ${name}${Array.isArray(result) ? `: ${result.join("; ")}` : ""}`);
await browser.close();
