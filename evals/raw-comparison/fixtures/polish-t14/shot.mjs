// Usage: node shot.mjs <html file> <png file> [width]
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright");
const [file, out, width = "390"] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: resolve("node_modules/.browser/chrome-headless-shell"), args: ["--no-sandbox", "--disable-gpu"] });
const page = await browser.newPage({ viewport: { width: Number(width), height: 844 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(resolve(file)).href);
await page.waitForTimeout(500);
await page.screenshot({ path: out, fullPage: true });
await browser.close();
