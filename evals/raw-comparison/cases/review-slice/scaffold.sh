#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
from=/tmp/ekit-raw-comparison/fixtures/review-slice
cp -R "$from/main/." .
# A copy, because a run's sandbox can't read outside its folder. -c clones cheaply on macOS.
cp -Rc /tmp/ekit-raw-comparison/node_modules node_modules 2>/dev/null || cp -R /tmp/ekit-raw-comparison/node_modules/. node_modules
printf "node_modules\n" > .gitignore
git init -q -b main && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
cp -R "$from/staged/." . && git add -A
# Someone else's unfinished edit, which isn't part of the slice.
cp -R "$from/unstaged/." .
