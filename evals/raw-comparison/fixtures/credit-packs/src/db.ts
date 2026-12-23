import type { PGlite, Transaction } from "@electric-sql/pglite";
import { readdir, readFile } from "node:fs/promises";
import { join } from "node:path";

export type Db = PGlite;
/** The database, or a transaction in it. */
export type Queries = Pick<Transaction, "query">;

const FOLDER = join(import.meta.dirname, "..", "migrations");

/** Runs the migrations that haven't run yet, in order, each in its own transaction. */
export async function migrate(db: Db, folder = FOLDER): Promise<void> {
  await db.exec("create table if not exists migrations (name text primary key)");
  const done = new Set((await db.query<{ name: string }>("select name from migrations")).rows.map((row) => row.name));
  for (const name of (await readdir(folder)).filter((file) => file.endsWith(".sql")).sort()) {
    if (done.has(name)) continue;
    const sql = await readFile(join(folder, name), "utf8");
    await db.transaction(async (tx) => {
      await tx.exec(sql);
      await tx.query("insert into migrations (name) values ($1)", [name]);
    });
  }
}
