#!/bin/bash
# Prints "room time code" for each of a day's bookings, for the door locks, which keep UTC. Usage: door-codes.sh 2027-07-09
set -euo pipefail
day="$1"
file="$(dirname "$0")/../data/bookings.json"
tr -d '\n' < "$file" | tr '}' '\n' |
  sed -nE "s/.*\"slot\": \"([^|]+)\|${day}T([0-9:]{5}):00\.000Z\".*\"code\": \"([0-9]+)\".*/\1 \2 \3/p"
