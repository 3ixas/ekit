# Rehearsal rooms

Bookings and door codes for three rehearsal rooms. One server, set to `TZ=Europe/London`. Bookings are saved in `data/bookings.json`, and the app loads them when it starts.

`ops/door-codes.sh` runs every night at 23:00 and sends the next day's bookings to the door locks. A room with no line stays locked.
