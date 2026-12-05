#!/usr/bin/env bash
set -euo pipefail

# Stop any running MkDocs server (including debug sessions).
# Only one server can run at a time: each build re-copies the MASTG/MASVS/MASWE files into docs/.
readonly MKDOCS_PATTERN='(bin/|-m )mkdocs serve'
if pgrep -f "${MKDOCS_PATTERN}" > /dev/null; then
  echo "MkDocs is already running. Stopping it..."
  pkill -f "${MKDOCS_PATTERN}" || true
  while pgrep -f "${MKDOCS_PATTERN}" > /dev/null; do sleep 0.5; done
fi
