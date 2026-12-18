#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "=== Test 1: default launch (no params) ==="
python3 src/vfs_emulator.py --debug

echo "=== Test 2: startup script demo ==="
python3 src/vfs_emulator.py --debug \
  --startup-script startup/start_demo.txt

echo "=== Test 3: startup script with errors ==="
python3 src/vfs_emulator.py --debug \
  --startup-script startup/start_errors.txt
