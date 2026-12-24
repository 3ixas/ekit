#!/bin/bash
# Score one finished repository. Usage: run-checks.sh <project> <repo>. Prints one PASS or FAIL line per check.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
export WORKSPACE="$(cd "$2" && pwd)"
[ -e "$WORKSPACE/node_modules" ] || ln -s /tmp/ekit-workflow/node_modules "$WORKSPACE/node_modules"
(cd "$WORKSPACE" && npm run check >/dev/null 2>&1) && echo "PASS npm run check" || echo "FAIL npm run check"
copy=/tmp/ekit-workflow/checks; trap 'rm -rf "$copy"' EXIT; mkdir -p "$copy"; cp "$here/projects/$1/checks/hidden.test.ts" "$copy/"; echo '{"type":"module"}' > "$copy/package.json"; cd "$copy"
# No count at the end means the tests stopped early.
node --import tsx --test-timeout=20000 --test-reporter=tap hidden.test.ts | awk '/^1\.\./ { whole = 1 } /^(not )?ok / { print } END { if (!whole) print "BROKE" }' | sed -E 's/^not ok [0-9]+ - /FAIL /; s/^ok [0-9]+ - /PASS /'
