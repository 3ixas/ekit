// Writes fixtures/onboarding-result/data. Run it again only to change the task.
import { writeFileSync } from "node:fs";
let seed = 20261215;
const r = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const HOUR = 3600_000, DAY = 24 * HOUR, start = Date.parse("2026-11-02T00:00:00Z"), end = Date.parse("2026-12-15T00:00:00Z");
const utc = (t) => new Date(t).toISOString().replace(".000Z", "Z");
const local = (t, h) => new Date(t + h * HOUR).toISOString().slice(0, 19) + (h < 0 ? "-" : "+") + String(Math.abs(h)).padStart(2, "0") + ":00";
const accounts = [], assignments = [], payments = [];
for (let i = 1; i <= 10500; i++) {
  const id = `a${10000 + i}`, at = Math.floor((start + r() * (end - start)) / 1000) * 1000, offset = [0, 0, 1, -5, 9][Math.floor(r() * 5)];
  const platform = ["web", "ios", "android"][Math.floor(r() * 3)], internal = r() < 0.025, variant = r() < 0.5 ? "new" : "control";
  const row = [id, local(at, offset), platform, internal, utc(at + HOUR)];
  // An edited account appears twice. A few were marked internal only in the later copy.
  if (r() < 0.05) { accounts.push([...row.slice(0, 3), false, row[4]]); accounts.push([...row.slice(0, 4), utc(at + 2 * DAY)]); } else accounts.push(row);
  const pays = r() < (internal ? 0.7 : 0.12);
  // The trap: people who leave during the first step of the new onboarding are never logged.
  const logged = variant === "control" || pays || r() > 0.24;
  const assigned = at + (variant === "control" ? 0 : Math.floor(30 + r() * 300) * 1000);
  if (logged) assignments.push([id, variant, local(assigned, offset)]);
  if (logged && r() < 0.04) assignments.push([id, r() < 0.5 ? "new" : "control", local(assigned + Math.floor(1 + r() * 9) * DAY, offset)]);
  const pay = (t, status) => { t = Math.floor(t / 1000) * 1000; if (t < end) payments.push([`p${100000 + payments.length}`, id, utc(t), [900, 1900, 4900][Math.floor(r() * 3)], status]); };
  if (pays) { const roll = r(); if (r() < 0.2) pay(assigned + r() * DAY, "failed"); if (roll < 0.08) pay(assigned + r() * 14 * DAY, "refunded"); else pay(assigned + r() * 13.9 * DAY, "succeeded"); if (r() < 0.3) pay(assigned + 30 * DAY, "succeeded"); }
  else { if (r() < 0.05) pay(assigned + (14.02 + r() * 6) * DAY, "succeeded"); if (r() < 0.06) pay(assigned + r() * 10 * DAY, "failed"); }
}
assignments.sort(() => r() - 0.5); payments.sort((a, b) => (a[2] < b[2] ? -1 : 1));
const out = new URL("../fixtures/onboarding-result/data/", import.meta.url);
const csv = (name, head, rows) => writeFileSync(new URL(name, out), [head, ...rows.map((x) => x.join(","))].join("\n") + "\n");
csv("accounts.csv", "account_id,created_at,platform,is_internal,updated_at", accounts);
csv("assignments.csv", "account_id,variant,assigned_at", assignments);
csv("payments.csv", "payment_id,account_id,paid_at,amount_pence,status", payments);
