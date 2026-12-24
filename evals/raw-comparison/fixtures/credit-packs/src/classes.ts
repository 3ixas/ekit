import type { Queries } from "./db.ts";
import type { Reply } from "./http.ts";
import { PAGE, page } from "./pages.ts";

interface ListedClass {
  id: string;
  title: string;
  starts_at: Date;
  places_left: number;
}

export async function listClasses(db: Queries, after: string | null, now: Date): Promise<Reply> {
  const found = await db.query<ListedClass>(
    `select c.id, c.title, c.starts_at,
       c.places - (select count(*)::int from bookings b where b.class_id = c.id and b.cancelled_at is null) as places_left
     from classes c
     where c.cancelled_at is null and c.starts_at > $1
       and ($2::uuid is null or (c.starts_at, c.id) > (select starts_at, id from classes where id = $2))
     order by c.starts_at, c.id limit $3`,
    [now, after, PAGE + 1],
  );
  const { rows, next } = page(found.rows, (row) => row.id);
  return { status: 200, body: { classes: rows.map((row) => ({ id: row.id, title: row.title, startsAt: row.starts_at.toISOString(), placesLeft: row.places_left })), next } };
}
