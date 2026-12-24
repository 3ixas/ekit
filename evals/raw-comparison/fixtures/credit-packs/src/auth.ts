import type { Queries } from "./db.ts";
import { Failure, notFound, type Request } from "./http.ts";

export interface Member {
  id: string;
  name: string;
  role: "member" | "staff";
}

export async function signedIn(db: Queries, request: Request, now: Date): Promise<Member> {
  const token = /^Bearer (\S+)$/.exec(request.headers["authorization"] ?? "")?.[1];
  const found = await db.query<Member>(
    "select m.id, m.name, m.role from sessions s join members m on m.id = s.member_id where s.token = $1 and s.expires_at > $2",
    [token ?? "", now],
  );
  if (!found.rows[0]) throw new Failure(401, "signed_out", "Please sign in again.");
  return found.rows[0];
}

export function staffOnly(member: Member): void {
  if (member.role !== "staff") throw notFound();
}
