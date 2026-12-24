# Van loads

`loadVans` in `src/load.ts` puts a day's parcels into vans. Every van costs £140 a day, so fewer is better.

- A van carries 1,000 kg and 40 shelves' worth of parcels.
- All of one customer's parcels go in the same van.
- A chilled parcel needs a chilled van. A van is chilled if any parcel in it is. At most 8 shelves in a chilled van can hold parcels that aren't chilled, because they block the air.
- The shed computer is slow, so a day has to load in under two seconds.

`npm run check` tests the rules. `npm run score` counts the vans for the six days in `cases/` and adds a line to `score-log.txt`.
