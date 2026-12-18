#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SCRIPT_DIR"

SCRIPT="${1:-startup/start_demo.txt}"
python3 src/vfs_emulator.py --debug --startup-script "$SCRIPT"
