#!/usr/bin/env bash
# Flash the web UI (SPIFFS "www" image) to a BG02 over the network. macOS / Linux.
# Usage: ./flash-ui.sh <miner-ip> [path-to-www.bin]
set -euo pipefail

IP="${1:-}"
FILE="${2:-www-neon.bin}"
T="10000000000"
H="a35c10236a94a11a5f161f8081e5bf92"   # unlock token for the T above

if [ -z "$IP" ]; then
  echo "Usage: $0 <miner-ip> [path-to-www.bin]"
  exit 1
fi
if [ ! -f "$FILE" ]; then
  echo "File not found: $FILE"
  exit 1
fi

# The www partition is exactly 3 MB. Anything else is the wrong file or a broken download.
SIZE=$(wc -c < "$FILE" | tr -d ' ')
if [ "$SIZE" != "3145728" ]; then
  echo "Refusing: $FILE is $SIZE bytes, the UI image must be exactly 3145728."
  exit 1
fi

BODY=$(mktemp); trap 'rm -f "$BODY"' EXIT

echo "==> Unlocking OTA on $IP"
CODE=$(curl -sS -m 15 -o /dev/null -w '%{http_code}' "http://$IP/api/system/up?t=$T&h=$H") || CODE="no answer"
case "$CODE" in 2??) ;; *) echo "STOPPED: unlock failed ($CODE). Nothing was uploaded."; exit 1;; esac

echo "==> Uploading web UI: $FILE"
if ! CODE=$(curl -sS -m 120 -o "$BODY" -w '%{http_code}' -X POST \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$FILE" \
  "http://$IP/api/system/OTAWWW"); then
  echo "UNKNOWN RESULT: the connection broke during the upload. Do not cut the power."
  echo "Wait a minute, then check http://$IP. The /recovery page can restore a broken UI."
  exit 2
fi
case "$CODE" in 2??) ;; *) echo "FAILED: the miner refused the image (HTTP $CODE)."; head -c 300 "$BODY"; echo; exit 1;; esac

echo "==> The miner accepted the image. Wait ~15s and reload  http://$IP"
