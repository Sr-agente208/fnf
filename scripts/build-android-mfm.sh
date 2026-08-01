#!/usr/bin/env bash
# Builds the FNF v0.8.4 Android app, then creates an installable MFM mod package.
set -euo pipefail
cd "$(dirname "$0")/.."
git submodule update --init --recursive
python3 tools/migrate_mfm_legacy.py
lime test android "$@"
