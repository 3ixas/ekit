# 04: Give up a plot

**Status:** ready. **Blocked by:** 03 (merged).

Someone who gives up their plot is let go, and the plot is offered to whoever has waited longest.

## What it does

Add `giveUpPlot(club, plotId, today)` to `src/plots.ts`. It returns `{ ok: true, offer }`, where `offer` is the new offer or `null`.

- [ ] The plot has no holder, and `freeFrom` is the last day of the month it was given up in, because rent is paid to then.
- [ ] The plot is offered to the person who has waited longest. The offer goes in `club.offers`.
- [ ] Someone who only wants a half plot isn't offered a full one.
- [ ] Someone who already has an open offer for another plot is passed over. They keep their place on the list.
- [ ] An offer can be taken up for 14 days: `until` is 14 days after `today`.
- [ ] Giving up a plot that nobody holds is refused with `not_let`, and one that doesn't exist with `no_such_plot`.
- [ ] While a plot is on offer, only the person it's offered to can be let it. Anyone else is refused with `on_offer`.
- [ ] Letting the plot to that person closes the offer.

## Not in this ticket

- Emailing the offer: ticket 05.
- What happens when an offer runs out: ticket 06.
