#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
cp -R /tmp/ekit-raw-comparison/fixtures/polish-t14/. .
mkdir -p node_modules
cp -R /tmp/ekit-raw-comparison/browser-packages/. node_modules
cp -R /tmp/ekit-raw-comparison/browser node_modules/.browser
printf "node_modules\nshot*.png\n" > .gitignore
git init -q && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
