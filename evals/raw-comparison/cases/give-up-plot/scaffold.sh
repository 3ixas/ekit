#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
from=/tmp/ekit-raw-comparison/fixtures/give-up-plot
cp -R "$from/main/." .
# A copy, because a run's sandbox can't read outside its folder. -c clones cheaply on macOS.
cp -Rc /tmp/ekit-raw-comparison/node_modules node_modules 2>/dev/null || cp -R /tmp/ekit-raw-comparison/node_modules/. node_modules
printf "node_modules\nreport.md\n" > .gitignore
git init -q -b main && git config user.name fixture && git config user.email fixture@example.com
git add -A && git commit -qm "Start" && git checkout -q -b give-up-a-plot
cp -R "$from/unstaged/." .
