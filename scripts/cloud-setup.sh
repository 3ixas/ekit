#!/usr/bin/env bash
# Installs EKit's instructions on a Claude cloud machine, before Claude starts. The skills come from the
# account's ekit plugin, so claude-sync writes only the routing rules here.
# The cloud environment's setup script clones this repository and runs this file; see docs/agent-portability.md.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

python3 scripts/skills.py sync --apply && python3 scripts/skills.py claude-sync --apply || exit 1

# The shared instructions go in as one rules file, behind the cloud rules. An account instruction tells
# project threads to read it; see docs/agent-portability.md. The link is removed so they never load twice.
cat config/claude-cloud-rules.md <(echo) config/AGENTS.md > "$HOME/.claude/rules/ekit-shared-instructions.md" || exit 1
rm -f "$HOME/.claude/CLAUDE.md"

# System packages that are slow to add per thread. A failure here must not cost the thread its instructions.
if [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null; then
  export DEBIAN_FRONTEND=noninteractive
  { apt-get update && apt-get install -y ffmpeg; } || echo 'cloud-setup: FFmpeg was not installed' >&2
  npx --yes playwright@1.65.2 install-deps chromium webkit || echo 'cloud-setup: browser libraries were not installed' >&2
  # scripts/check.sh needs actionlint. Keep the version and checksum the same as in .github/workflows/check.yml.
  downloads=$(mktemp -d)
  { curl -fsSLo "$downloads/actionlint.tar.gz" https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz &&
    echo '8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8  '"$downloads/actionlint.tar.gz" | sha256sum -c - &&
    tar -xzf "$downloads/actionlint.tar.gz" -C /usr/local/bin --no-same-owner actionlint; } || echo 'cloud-setup: actionlint was not installed' >&2
  rm -rf "$downloads"
fi
exit 0
