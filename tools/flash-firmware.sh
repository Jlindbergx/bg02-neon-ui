#!/usr/bin/env bash
# Flash APP firmware (the mining application) to a BG02 over the network. macOS / Linux.
# Usage: ./flash-firmware.sh <miner-ip> <path-to-app.bin>
#
# WARNING: this replaces the running firmware and reboots the miner.
# A wrong/corrupt image may require recovery via the firmware's /recovery page.
set -euo pipefail

IP="${1:-}"
FILE="${2:-}"
T="10000000000"
H="a35c10236a94a11a5f161f8081e5bf92"

if [ -z "$IP" ] || [ -z "$FILE" ]; then
  echo "Usage: $0 <miner-ip> <path-to-app.bin>"
  exit 1
fi
if [ ! -f "$FILE" ]; then
  echo "File not found: $FILE"
  exit 1
fi

# Sanity check: ESP32 app images start with magic byte 0xE9.
MAGIC=$(head -c1 "$FILE" | od -An -tx1 | tr -d ' \n')
if [ "$MAGIC" != "e9" ]; then
  echo "Refusing: $FILE does not look like an ESP32 app image (first byte should be 0xE9, got 0x$MAGIC)."
  exit 1
fi

echo "This will replace the firmware on $IP and reboot it."
read -r -p "Type YES to continue: " ok
[ "$ok" = "YES" ] || { echo "Aborted."; exit 1; }

echo "==> Unlocking OTA on $IP"
curl -s -m 15 "http://$IP/api/system/up?t=$T&h=$H" >/dev/null || true

echo "==> Uploading firmware: $FILE"
curl -s -m 180 -X POST \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$FILE" \
  "http://$IP/api/system/OTA"

echo
echo "==> Rebooting"
curl -s -m 15 -X POST "http://$IP/api/system/restart" >/dev/null || true
echo "==> Done. The miner is restarting. If it does not come back, use /recovery."
