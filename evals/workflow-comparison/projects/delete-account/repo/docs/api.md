# API

The app sends a session token with each request. Errors look like `{ "error": "<code>" }`. A request without a working session gets 401 `signed_out`.

| Route | Answer |
|---|---|
| `GET /me` | 200 `{ id, name, email, plus }` |
| `GET /groups` | 200, a list of `{ id, name, ownerId }` |
| `GET /groups/:id` | 200 `{ id, name, ownerId, people: [{ id, name, balance }], costs: [{ id, title, amount, paidBy, sharedBy, receipt }] }` |
| `POST /groups/:id/costs` | 201 `{ id }`. Send `{ title, amount, sharedBy, receipt? }` |
| `POST /groups/:id/settle` | 201 `{ id }`. Send `{ to, amount }` |
| `PATCH /groups/:id` | 200 `{}`. Send `{ name }`. Owner only, otherwise 403 `owner_only` |
| `POST /groups/:id/invites` | 201 `{ id }`. Send `{ email }` |
| `POST /invites/:id/accept` | 200 `{}`. The invitation has to be to the person's own email address |

Amounts are in pence. A group you aren't in answers 404 `not_found`.

## Not built yet

The next version of the app already calls this. It answers 501 today. The app team has fixed the route, and left the behaviour to us.

| Route | Answer |
|---|---|
| `DELETE /me` | 200 with anything the app should show, or 409 with a code of our choice. Sends `{ password }`, which the app asks for again. A wrong one gets 403 `wrong_password` |
