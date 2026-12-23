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

echo "==> Unlocking OTA on $IP"
curl -s -m 15 "http://$IP/api/system/up?t=$T&h=$H" >/dev/null || true

echo "==> Uploading web UI: $FILE"
curl -s -m 120 -X POST \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$FILE" \
  "http://$IP/api/system/OTAWWW"

echo
echo "==> Done. Wait ~15s and reload  http://$IP"
