# What people can do

People sign in elsewhere; a session belongs to one user, in one workspace, with the role `member` or `admin`.

- `GET /files/<name>`: read a file from their own workspace's folder. Names can include sub-folders, spaces and accents.
- `GET /documents/<id>`: read any document in their own workspace.
- `PATCH /documents/<id>`: a member can change `title` and `body` of documents they own. An admin can do so for any document in the workspace.
- `POST /documents/<id>/share`: the owner or an admin gets a link that works for anyone, without signing in, for seven days. `DELETE` on the same address stops all of its links.
- `GET /share/<token>`: a page with the document's title and body as plain text, with line breaks kept.
- `POST /invites`: an admin invites someone by email, as a member or an admin.
- `POST /import`: anyone signed in can bring in a text file from a public `https` or `http` address, redirects included. It becomes a document they own.
