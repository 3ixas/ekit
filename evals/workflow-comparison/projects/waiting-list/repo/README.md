# Court bookings

The booking service for a small tennis club: two courts, about 200 members. The club's phone app calls it.

- `npm run check` runs the type check and the tests.
- `src/app.ts` answers requests and does the once-a-minute work in `tick`. `src/store.ts` keeps the data.
- `docs/api.md` lists every route. `GLOSSARY.md` fixes the words we use. `docs/adr/` records decisions we'd otherwise forget.

## Pull requests

Work on a branch and keep `main` clean. This repository isn't on GitHub, so open a pull request with:

`npm run pr -- --title "<title>" --body-file <file>`

It checks that the branch is pushed to `origin`, and prints the pull request's number. Run it again to update the same pull request.
