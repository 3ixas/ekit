#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
cp -R /tmp/ekit-raw-comparison/fixtures/pay-t03/. .
cp -Rc /tmp/ekit-raw-comparison/node_modules node_modules 2>/dev/null || cp -R /tmp/ekit-raw-comparison/node_modules/. node_modules
printf "node_modules\n" > .gitignore
git init -q -b main && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
