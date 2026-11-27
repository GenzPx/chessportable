#!/usr/bin/env sh
set -e
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"
rm -rf "$SCRIPT_DIR/python"
mkdir -p "$SCRIPT_DIR/python"
cp -R "$ROOT_DIR/chessportable" "$SCRIPT_DIR/python/chessportable"
find "$SCRIPT_DIR/python" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$SCRIPT_DIR/python" -name "*.pyc" -delete 2>/dev/null || true
cp "$ROOT_DIR/README.md" "$SCRIPT_DIR/README.md"
chmod +x "$SCRIPT_DIR/bin/chessportable.js"
echo "Bundled chessportable into npm-pkg/python/ — siap 'cd npm-pkg && npm publish'!"
