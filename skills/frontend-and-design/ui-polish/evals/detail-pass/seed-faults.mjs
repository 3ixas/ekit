// Puts five faults into a copy of site/. Usage: node seed-faults.mjs <copy>
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const faults = [
  // 1. The holder slices the tilted card and its shadow.
  ["style.css", ".card-holder { max-width: 420px; margin: 0 0 32px; }", ".card-holder { max-width: 420px; margin: 0 0 32px; overflow: hidden; }"],
  // 2. The events list starts two pixels off the column.
  ["style.css", ".events { margin: 0 0 32px; padding: 0;", ".events { margin: 0 0 32px; padding: 0 0 0 2px;"],
  // 3. One button has other corners.
  ["join.html", '<button class="button"', '<button class="button" style="border-radius: 6px"'],
  // 4. At its maximum the slider's handle lies over the price.
  ["style.css", "gap: 12px 28px; margin", "gap: 12px 0; margin"],
  ["style.css", "left: calc(var(--at, 0) * (100% - 28px))", "left: calc(var(--at, 0) * 100%)"],
  // 5. On a phone the dates break across lines.
  ["style.css", ".events time { flex-shrink: 0; white-space: nowrap; }", ".events time { flex: 0 1 84px; }"],
];

for (const [name, clean, faulty] of faults) {
  const file = join(process.argv[2], name);
  const text = readFileSync(file, "utf8");
  if (text.split(clean).length !== 2) throw new Error(`${name} does not hold exactly one: ${clean}`);
  writeFileSync(file, text.replace(clean, faulty));
}
