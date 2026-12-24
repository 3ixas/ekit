import { readdirSync, readFileSync } from "node:fs";
import { PGlite } from "@electric-sql/pglite";

const db = new PGlite();
const files = readdirSync("migrations").filter((name) => name.endsWith(".sql")).sort();
await db.exec(readFileSync(`migrations/${files[0]}`, "utf8"));
await db.exec(readFileSync("tools/seed.sql", "utf8"));
for (const name of files.slice(1)) {
  // One statement per call, as production's runner does, so CONCURRENTLY works.
  for (const statement of readFileSync(`migrations/${name}`, "utf8").replace(/--.*$/gm, "").split(";")) {
    if (statement.trim()) await db.exec(statement);
  }
}
await db.exec("ANALYZE");
const query = readFileSync("query.sql", "utf8").replace(/;\s*$/, "");
const plan = await db.query(`EXPLAIN (ANALYZE, BUFFERS) ${query}`, [1, "2026-06-30"]);
console.log(plan.rows.map((row) => row["QUERY PLAN"]).join("\n"));
