#!/usr/bin/env sh
set -e

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"
PKG_NAME="chessportable"
PKG_VERSION="$(python3 -c "import re; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', open('${ROOT_DIR}/chessportable/__init__.py').read()).group(1))")"
PKG_ARCH="all"
TERMUX_PREFIX="data/data/com.termux/files/usr"
OUT_DEB="${ROOT_DIR}/${PKG_NAME}_${PKG_VERSION}_${PKG_ARCH}.deb"

STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT
chmod 0755 "$STAGE_DIR"

mkdir -p "$STAGE_DIR/DEBIAN"
mkdir -p "$STAGE_DIR/$TERMUX_PREFIX/bin"
mkdir -p "$STAGE_DIR/$TERMUX_PREFIX/lib/chessportable"

cp -R "$ROOT_DIR/chessportable" "$STAGE_DIR/$TERMUX_PREFIX/lib/chessportable/chessportable"
find "$STAGE_DIR/$TERMUX_PREFIX/lib/chessportable" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$STAGE_DIR/$TERMUX_PREFIX/lib/chessportable" -name "*.pyc" -delete 2>/dev/null || true
chmod -R a+rX "$STAGE_DIR/$TERMUX_PREFIX/lib/chessportable"

cat > "$STAGE_DIR/$TERMUX_PREFIX/bin/chessportable" <<'EOF'
#!/data/data/com.termux/files/usr/bin/sh
export PYTHONPATH="/data/data/com.termux/files/usr/lib/chessportable${PYTHONPATH:+:$PYTHONPATH}"
if command -v python3 >/dev/null 2>&1; then
    exec python3 -m chessportable "$@"
else
    exec python -m chessportable "$@"
fi
EOF
chmod 0755 "$STAGE_DIR/$TERMUX_PREFIX/bin/chessportable"

INSTALLED_SIZE=$(du -sk "$STAGE_DIR/$TERMUX_PREFIX" | awk '{print $1}')

cat > "$STAGE_DIR/DEBIAN/control" <<EOF
Package: ${PKG_NAME}
Version: ${PKG_VERSION}
Architecture: ${PKG_ARCH}
Maintainer: GenzPX <GenzPx@users.noreply.github.com>
Homepage: https://github.com/GenzPx/chessportable
Depends: python
Section: games
Priority: optional
Installed-Size: ${INSTALLED_SIZE}
Description: ChessPortable CLI chess for Termux by GenzPX
 ChessPortable v${PKG_VERSION} by GenzPX is a 12-language
 pure-Python terminal chess suite for Termux with phone locale auto-detection.
 Includes 40 bots (150-9999 Elo, UNC. George & 10 Ultra bots) + Custom Bot
 Builder, Adaptive AI up to Elo 9999, Coach Sessions, full draw rules
 (claim/5-fold/75-move/bot draw offers), 6 variants (Chess960, KOTH, Three-Check,
 Odds, Atomic 3x3 Blast, Horde 36 Pawns), WiFi/Hotspot LAN 2P Multiplayer + Chat,
 full UCI engine mode (--uci), Mistake Retake (Retry Blunders), Vision & Endgame
 Gym, 16 Opening Drills, 60 puzzles + 3m Blitz,
 Heatmap, Blunder Guard, Blindfold, Knockout Cup, 10 themes, 25 medals & 187 ECO.
EOF
chmod 0644 "$STAGE_DIR/DEBIAN/control"

if dpkg-deb --help 2>&1 | grep -q -- "--root-owner-group"; then
    dpkg-deb -Zgzip --root-owner-group --build "$STAGE_DIR" "$OUT_DEB"
else
    dpkg-deb -Zgzip --build "$STAGE_DIR" "$OUT_DEB"
fi

echo ""
echo "Berhasil bikin paket Termux: $OUT_DEB"
echo "Install di Termux dengan: pkg install ./${PKG_NAME}_${PKG_VERSION}_${PKG_ARCH}.deb"
