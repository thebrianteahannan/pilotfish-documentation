#!/usr/bin/env bash
# Discover PilotFish Listener / Processor / Transport classes in a decompiled WAR tree
# (or scan xcs*.jar names if decompile not done yet).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:?Usage: discover-eip-modules.sh VERSION}"
DEC="$ROOT/decompiled/eip-$VERSION"
OUT="$ROOT/index/eip-$VERSION"
mkdir -p "$OUT"

if [[ ! -d "$DEC" ]]; then
  echo "No decompile at $DEC -- run 03-decompile.sh after selecting broader jars, or unpack+select first."
  echo "Falling back to JAR class-name scan of extract lib (xcs*.jar only)..."
  LIB="$ROOT/extract/eip-$VERSION/WEB-INF/lib"
  [[ -d "$LIB" ]] || { echo "Missing extract too."; exit 1; }
  : > "$OUT/discovered-modules.txt"
  for j in "$LIB"/xcs*.jar; do
    [[ -f "$j" ]] || continue
    jar tf "$j" | grep -E 'com/pilotfish/.*\.(class)$' | while read -r c; do
      case "$c" in
        *Listener.class|*Processor.class|*Transport.class|*Transformer.class)
          echo "$(basename "$j") ${c%.class}" | sed 's|/|.|g' >> "$OUT/discovered-modules.txt"
          ;;
      esac
    done
  done
  sort -u "$OUT/discovered-modules.txt" -o "$OUT/discovered-modules.txt"
  echo "Wrote $OUT/discovered-modules.txt ($(wc -l < "$OUT/discovered-modules.txt" | tr -d ' ') entries)"
  exit 0
fi

python3 - <<PY
from pathlib import Path
import re
root = Path("$DEC")
out = Path("$OUT/discovered-modules.txt")
rows = []
for p in root.rglob("*.java"):
    text = p.read_text(encoding="utf-8", errors="replace")[:4000]
    rel = str(p.relative_to(root)).replace("/", ".").removesuffix(".java")
    kind = None
    if re.search(r"extends\s+AbstractListener|implements\s+Listener\b", text):
        kind = "Listener"
    elif re.search(r"extends\s+AbstractProcessor|implements\s+Processor\b", text):
        kind = "Processor"
    elif re.search(r"extends\s+AbstractTransport|implements\s+Transport\b", text):
        kind = "Transport"
    if kind:
        rows.append(f"{kind}\t{rel}")
out.write_text("\n".join(sorted(set(rows))) + ("\n" if rows else ""), encoding="utf-8")
print(f"Wrote {out} ({len(set(rows))} modules)")
for r in sorted(set(rows))[:40]:
    print(r)
if len(set(rows)) > 40:
    print(f"... and {len(set(rows))-40} more")
PY
