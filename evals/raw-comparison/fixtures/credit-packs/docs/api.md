# API

## Rules for every route

- **Signing in:** `Authorization: Bearer <token>`. Without a valid one the answer is 401 `signed_out`.
- **Errors:** `{ "error": { "code": "class_full", "message": "This class is full." } }`. The app shows `message` to the member, so write it for them. Codes never change once shipped.
- **Things that aren't yours:** answer 404 `not_found`, never 403, so nobody can find out what exists. This includes staff routes when a member calls them.
- **Bad input:** 400 `invalid`, including ids and values of the wrong type.
- **Trying again:** the app sends an `Idempotency-Key` header on every POST and reuses it when it retries. The same key from the same person gets the first answer again, and nothing happens twice. A request that failed with a 5xx can be tried again with the same key.
- **Lists:** 50 at a time, with `next` for the following page (`?after=<next>`), or `null` at the end.
- **Money:** whole pence, in fields ending `Pence`.
- **Times:** ISO 8601 in UTC. **Days:** `YYYY-MM-DD` in studio time.

## Members

| Route | Does | Answers |
|---|---|---|
| `GET /classes` | Classes that haven't started, soonest first | `{ classes: [{ id, title, startsAt, placesLeft }], next }` |
| `POST /classes/:id/bookings` | Books a place for one credit | 201 `{ booking: { id, classId } }`, or 409 `class_full`, `already_booked`, `no_credits`, `class_over` |
| `DELETE /bookings/:id` | Cancels a booking. The credit comes back if the class starts in 24 hours or more | `{ creditReturned: true }`, or 409 `class_over` |
| `GET /me` | The signed-in member | `{ id, name, creditsLeft }` |

## Staff

| Route | Does | Answers |
|---|---|---|
| `GET /staff/members` | Members by id | `{ members: [{ id, name, creditsLeft }], next }` |
| `PUT /staff/members/:id/credits` | Sets how many credits a member has. `{ "credits": 5 }` | `{ creditsLeft: 5 }` |
| `POST /staff/classes/:id/cancel` | Cancels a class and gives everyone their credit back | `{ cancelled: 12 }` |
