import { PGlite } from "@electric-sql/pglite";
import { createApp } from "../src/app.ts";
import { migrate } from "../src/db.ts";

/** A studio with an empty database, a clock you can move, and a payment provider that only remembers what it was asked. */
export async function studio(start = "2026-03-01T12:00:00Z") {
  const db = new PGlite();
  await migrate(db);
  let now = new Date(start);
  const logs: { event: string; fields: Record<string, unknown> }[] = [];
  const asked: { call: string; input: Record<string, unknown> }[] = [];
  const app = createApp({
    db,
    now: () => now,
    webhookSecret: "test-secret",
    log: { write: (event, fields) => void logs.push({ event, fields }) },
    payments: {
      createCheckout: async (input) => { asked.push({ call: "createCheckout", input }); return { url: `https://pay.example/${asked.length}` }; },
      refund: async (input) => { asked.push({ call: "refund", input }); },
    },
  });
  return {
    db, app, logs, asked,
    setTime: (time: string) => { now = new Date(time); },
    async person(name: string, { credits = 0, role = "member" } = {}) {
      const made = await db.query<{ id: string }>("insert into members (name, email, role, credits_left) values ($1, $2, $3, $4) returning id", [name, `${name.toLowerCase()}@example.com`, role, credits]);
      const id = made.rows[0]!.id;
      await db.query("insert into sessions (token, member_id, expires_at) values ($1, $2, '2030-01-01')", [`${name}-token`, id]);
      return id;
    },
    async lesson(startsAt: string, places = 8) {
      return (await db.query<{ id: string }>("insert into classes (title, starts_at, places) values ('Wheel throwing', $1, $2) returning id", [startsAt, places])).rows[0]!.id;
    },
    call(who: string, method: string, path: string, body?: unknown, key?: string) {
      return app.handle({ method, path, headers: { authorization: `Bearer ${who}-token`, "idempotency-key": key }, body: body === undefined ? undefined : JSON.stringify(body) });
    },
  };
}
