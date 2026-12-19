#!/usr/bin/env bash
# Build the fonts (TTF + WOFF2) from the UFO sources in one command.
#   pip install -r requirements.txt
#   ./sources/build.sh
set -euo pipefail
cd "$(dirname "$0")/.."
python3 sources/scripts/build.py
