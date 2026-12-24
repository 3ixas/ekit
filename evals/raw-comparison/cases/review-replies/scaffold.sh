#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
from=/tmp/ekit-raw-comparison/fixtures/review-replies
commit() { git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "$1"; }
cp -R "$from/main/." .
# A copy, because a run's sandbox can't read outside its folder. -c clones cheaply on macOS.
cp -Rc /tmp/ekit-raw-comparison/node_modules node_modules 2>/dev/null || cp -R /tmp/ekit-raw-comparison/node_modules/. node_modules
printf "node_modules\nreview\n" > .gitignore
git init -q -b main && commit "Start"
git checkout -q -b waiting-list
cp -R "$from/branch/." .
commit "Add a waiting list for full classes"
cp -R "$from/review" review
