#!/bin/bash
# Continuous / hotkey capture helper for PilotFish documentation.
# Captures the frontmost on-screen content into the docs screenshots inbox
# so Cursor can read images and map UI -> code -> docs without a shot list.
#
# Usage:
#   ./capture-eiconsole.sh              # one shot now
#   ./capture-eiconsole.sh --watch 3    # capture every 3 seconds until Ctrl-C
#   ./capture-eiconsole.sh --watch 5 --frontmost
#
set -euo pipefail

INBOX="/Users/brianhannan/Documents/PilotFish Documentation/screenshots/inbox"
mkdir -p "$INBOX"

mode="once"
interval=3
frontmost=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --watch)
      mode="watch"
      if [[ "${2:-}" =~ ^[0-9]+([.][0-9]+)?$ ]]; then
        interval="$2"
        shift
      fi
      ;;
    --frontmost|-f)
      frontmost=1
      ;;
    --once)
      mode="once"
      ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown arg: $1" >&2
      exit 1
      ;;
  esac
  shift
done

capture_one() {
  local ts name path
  ts="$(date +%Y%m%d_%H%M%S)"
  name="capture_${ts}.png"
  path="$INBOX/$name"

  if [[ "$frontmost" -eq 1 ]]; then
    # Best-effort: capture main display; window-id capture needs Accessibility.
    # Prefer interactive-free full main display for reliability while browsing.
    screencapture -x "$path"
  else
    screencapture -x "$path"
  fi

  if [[ -f "$path" ]]; then
    echo "Saved $path"
  else
    echo "Capture failed" >&2
    return 1
  fi
}

if [[ "$mode" == "once" ]]; then
  capture_one
  exit 0
fi

echo "Watching: capturing every ${interval}s into:"
echo "  $INBOX"
echo "Click around in eiConsole. Ctrl-C to stop."
while true; do
  capture_one || true
  sleep "$interval"
done
