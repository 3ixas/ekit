#!/bin/bash
set -euo pipefail
# Replays a small project's history, one folder per commit. Fixed names and dates keep the commit hashes the same every time.
from=/tmp/ekit-raw-comparison/fixtures/retry-history
git init -q -b main
for step in "$from"/*/; do
  if [ -f "$step/deleted" ]; then xargs git rm -q < "$step/deleted"; fi
  cp -R "$step/files/." .
  { read -r who; read -r when; } < "$step/author-and-date"
  git add -A
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git -c user.name="${who% <*}" -c user.email="$(sed 's/.*<\(.*\)>/\1/' <<< "$who")" -c commit.gpgsign=false commit -q -F "$step/message"
done
