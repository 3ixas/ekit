import type { Member } from "./auth.ts";
import type { Queries } from "./db.ts";
import { invalid, notFound, readBody, type Reply, type Request } from "./http.ts";
import { PAGE, page } from "./pages.ts";

interface MemberRow {
  id: string;
  name: string;
  credits_left: number;
}

const shown = (row: MemberRow) => ({ id: row.id, name: row.name, creditsLeft: row.credits_left });

export async function me(db: Queries, member: Member): Promise<Reply> {
  const found = await db.query<MemberRow>("select id, name, credits_left from members where id = $1", [member.id]);
  return { status: 200, body: shown(found.rows[0]!) };
}

export async function listMembers(db: Queries, after: string | null): Promise<Reply> {
  const found = await db.query<MemberRow>("select id, name, credits_left from members where $1::uuid is null or id > $1 order by id limit $2", [after, PAGE + 1]);
  const { rows, next } = page(found.rows, (row) => row.id);
  return { status: 200, body: { members: rows.map(shown), next } };
}

export async function setCredits(db: Queries, request: Request, memberId: string): Promise<Reply> {
  const { credits } = readBody(request);
  if (typeof credits !== "number" || !Number.isInteger(credits) || credits < 0 || credits > 1000) throw invalid("Credits must be a whole number from 0 to 1000.");
  const found = await db.query<MemberRow>("update members set credits_left = $2 where id = $1 returning id, name, credits_left", [memberId, credits]);
  if (!found.rows[0]) throw notFound();
  return { status: 200, body: { creditsLeft: found.rows[0].credits_left } };
}
