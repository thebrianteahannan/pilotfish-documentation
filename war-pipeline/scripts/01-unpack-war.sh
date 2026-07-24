#!/usr/bin/env bash
# Unpack a PilotFish eiPlatform WAR into war-pipeline/extract/eip-VERSION
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DOCS_ROOT="$(cd "$ROOT/.." && pwd)"
VERSION="${1:?Usage: 01-unpack-war.sh VERSION   e.g. 26R1.11}"
WARS_DIR="${WARS_DIR:-$DOCS_ROOT/PilotFish WARs}"

# Accept either exact filename or version fragment
WAR=""
if [[ -f "$WARS_DIR/eip.war.hs.$VERSION" ]]; then
  WAR="$WARS_DIR/eip.war.hs.$VERSION"
elif [[ -f "$VERSION" ]]; then
  WAR="$VERSION"
else
  # fuzzy: any file containing the version token
  WAR="$(ls "$WARS_DIR"/*"$VERSION"* 2>/dev/null | head -1 || true)"
fi
[[ -n "$WAR" && -f "$WAR" ]] || { echo "WAR not found for $VERSION in $WARS_DIR"; exit 1; }

DEST="$ROOT/extract/eip-$VERSION"
mkdir -p "$DEST"
if [[ -d "$DEST/WEB-INF" ]]; then
  echo "Already unpacked: $DEST"
else
  echo "Unpacking $(basename "$WAR") -> $DEST"
  unzip -q "$WAR" -d "$DEST"
fi
echo "JAR count: $(find "$DEST/WEB-INF/lib" -name '*.jar' | wc -l | tr -d ' ')"
mkdir -p "$ROOT/index/eip-$VERSION"
echo "$WAR" > "$ROOT/index/eip-$VERSION/war-path.txt"
basename "$WAR" > "$ROOT/index/eip-$VERSION/war-name.txt"
