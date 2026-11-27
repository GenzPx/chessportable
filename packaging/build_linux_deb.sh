#!/usr/bin/env sh
set -e

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"
PKG_NAME="chessportable"
PKG_VERSION="$(python3 -c "import re; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', open('${ROOT_DIR}/chessportable/__init__.py').read()).group(1))")"
OUT_DEB="${ROOT_DIR}/${PKG_NAME}_${PKG_VERSION}_linux_all.deb"

STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT
chmod 0755 "$STAGE_DIR"

mkdir -p "$STAGE_DIR/DEBIAN"
mkdir -p "$STAGE_DIR/usr/bin"
mkdir -p "$STAGE_DIR/usr/lib/chessportable"

cp -R "$ROOT_DIR/chessportable" "$STAGE_DIR/usr/lib/chessportable/chessportable"
find "$STAGE_DIR/usr/lib/chessportable" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$STAGE_DIR/usr/lib/chessportable" -name "*.pyc" -delete 2>/dev/null || true
chmod -R a+rX "$STAGE_DIR/usr/lib/chessportable"

cat > "$STAGE_DIR/usr/bin/chessportable" <<'EOF'
#!/usr/bin/env sh
export PYTHONPATH="/usr/lib/chessportable${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m chessportable "$@"
EOF
chmod 0755 "$STAGE_DIR/usr/bin/chessportable"

INSTALLED_SIZE=$(du -sk "$STAGE_DIR/usr" | awk '{print $1}')

cat > "$STAGE_DIR/DEBIAN/control" <<EOF
Package: ${PKG_NAME}
Version: ${PKG_VERSION}
Architecture: all
Maintainer: GenzPX <GenzPx@users.noreply.github.com>
Homepage: https://github.com/GenzPx/chessportable
Depends: python3 (>= 3.8)
Section: games
Priority: optional
Installed-Size: ${INSTALLED_SIZE}
Description: ChessPortable CLI chess for Linux by GenzPX
 ChessPortable v${PKG_VERSION} ("Grandmaster Universe") by GenzPX is a
 pure-Python terminal chess suite with 30 bots, 6 variants (Chess960,
 KOTH, Three-Check, Odds, Atomic, Horde), 16 opening drills, 60 puzzles,
 LAN WiFi 2P multiplayer, UCI engine mode, Vision Gym, Heatmap & Blunder Guard.
EOF
chmod 0644 "$STAGE_DIR/DEBIAN/control"

if dpkg-deb --help 2>&1 | grep -q -- "--root-owner-group"; then
    dpkg-deb -Zgzip --root-owner-group --build "$STAGE_DIR" "$OUT_DEB"
else
    dpkg-deb -Zgzip --build "$STAGE_DIR" "$OUT_DEB"
fi

echo "Berhasil bikin paket Linux Debian/Ubuntu: $OUT_DEB"
