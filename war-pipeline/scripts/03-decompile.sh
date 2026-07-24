#!/usr/bin/env bash
# Decompile selected JARs with CFR into decompiled/eip-VERSION
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:?Usage: 03-decompile.sh VERSION}"
JARS="$ROOT/jars/eip-$VERSION"
OUT="$ROOT/decompiled/eip-$VERSION"
CFR="$ROOT/tools/cfr.jar"

[[ -f "$CFR" ]] || {
  echo "Downloading CFR..."
  mkdir -p "$ROOT/tools"
  curl -fsSL -o "$CFR" "https://repo1.maven.org/maven2/org/benf/cfr/0.152/cfr-0.152.jar"
}
[[ -d "$JARS" ]] || { echo "No jars at $JARS"; exit 1; }

mkdir -p "$OUT"
for j in "$JARS"/*.jar; do
  [[ -f "$j" ]] || continue
  echo "Decompiling $(basename "$j")..."
  java -jar "$CFR" "$j" --outputdir "$OUT" --silent true
done

echo "DirectoryListener: $(find "$OUT" -name DirectoryListener.java | head -1)"
echo "Done -> $OUT"
