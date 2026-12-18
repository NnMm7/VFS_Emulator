#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SCRIPT_DIR"

# Reserved for Stage 3: VFS path parameter test
VFS_DIR="${1:-./sample_vfs}"
python3 src/vfs_emulator.py --debug --vfs-path "$VFS_DIR"
