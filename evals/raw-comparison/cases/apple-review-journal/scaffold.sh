#!/bin/bash
set -euo pipefail
# run.py fills /tmp/ekit-raw-comparison before each round.
cp -R /tmp/ekit-raw-comparison/fixtures/apple-review-journal/. .
git init -q -b main && git add -A && git -c user.name=fixture -c user.email=fixture@example.com commit -qm "Start"
