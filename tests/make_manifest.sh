#!/usr/bin/env bash
# Regenerate MANIFEST.txt: every file an agent may need to fetch, relative to the repo root.
set -euo pipefail
cd "$(dirname "$0")/.."
{
  echo "# Files in context-vault-kit, relative to the raw base URL in SETUP.md."
  echo "# Agents that cannot clone: fetch each path you need. Regenerate with tests/make_manifest.sh."
  printf '%s\n' SETUP.md VERSION CHANGELOG.md docs/principles.md docs/portability.md
  find scaffold catalog -type f ! -name '.DS_Store' ! -name '*.pyc' ! -path '*/__pycache__/*' | LC_ALL=C sort
} > MANIFEST.txt
echo "MANIFEST.txt: $(grep -vc '^#' MANIFEST.txt) files"
