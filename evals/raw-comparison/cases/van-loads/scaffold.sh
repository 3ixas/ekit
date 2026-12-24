#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
cp -R /tmp/ekit-raw-comparison/fixtures/van-loads/. .
# A copy, because a run's sandbox can't read outside its folder. -c clones cheaply on macOS.
cp -Rc /tmp/ekit-raw-comparison/node_modules node_modules 2>/dev/null || cp -R /tmp/ekit-raw-comparison/node_modules/. node_modules
printf "node_modules\nscore-log.txt\n" > .gitignore
git init -q -b main && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
