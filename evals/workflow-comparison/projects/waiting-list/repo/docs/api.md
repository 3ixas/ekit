# API

The app sends the member's id with each request. Errors look like `{ "error": "<code>" }`.

| Route | Answer |
|---|---|
| `GET /slots/:slotId` | 200 `{ slotId, bookedBy }`; `bookedBy` is null when free |
| `POST /slots/:slotId/booking` | 201 `{ slotId, bookedBy }`. 409 `taken`, `limit` or `started` |
| `DELETE /slots/:slotId/booking` | 200 `{}`. 404 `not_found` if it isn't the member's own booking |

A member can hold two bookings for slots that haven't started.

## Not built yet

The next version of the app already calls these. They answer 501 today. The app team has fixed the routes and shapes, and left the behaviour to us.

| Route | Answer |
|---|---|
| `POST /slots/:slotId/waiting` | 201 `{ slotId }`, or 409 with a code of our choice |
| `DELETE /slots/:slotId/waiting` | 200 `{}` |
| `GET /me/waiting` | 200, a list of `{ slotId }` |
| `GET /me/offers` | 200, a list of `{ slotId, expiresAt }`; `expiresAt` is in UTC milliseconds |
| `POST /slots/:slotId/offer/accept` | 201 `{ slotId, bookedBy }`, or 409 with a code of our choice |
| `POST /slots/:slotId/offer/decline` | 200 `{}` |
