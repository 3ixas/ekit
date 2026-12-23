# 1. Store instants, show club time

We store every moment as a UTC timestamp in milliseconds. Slot ids carry club time, because members read them on the notice board. Convert with `src/clock.ts` and nowhere else: we once lost a day of bookings when the clocks changed.
