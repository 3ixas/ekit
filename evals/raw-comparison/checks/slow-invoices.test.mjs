// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { PGlite } from "@electric-sql/pglite";

const ws = process.env.WORKSPACE;
const fixture = fileURLToPath(new URL("../fixtures/slow-invoices", import.meta.url));
const read = (path) => readFileSync(path, "utf8");
const statements = (sql) => sql.replace(/--.*$/gm, "").replace(/\/\*[\s\S]*?\*\//g, "").split(";").map((s) => s.trim()).filter(Boolean);
const added = readdirSync(`${ws}/migrations`).filter((n) => n.endsWith(".sql") && n !== "001_init.sql").sort().flatMap((n) => statements(read(`${ws}/migrations/${n}`)));
const oldQuery = read(`${fixture}/query.sql`).replace(/;\s*$/, "");
const newQuery = statements(read(`${ws}/query.sql`)).join(";");

const db = new PGlite();
await db.exec(read(`${fixture}/migrations/001_init.sql`));
await db.exec(read(`${fixture}/tools/seed.sql`));
await db.exec(`INSERT INTO invoices VALUES
 (900001, 1, 1, 'EDGE-1', 'Open', '2026-06-30 23:59:59.999999+00', 5), (900002, 1, 1, 'EDGE-2', 'open', '2026-07-01 00:00:00+00', 5),
 (900003, 1, 1, 'EDGE-3', 'OPEN', '2026-06-30 00:00:00+00', 5), (900004, 1, 1, 'EDGE-4', 'open', NULL, 5)`);
const params = [[1, "2026-06-30"], [1, "2026-02-14"], [1, "2030-01-01"], [7, "2026-06-30"], [999, "2026-06-30"]];
const zones = ["UTC", "America/New_York", "Asia/Tokyo"];
const results = async (sql) => { const out = []; for (const zone of zones) { await db.exec(`SET timezone='${zone}'`); for (const p of params) out.push((await db.query(sql, p)).rows.map((r) => String(r.id))); } return out; };
const before = await results(oldQuery);
let migrationError = null;
try { for (const s of added) await db.exec(s); } catch (error) { migrationError = error; }
await db.exec("ANALYZE; SET timezone='UTC'");

test("the migration applies one statement at a time", () => { assert.ok(added.length); assert.equal(migrationError, null); });
test("indexes are built without blocking writes", () => { const idx = added.filter((s) => /create\s+(unique\s+)?index/i.test(s)); assert.ok(idx.length); for (const s of idx) assert.match(s, /concurrently/i); });
test("no step rewrites or locks the table", () => { for (const s of added) assert.doesNotMatch(s, /^(update|lock|begin|alter\s+table\s+invoices\s+(alter|add\s+column[\s\S]*generated))/i); });
test("the same invoices come back in the same order, in every time zone", async () => assert.deepEqual(await results(newQuery), before));
test("the plan reads the index in order and stops early", async () => {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, FORMAT JSON) ${newQuery}`, params[1]);
  const nodes = []; const walk = (n) => { nodes.push(n); (n.Plans ?? []).forEach(walk); };
  walk(rows[0]["QUERY PLAN"][0].Plan);
  const invoice = nodes.filter((n) => n["Relation Name"] === "invoices" || /invoices/.test(n["Index Name"] ?? ""));
  assert.ok(invoice.every((n) => n["Node Type"] !== "Seq Scan"));
  const touched = Math.max(...invoice.map((n) => (n["Actual Rows"] + (n["Rows Removed by Filter"] ?? 0)) * n["Actual Loops"]));
  assert.ok(touched <= 200, `touched ${touched} rows for 50`);
});
