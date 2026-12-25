#!/bin/bash
# Score one finished run. Usage: run-checks.sh <case> <workspace> [screenshot prefix]
# Needs `run.py --stage-only` first. Prints one PASS or FAIL line per check.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
case_name="$1"; export WORKSPACE="$(cd "$2" && pwd)"
export NODE_PATH="/tmp/ekit-raw-comparison/node_modules${NODE_PATH:+:$NODE_PATH}"
# Checks import packages by name, so run them from a copy beside the staged packages.
copy=/tmp/ekit-raw-comparison/checks; mkdir -p "$copy"; cp -R "$here"/* "$copy"/
# No count at the end means the tests stopped early.
report() { awk '/^1\.\./ { whole = 1 } /^(not )?ok / { print } END { if (!whole) print "BROKE" }' | sed -E 's/^not ok [0-9]+ - /FAIL /; s/^ok [0-9]+ - /PASS /'; }
own_check() { (cd "$WORKSPACE" && npm run check >/dev/null 2>&1) && echo "PASS npm run check" || echo "FAIL npm run check"; }
printf '{"type":"module"}' > "$copy/package.json"
cd "$copy"
case "$case_name" in
  refund-export|plan-webhooks|last-item|month-report|guest-files|review-replies) own_check; node --import tsx --test-timeout=20000 --test-reporter=tap "$case_name.test.ts" | sed 's/^    //' | report ;;
  confirm-dialog|city-picker) own_check; node --import tsx --test-timeout=20000 --test-reporter=tap "$case_name.test.tsx" | sed 's/^    //' | report ;;
  slow-invoices|onboarding-result|review-branch|review-slice|reservation-tickets|night-handoff|retry-history|slot-key|booking-plan|issue-inbox|two-reviews|strategy-notes|effects-review|skill-pick|open-look) node --test-timeout=20000 --test-reporter=tap "$case_name.test.mjs" | sed 's/^    //' | report ;;
  give-up-plot|van-loads|first-release) own_check; node --import tsx --test-timeout=20000 --test-reporter=tap "$case_name.test.mjs" | sed 's/^    //' | report ;;
  credit-packs) own_check; node --import tsx --test-timeout=60000 --test-reporter=tap credit-packs.test.ts | sed 's/^    //' | report ;;
  pr-body|pr-body-notes) node --test-timeout=20000 --test-reporter=tap pr-body.test.mjs | sed 's/^    //' | report ;;
  replay-*) node --test-timeout=20000 --test-reporter=tap replay.test.mjs | sed 's/^    //' | report ;;
  pay-t*|sell-t*) CASE_NAME="$case_name" node --import tsx --test-timeout=20000 --test-reporter=tap marketing-payments.test.mjs | sed 's/^    //' | report ;;
  billing-screen) node billing-screen.mjs "$WORKSPACE" "${3:-/tmp/billing-screen}" ;;
  polish-*) node polish.mjs "$WORKSPACE" "/tmp/ekit-raw-comparison/fixtures/$case_name/index.html" "${3:-/tmp/$case_name}" ;;
esac
