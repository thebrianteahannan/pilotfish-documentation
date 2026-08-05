#!/usr/bin/env bash
# Serve PilotFish Docs Search from the repo root (needed for ../Documents PDF links).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${PORT:-8765}"
cd "$ROOT"
echo "Building PDF search index…"
python3 docs-search/build_index.py
echo ""
echo "Open: http://127.0.0.1:${PORT}/docs-search/"
echo "Stop with Ctrl+C"
exec python3 -m http.server "$PORT" --bind 127.0.0.1
