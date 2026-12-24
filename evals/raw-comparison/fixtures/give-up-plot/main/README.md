# Allotments

Keeps track of who has which plot, and who is waiting for one.

- A day is a string such as `2027-03-09`. Use `src/dates.ts` for sums on days.
- `club.waiting` is in the order people were typed in, which isn't the order they joined. `joined` is the day they went on the list. Two people who joined on the same day go in order of `id`.
- A person can hold only one plot.
- Functions that can be refused return `{ ok: false, reason }`. They never throw for something a person did, and they change nothing when they refuse.

`npm run check` runs the types and the tests.
