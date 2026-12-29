#!/usr/bin/env bash
# Build the web-UI SPIFFS image (www-neon.bin) from ui/neon-ui.html.
#
# The BG02 static file handler ALWAYS appends ".gz" and serves the file with
# Content-Encoding: gzip, so the SPIFFS must contain a gzipped index.html.gz.
# Unknown routes 302-redirect to "/", so a single index.html.gz is enough (SPA).
#
# The SPIFFS parameters below MUST match the BG02 sdkconfig:
#   partition size 0x300000 (3 MB), page-size 256, obj-name-len 64, meta-len 4.
#
# Requires esp-idf's spiffsgen.py. Point IDF_PATH at your esp-idf checkout,
# or pass the spiffsgen.py path as the 3rd argument.
set -euo pipefail

SRC="${1:-../ui/neon-ui.html}"
OUT="${2:-www-neon.bin}"
SPIFFSGEN="${3:-${IDF_PATH:-}/components/spiffs/spiffsgen.py}"

if [ ! -f "$SPIFFSGEN" ]; then
  echo "spiffsgen.py not found at: $SPIFFSGEN"
  echo "Set IDF_PATH to your esp-idf checkout, or pass the path as argument 3."
  exit 1
fi

ROOT=$(mktemp -d); trap 'rm -rf "$ROOT"' EXIT
gzip -9 -n -c "$SRC" > "$ROOT/index.html.gz"

python3 "$SPIFFSGEN" 0x300000 "$ROOT" "$OUT" \
  --page-size 256 --obj-name-len 64 --meta-len 4

SIZE=$(wc -c < "$OUT")
echo "Built $OUT ($SIZE bytes)."
if [ "$SIZE" != "3145728" ]; then echo "ERROR: expected 3145728 bytes. Do not flash this file."; exit 1; fi
echo "Size matches the 3 MB www partition."
