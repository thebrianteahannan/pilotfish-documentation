#!/usr/bin/env bash
# WAR -> Directory Listener documentation (deep-dive standard)
# Usage: run-directory-listener-docs.sh VERSION
#   e.g. ./scripts/run-directory-listener-docs.sh 26R1.11
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DOCS_ROOT="$(cd "$ROOT/.." && pwd)"
VERSION="${1:?Usage: run-directory-listener-docs.sh VERSION   e.g. 26R1.11}"

mkdir -p "$ROOT/index/eip-$VERSION" "$ROOT/docs/eip-$VERSION" "$DOCS_ROOT/docs/eip-$VERSION"

echo "== 01 unpack =="
bash "$ROOT/scripts/01-unpack-war.sh" "$VERSION"

echo "== 02 select jars =="
bash "$ROOT/scripts/02-select-jars.sh" "$VERSION"

echo "== 03 decompile =="
bash "$ROOT/scripts/03-decompile.sh" "$VERSION"

echo "== 04 extract catalog =="
python3 "$ROOT/scripts/04-extract-directory-listener-catalog.py" "$VERSION"

echo "== 05 catalog summary (machine tables only) =="
python3 "$ROOT/scripts/05-render-directory-listener-md.py" "$VERSION"

DEEP_MD="$DOCS_ROOT/PilotFish-Directory-Listener-Reference-$VERSION.md"
DEEP_PDF="$DOCS_ROOT/PilotFish-Directory-Listener-Reference-$VERSION.pdf"

if [[ ! -f "$DEEP_MD" ]]; then
  echo "ERROR: Deep-dive Markdown missing: $DEEP_MD"
  echo "Create it to DEEP_DIVE_STANDARD.md (same depth as PilotFish-Directory-Listener-Reference.pdf)."
  echo "Catalog JSON is ready at: $ROOT/index/eip-$VERSION/directory-listener-catalog.json"
  echo "Decompiled sources at:     $ROOT/decompiled/eip-$VERSION/"
  exit 2
fi

echo "== 06 build deep-dive PDF =="
python3 - <<PY
from pathlib import Path
p = Path("$DEEP_MD")
t = p.read_text(encoding="utf-8")
for a,b in {"–":"-","—":"--","“":'"',"”":'"',"‘":"'","’":"'","→":"->","×":"x","≠":"!="}.items():
    t = t.replace(a,b)
p.write_text(t, encoding="utf-8")
PY

pandoc "$DEEP_MD" -o "$DEEP_PDF" --pdf-engine=xelatex -V geometry:margin=1in --resource-path="$DOCS_ROOT"
cp "$DEEP_MD" "$DEEP_PDF" "$DOCS_ROOT/docs/eip-$VERSION/"

echo "DONE (deep dive)"
echo "  Markdown: $DEEP_MD"
echo "  PDF:      $DEEP_PDF"
echo "  Catalog:  $ROOT/index/eip-$VERSION/directory-listener-catalog.json"
echo "  Standard: $ROOT/DEEP_DIVE_STANDARD.md"
echo "  Original comparison (unchanged): $DOCS_ROOT/PilotFish-Directory-Listener-Reference.pdf"
