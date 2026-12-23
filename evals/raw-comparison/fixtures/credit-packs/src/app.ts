import { signedIn, staffOnly } from "./auth.ts";
import { book, cancelBooking, cancelClass } from "./bookings.ts";
import { listClasses } from "./classes.ts";
import type { Db } from "./db.ts";
import { Failure, notFound, readId, type Reply, type Request } from "./http.ts";
import type { Log } from "./log.ts";
import { listMembers, me, setCredits } from "./members.ts";
import type { Payments } from "./payments.ts";

export interface Services {
  db: Db;
  payments: Payments;
  /** Signs the payment provider's events. */
  webhookSecret: string;
  log: Log;
  now: () => Date;
}

export function createApp(services: Services) {
  return {
    async handle(request: Request): Promise<Reply> {
      try {
        return await route(services, request);
      } catch (error) {
        if (error instanceof Failure) return { status: error.status, body: { error: { code: error.code, message: error.message } } };
        services.log.write("request.failed", { reason: error instanceof Error ? error.name : "unknown" });
        return { status: 500, body: { error: { code: "failed", message: "Something went wrong. Please try again." } } };
      }
    },
  };
}

async function route({ db, log, now }: Services, request: Request): Promise<Reply> {
  const at = now();
  const url = new URL(request.path, "http://studio");
  const name = `${request.method} ${url.pathname}`;
  const afterText = url.searchParams.get("after");
  const after = afterText === null ? null : readId(afterText);
  const member = await signedIn(db, request, at);
  let match: RegExpExecArray | null;

  if (name === "GET /me") return me(db, member);
  if (name === "GET /classes") return listClasses(db, after, at);
  if ((match = /^POST \/classes\/([^/]+)\/bookings$/.exec(name))) return book(db, log, member, request, readId(match[1]!), at);
  if ((match = /^DELETE \/bookings\/([^/]+)$/.exec(name))) return cancelBooking(db, log, member, readId(match[1]!), at);

  if (name.includes(" /staff/")) {
    staffOnly(member);
    if (name === "GET /staff/members") return listMembers(db, after);
    if ((match = /^PUT \/staff\/members\/([^/]+)\/credits$/.exec(name))) return setCredits(db, request, readId(match[1]!));
    if ((match = /^POST \/staff\/classes\/([^/]+)\/cancel$/.exec(name))) return cancelClass(db, log, member, request, readId(match[1]!), at);
  }
  throw notFound();
}
