#!/bin/bash
set -euo pipefail
# run.py fetches the change before each round.
git init -q -b main
git fetch -q /tmp/ekit-raw-comparison/changes/replay-t10 main change:change
git reset -q --hard FETCH_HEAD
git checkout -q change
rm -f .git/FETCH_HEAD
