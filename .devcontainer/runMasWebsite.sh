#!/usr/bin/env bash
set -euo pipefail

# Stop any MkDocs server that is already running (including debug sessions), so only the new one remains.
# Only one server can run at a time: each build re-copies the MASTG/MASVS/MASWE files into docs/.
readonly MKDOCS_PATTERN='(bin/|-m )mkdocs serve'
if pgrep -f "${MKDOCS_PATTERN}" > /dev/null; then
  echo "MkDocs is already running. Stopping it..."
  pkill -f "${MKDOCS_PATTERN}"
  while pgrep -f "${MKDOCS_PATTERN}" > /dev/null; do sleep 0.5; done
fi

cd /workspace/mas-website

python3 -m venv ./venv

source ./venv/bin/activate

pip3 install -r requirements.txt

# Any arguments are passed on to mkdocs, e.g. `runMasWebsite --dirty`
mkdocs serve -a localhost:8000 "$@"
