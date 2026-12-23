#!/usr/bin/env bash
# Read a BG02's live status over the network. macOS / Linux.
# Usage: ./status.sh <miner-ip>
set -euo pipefail
IP="${1:-}"
if [ -z "$IP" ]; then echo "Usage: $0 <miner-ip>"; exit 1; fi

RAW=$(curl -s -m 10 "http://$IP/api/system/info")
echo "$RAW" > status-raw.json

# Pretty-print key fields if python3 is available; otherwise show raw JSON.
if command -v python3 >/dev/null 2>&1; then
  echo "$RAW" | python3 -c '
import sys, json
# The firmware returns duplicate keys "fanspeed"/"fanSpeed"; keep the last.
d = json.loads(sys.stdin.read())
def g(k): return d.get(k, "?")
print(f"Frequency      : {g(\"frequency\")} MHz")
print(f"Core voltage   : {g(\"coreVoltage\")} mV (actual {g(\"coreVoltageActual\")})")
print(f"Hashrate now   : {round(float(g(\"hashRate\")))} GH/s")
print(f"Hashrate avg   : {round(float(g(\"avgHashRate\")))} GH/s")
print(f"Chip temp      : {g(\"chipTemp\")} C")
print(f"VR temp        : {g(\"vrTemp\")} C")
print(f"Power          : {round(float(g(\"power\")))} W")
print(f"Fan            : {g(\"fanspeed\")}% / {g(\"fanrpm\")} RPM")
print(f"Shares acc/rej : {g(\"sharesAccepted\")} / {g(\"sharesRejected\")}")
print(f"ASICs          : {g(\"asicDetected\")}/{g(\"asicCount\")} x {g(\"ASICModel\")}")
print(f"Uptime         : {round(int(g(\"uptimeSeconds\"))/60,1)} min")
'
else
  echo "$RAW"
fi
