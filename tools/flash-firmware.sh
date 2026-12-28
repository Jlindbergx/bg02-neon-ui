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

BODY=$(mktemp); trap 'rm -f "$BODY"' EXIT
# Prints the firmware version the miner reports, or nothing if it does not answer.
version() { curl -s -f -m 5 "http://$IP/api/system/info" 2>/dev/null | sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n1 || true; }

BEFORE=$(version)
if [ -z "$BEFORE" ]; then echo "STOPPED: $IP does not report a firmware version. Nothing was uploaded."; exit 1; fi
echo "==> Version before: $BEFORE"

echo "==> Unlocking OTA on $IP"
CODE=$(curl -sS -m 15 -o /dev/null -w '%{http_code}' "http://$IP/api/system/up?t=$T&h=$H") || CODE="no answer"
case "$CODE" in 2??) ;; *) echo "STOPPED: unlock failed ($CODE). Nothing was uploaded."; exit 1;; esac

echo "==> Uploading firmware: $FILE"
if ! CODE=$(curl -sS -m 180 -o "$BODY" -w '%{http_code}' -X POST \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$FILE" \
  "http://$IP/api/system/OTA"); then
  echo "UNKNOWN RESULT: the connection broke during the upload. No restart was sent. Do not cut the power."
  echo "Wait a minute, then check the version with tools/status.sh. If it does not come back, use /recovery."
  exit 2
fi
case "$CODE" in 2??) ;; *) echo "FAILED: the miner refused the image (HTTP $CODE). No restart was sent."; head -c 300 "$BODY"; echo; exit 1;; esac

echo "==> The miner accepted the image. Rebooting"
# The miner may already be restarting by itself, so a missing answer here is not an error.
curl -s -m 15 -X POST "http://$IP/api/system/restart" >/dev/null || true

WAIT="${BG02_WAIT:-10}"
sleep "$WAIT"
for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do
  AFTER=$(version)
  if [ -n "$AFTER" ]; then
    echo "==> The miner answers. Version now: $AFTER (before: $BEFORE)"
    if [ "$AFTER" = "$BEFORE" ]; then echo "NOTE: same version as before. If you expected a new one, the image was not activated."; fi
    exit 0
  fi
  sleep "$WAIT"
done
echo "UNKNOWN RESULT: the miner has not come back. Do not cut the power yet. Try /recovery."
exit 2
