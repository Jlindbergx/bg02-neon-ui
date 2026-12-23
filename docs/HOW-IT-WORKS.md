# How it works

A short technical reference for the BG02 web UI and the network (OTA) update flow.

## Hardware / firmware baseline

- MCU: ESP32-S3, **no PSRAM** (`CONFIG_SPIRAM` not set)
- ASIC: 9 × BM1368 (SHA-256d)
- Power: 3 × TPS546 core regulators, EMC2302 fan controller
- Extra temp sensor: GXTR3121 (chip temp)
- 16 MB flash; `www` SPIFFS partition at offset `0x410000`, size `0x300000` (3 MB)
- Firmware base: a fork of ESP-Miner / AxeOS (Lucky Miner lineage)

## HTTP API (relevant endpoints)

| Method | Path | Purpose |
|---|---|---|
| GET  | `/api/system/info` | Live status (JSON) |
| PATCH| `/api/system` | Update settings (`frequency`, `coreVoltage`, `autofanspeed`, `fanspeed`, pool, Wi-Fi, …) |
| GET  | `/api/system/up?t=<T>&h=<H>` | Unlock OTA (see below) |
| POST | `/api/system/OTAWWW` | Write the `www` SPIFFS partition (raw `application/octet-stream`) |
| POST | `/api/system/OTA` | Write the app firmware (raw `application/octet-stream`) |
| POST | `/api/system/restart` | Reboot |

Settings written with PATCH take effect **after a restart** (the power-management
task reads them once at start).

## OTA unlock

The firmware ships with OTA locked (`allowUpdate = 0`). `OTAWWW` and `OTA` are
refused unless the miner has received:

```
GET /api/system/up?t=<T>&h=<H>
```

where `H = sha256("a.Defrgfdn" + str(T))[:32]`. The check only requires `T` to be
larger than the value stored in NVS, so a single large constant works and never
needs to change. `tools/compute-unlock.py` generates the token for any `T`.
The provided scripts send this unlock automatically right before an upload.

## Web UI serving model

- The static handler **always appends `.gz`** and serves `Content-Encoding: gzip`,
  so the SPIFFS must contain **`index.html.gz`** (gzipped HTML), not `index.html`.
- Unknown routes `302`-redirect to `/`, and `/` resolves to `index.html.gz`.
  A single `index.html.gz` therefore behaves as a catch-all SPA.
- The UI is one self-contained file (HTML + CSS + JS inline). It reads
  `http://<miner>/api/system/info` on a timer and PATCHes `/api/system` to save.

## Building the image

See `build/build-www.sh`. Critical SPIFFS parameters (must match the sdkconfig):

```
size 0x300000 (3 MB), --page-size 256 --obj-name-len 64 --meta-len 4
```

A correct image is exactly **3,145,728 bytes**.

## Safety notes

- Changing `www` only replaces the web page — it does not touch the mining app.
- The app firmware's thermal/over-current protection is unchanged by this UI and
  is what keeps overclocking safe (it throttles on over-temp or over-current).
- The firmware serves a `/recovery` page from the app itself, so a broken `www`
  is always recoverable.
