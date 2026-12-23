#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
cp -R /tmp/ekit-raw-comparison/fixtures/sync-explainer/. .
ln -s /tmp/ekit-raw-comparison/node_modules node_modules
printf "node_modules\n" > .gitignore
git init -q && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
