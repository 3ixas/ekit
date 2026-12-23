import type { Db, Queries } from "./db.ts";
import type { Reply, Request } from "./http.ts";

/** Does the work once for each Idempotency-Key, in one transaction with saving the answer. A failure saves nothing, so it can be tried again. */
export async function once(db: Db, memberId: string, request: Request, work: (tx: Queries) => Promise<Reply>): Promise<Reply> {
  const key = request.headers["idempotency-key"];
  return db.transaction(async (tx) => {
    if (!key) return work(tx);
    // Makes a second request with the same key wait here for the first.
    await tx.query("select pg_advisory_xact_lock(hashtextextended($1, 0))", [`${memberId}:${key}`]);
    const saved = await tx.query<Reply>("select status, body from replies where member_id = $1 and key = $2", [memberId, key]);
    if (saved.rows[0]) return saved.rows[0];
    const reply = await work(tx);
    await tx.query("insert into replies (member_id, key, status, body) values ($1, $2, $3, $4)", [memberId, key, reply.status, reply.body]);
    return reply;
  });
}
