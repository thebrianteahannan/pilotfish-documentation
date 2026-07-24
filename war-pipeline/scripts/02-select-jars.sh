#!/usr/bin/env bash
# Find PilotFish JARs containing classes of interest and copy to jars/eip-VERSION
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:?Usage: 02-select-jars.sh VERSION}"
LIB="$ROOT/extract/eip-$VERSION/WEB-INF/lib"
OUT="$ROOT/jars/eip-$VERSION"
mkdir -p "$OUT" "$ROOT/index/eip-$VERSION"

[[ -d "$LIB" ]] || { echo "Extract missing: $LIB (run 01-unpack-war.sh first)"; exit 1; }

CLASSES=(
  "com/pilotfish/eip/modules/file/DirectoryListener.class"
  "com/pilotfish/eip/modules/file/AutoDeleteFileInputStream.class"
  "com/pilotfish/eip/extend/AbstractListener.class"
  "com/pilotfish/eip/extend/AbstractConfiguration.class"
  "com/pilotfish/eip/TransactionData.class"
  "com/pilotfish/eip/TransactionAttributes.class"
)

: > "$ROOT/index/eip-$VERSION/selected-jars.txt"
shopt -s nullglob 2>/dev/null || true

# Prefer xcs*.jar for speed
for class_path in "${CLASSES[@]}"; do
  found=""
  for j in "$LIB"/xcs*.jar; do
    [[ -f "$j" ]] || continue
    if jar tf "$j" 2>/dev/null | grep -qF "$class_path"; then
      found="$(basename "$j")"
      cp -f "$j" "$OUT/"
      echo "$found contains $class_path" | tee -a "$ROOT/index/eip-$VERSION/selected-jars.txt"
      break
    fi
  done
  if [[ -z "$found" ]]; then
    echo "WARNING: $class_path not found in xcs*.jar" | tee -a "$ROOT/index/eip-$VERSION/selected-jars.txt"
  fi
done

echo "Selected JARs in $OUT:"
ls -lh "$OUT"
