# BG02 Neon UI + Network Update Tool

A neon / Vice-City themed web interface for the **Magicminer BG02** (9 × BM1368),
plus simple tools to flash it to any BG02 **over Wi-Fi / the local network — no
cable, no serial, no re-flash of the mining firmware.**

Everything here was built and tested on a live BG02. Free for any BG02 owner to
use — it only swaps the web UI and (optionally) the colour LCD display. The
mining firmware and its thermal / over-current protection are untouched, and a
bad flash always recovers via `/recovery`.

![NEONXEN OS dashboard for the BG02](docs/screenshots/dashboard.jpg)

**Demo video (53 s):** [docs/demo/neonxen-os-1.0-demo.mp4](docs/demo/neonxen-os-1.0-demo.mp4). First page, settings page and our own pool. All miner values are demo data.

![Settings page](docs/screenshots/settings.jpg)

## Quick start

1. **Download** this repo (green **Code** button → **Download ZIP**) and unzip it.
2. **Flash the web UI** — from the unzipped folder, replacing `<miner-ip>` with your BG02's IP:
   - Windows: `tools\flash-ui.bat <miner-ip> www-neon.bin`
   - macOS / Linux: `./tools/flash-ui.sh <miner-ip> www-neon.bin`
3. Wait ~15 s, then open `http://<miner-ip>` in a browser — the neon dashboard is live.

Pick your language (English / Svenska / 中文) and theme in the top-right. Want the
neon **LCD display** and the latest live tuning features too? Flash
`firmware/neonos-bg02-live.bin` the same way with `tools\flash-firmware.bat`. See
the sections below for details.

## What's included

```
ui/neon-ui.html        The web UI (single self-contained file: HTML + CSS + JS)
build/build-www.sh     Build the SPIFFS image (www-neon.bin) from the UI
tools/flash-ui.*       Flash the web UI to a miner over the network (.sh + .bat)
tools/flash-firmware.* Flash app firmware over the network (.sh + .bat)
tools/status.*         Read a miner's live status over the network (.sh + .bat)
tools/compute-unlock.py  Generate the OTA unlock token
docs/HOW-IT-WORKS.md   Technical reference (endpoints, OTA unlock, SPIFFS params)
```

## What the UI does

- Live dashboard: hashrate (with a sparkline kept across page reloads), best
  difficulty (all-time + this session + **previous session**, remembered across
  restarts), per-chip status, chip / VR / board temperatures, power, fan, pool
  and share stats — with a **reject-rate warning** that turns amber/red.
- **All-miners overview** — one table that shows this BG02 plus any other miners
  on the network (AxeOS / Bitaxe included) at once: total hashrate, per-unit
  hashrate, temperature, reject-rate and online/offline.
- **Pool health** — primary/fallback status, a healthy / elevated / high-reject
  readout, and the miner's live response time in ms.
- **Solo-odds** — estimated average time to a block from the live hashrate and
  the current network difficulty (fetched live when the browser has internet).
- Settings panel (served from the miner, saves directly to it):
  - **Frequency** and **core voltage** as presets + custom value — **applied live,
    no reboot** (with the `neonos-bg02-live` firmware)
  - **Automatic fan** / manual fan %, plus an adjustable **target temperature** and
    **minimum fan %** for the auto curve
  - **Pool** with a **coin picker** (verified SHA-256 pools: Public Pool,
    Solo CKPool, Braiins, Kryptex) that fills in URL + port
  - **Wi-Fi**
  - **Reset to defaults** (490 MHz / 1200 mV)
  - **Manual firmware & UI upload** (OTA) with automatic unlock
- Read-only mode: open the file in a browser and point it at any miner's IP to
  monitor it without installing anything.

## Quick start — flash the UI over the network

Requirements: a computer on the **same network** as the miner, with `curl`
(built into Windows 10+/11, macOS and Linux). You need the miner's IP address.

1. Get `www-neon.bin` (prebuilt, or build it with `build/build-www.sh`).
2. Run:

   **Windows**
   ```
   tools\flash-ui.bat 192.168.0.5 www-neon.bin
   ```
   **macOS / Linux**
   ```
   ./tools/flash-ui.sh 192.168.0.5 www-neon.bin
   ```
3. Wait ~15 seconds, then open `http://192.168.0.5` in a browser.

That's it — the UI is pushed straight into the miner over the network. The script
unlocks OTA automatically, uploads the image, and the miner serves the new page.

## Read a miner's status

```
Windows:       tools\status.bat 192.168.0.5
macOS / Linux: ./tools/status.sh 192.168.0.5
```

## Flash app firmware over the network (optional)

```
Windows:       tools\flash-firmware.bat 192.168.0.5 esp-miner.bin
macOS / Linux: ./tools/flash-firmware.sh 192.168.0.5 esp-miner.bin
```

This replaces the mining application and reboots. A wrong image may require the
firmware's `/recovery` page, so only use known-good builds.

## Safety

- Flashing the **UI** (`www`) never touches the mining app or its thermal /
  over-current protection — it only swaps the web page.
- The firmware's protection (over-temp / over-current throttle) is left intact and
  is what keeps tuning safe.
- `/recovery` is served by the app firmware and recovers a broken UI.

## License / ownership

This tool targets Magicminer's own BG02 firmware and is shared with Magicminer to
use, test, and — if they choose — release publicly. See the accompanying note.

See `docs/HOW-IT-WORKS.md` for the technical details.

## Prebuilt NEONXEN OS firmware (latest)

`firmware/neonos-bg02-live.bin` is the latest ready-to-flash NEONXEN OS build. It
includes **everything**: the 3-page neon LCD display **and** the newest live
tuning and safety features.

**On-device colour LCD, restyled as a 3-page neon display:**

1. **STATS** – hashrate, temp, power, fan, voltage  (`docs/screenshots/lcd-page1.jpg`)
2. **SYSTEMINFO** – uptime, pool, accepted, difficulty, rejects, shares/min  (`docs/screenshots/lcd-page2.jpg`)
3. **KURS** – live BTC/USD price, current draw, firmware, chip temp  (`docs/screenshots/lcd-page3.jpg`)

**New in this build:**

- **Live frequency & core voltage** — changes apply instantly, **no reboot** (safe range 500–650 MHz / 1150–1300 mV).
- **Adjustable auto-fan** — set a **target temperature** and a **minimum fan %**; the automatic curve follows them.
- **Fan-stall protection** — if the fan is commanded but reads 0 RPM (dead bearing), the miner drops to a safe state before the chips overheat.
- On-device **temperature history** endpoint (`/api/system/temphistory`).

The source screen artwork (320×170) is in `firmware/screens/`.

Flash it the same way as any app image:

```
Windows:       tools\flash-firmware.bat 192.168.0.5 firmware\neonos-bg02-live.bin
macOS / Linux: ./tools/flash-firmware.sh 192.168.0.5 firmware/neonos-bg02-live.bin
```

It flashes to the inactive OTA slot and reboots; the `factory` partition is
left untouched, so a bad flash always recovers via `/recovery`. Mining
behaviour and the over-temp / over-current protection are unchanged. (The older
`firmware/neonos-bg02-3page.bin` — LCD only, without the new tuning features — is
kept for reference.)
