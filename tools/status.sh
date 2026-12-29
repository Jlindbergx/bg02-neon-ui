#!/usr/bin/env bash
# Read a BG02's live status over the network. macOS / Linux.
# Usage: ./status.sh <miner-ip>
set -euo pipefail
IP="${1:-}"
if [ -z "$IP" ]; then echo "Usage: $0 <miner-ip>"; exit 1; fi

# The answer contains the pool user name, so it is never written to disk.
RAW=$(curl -sS -f -m 10 "http://$IP/api/system/info") || { echo "No valid answer from $IP."; exit 1; }

# Pretty-print key fields if python3 is available; otherwise show raw JSON.
if command -v python3 >/dev/null 2>&1; then
  echo "$RAW" | python3 -c '
import sys, json
# The firmware returns duplicate keys "fanspeed"/"fanSpeed"; keep the last.
d = json.loads(sys.stdin.read())
def g(k): return d.get(k, "?")
def n(k, div=1):
    try: return round(float(d[k]) / div, 1)
    except (KeyError, TypeError, ValueError): return "?"
def t(k):
    v = n(k)
    return f"{v} C" if v != "?" and 0 < v <= 150 else "unknown (sensor missing or invalid)"
print("Frequency      :", g("frequency"), "MHz")
print("Core voltage   :", g("coreVoltage"), "mV (actual", str(g("coreVoltageActual")) + ")")
print("Hashrate now   :", n("hashRate"), "GH/s")
print("Hashrate avg   :", n("avgHashRate"), "GH/s")
print("Chip temp      :", t("chipTemp"))
print("VR temp        :", t("vrTemp"))
print("Power          :", n("power"), "W")
print("Fan            :", g("fanspeed"), "% /", g("fanrpm"), "RPM")
print("Shares acc/rej :", g("sharesAccepted"), "/", g("sharesRejected"))
print("ASICs          :", g("asicDetected"), "/", g("asicCount"), "x", g("ASICModel"))
print("Uptime         :", n("uptimeSeconds", 60), "min")
'
else
  echo "$RAW"
fi
