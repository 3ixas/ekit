import type { Db } from "./db.ts";
import { Failure, notFound, type Reply, type Request } from "./http.ts";
import type { Log } from "./log.ts";
import type { Member } from "./auth.ts";
import { once } from "./replies.ts";

const DAY = 24 * 60 * 60 * 1000;

interface ClassRow {
  id: string;
  starts_at: Date;
  places: number;
}

export async function book(db: Db, log: Log, member: Member, request: Request, classId: string, now: Date): Promise<Reply> {
  return once(db, member.id, request, async (tx) => {
    // Locks the class, so two people can't take the last place.
    const found = await tx.query<ClassRow>("select id, starts_at, places from classes where id = $1 and cancelled_at is null for update", [classId]);
    const lesson = found.rows[0];
    if (!lesson) throw notFound();
    if (lesson.starts_at <= now) throw new Failure(409, "class_over", "This class has already started.");
    const taken = await tx.query<{ member_id: string }>("select member_id from bookings where class_id = $1 and cancelled_at is null", [classId]);
    if (taken.rows.some((row) => row.member_id === member.id)) throw new Failure(409, "already_booked", "You're already booked on this class.");
    if (taken.rows.length >= lesson.places) throw new Failure(409, "class_full", "This class is full.");
    const paid = await tx.query("update members set credits_left = credits_left - 1 where id = $1 and credits_left > 0 returning id", [member.id]);
    if (!paid.rows[0]) throw new Failure(409, "no_credits", "You don't have any credits left.");
    const made = await tx.query<{ id: string }>("insert into bookings (class_id, member_id, booked_at) values ($1, $2, $3) returning id", [classId, member.id, now]);
    const id = made.rows[0]!.id;
    log.write("booking.made", { bookingId: id, classId, memberId: member.id });
    return { status: 201, body: { booking: { id, classId } } };
  });
}

export async function cancelBooking(db: Db, log: Log, member: Member, bookingId: string, now: Date): Promise<Reply> {
  return db.transaction(async (tx) => {
    const found = await tx.query<{ starts_at: Date }>(
      "select c.starts_at from bookings b join classes c on c.id = b.class_id where b.id = $1 and b.member_id = $2 and b.cancelled_at is null for update of b",
      [bookingId, member.id],
    );
    const booking = found.rows[0];
    if (!booking) throw notFound();
    if (booking.starts_at <= now) throw new Failure(409, "class_over", "This class has already started.");
    await tx.query("update bookings set cancelled_at = $2 where id = $1", [bookingId, now]);
    const creditReturned = booking.starts_at.getTime() - now.getTime() >= DAY;
    if (creditReturned) await tx.query("update members set credits_left = credits_left + 1 where id = $1", [member.id]);
    log.write("booking.cancelled", { bookingId, memberId: member.id });
    return { status: 200, body: { creditReturned } };
  });
}

/** Staff cancel a class. Everyone gets their credit back, however late it is. */
export async function cancelClass(db: Db, log: Log, staff: Member, request: Request, classId: string, now: Date): Promise<Reply> {
  return once(db, staff.id, request, async (tx) => {
    const found = await tx.query("update classes set cancelled_at = $2 where id = $1 and cancelled_at is null returning id", [classId, now]);
    if (!found.rows[0]) throw notFound();
    const ended = await tx.query<{ member_id: string }>("update bookings set cancelled_at = $2 where class_id = $1 and cancelled_at is null returning member_id", [classId, now]);
    await tx.query("update members set credits_left = credits_left + 1 where id = any($1::uuid[])", [ended.rows.map((row) => row.member_id)]);
    log.write("class.cancelled", { classId, cancelled: ended.rows.length });
    return { status: 200, body: { cancelled: ended.rows.length } };
  });
}
