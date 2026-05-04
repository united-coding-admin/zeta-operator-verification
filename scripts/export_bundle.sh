#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="${1:-dist}"
mkdir -p "$OUT_DIR"

# 1) Portable source archive
TAR_PATH="$OUT_DIR/snappos-jackpot-engine.tar.gz"
tar --exclude='.git' -czf "$TAR_PATH" .

echo "Created: $TAR_PATH"

# 2) Git bundle (keeps commit history)
BUNDLE_PATH="$OUT_DIR/snappos-jackpot-engine.bundle"
git bundle create "$BUNDLE_PATH" --all

echo "Created: $BUNDLE_PATH"
