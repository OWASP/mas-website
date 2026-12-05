#!/usr/bin/env bash
set -euo pipefail

"$(dirname "$0")/stopMasWebsite.sh"

cd /workspace/mas-website

python3 -m venv ./venv

source ./venv/bin/activate

pip3 install -r requirements.txt

# Any arguments are passed on to mkdocs, e.g. `runMasWebsite --dirty`
mkdocs serve -a localhost:8000 "$@"
