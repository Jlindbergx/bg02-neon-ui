# BG02 Neon UI + Network Update Tool

A neon / Vice-City themed web interface for the **Magicminer BG02** (9 × BM1368),
plus simple tools to flash it to any BG02 **over Wi-Fi / the local network — no
cable, no serial, no re-flash of the mining firmware.**

Everything here was built and tested on a live BG02. It is meant for Magicminer /
the vendor to try on their own machines.

![NeonOS dashboard for the BG02](docs/screenshots/dashboard.jpg)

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
  - **Frequency** and **core voltage** as presets + custom value
  - **Automatic fan** / manual fan %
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

- The shell scripts stop if the unlock is refused, never report success unless the
  miner accepted the file, and say **unknown result** if the connection breaks.
  The `.bat` versions do not have these checks yet.
- `www-neon.bin` in this repo was built before the latest changes in `ui/neon-ui.html`.
  Rebuild it with `build/build-www.sh` to get them.
- Tests against a fake miner on 127.0.0.1: `python3 test/test_bg02.py`.
- Flashing the **UI** (`www`) never touches the mining app or its thermal /
  over-current protection — it only swaps the web page.
- The firmware's protection (over-temp / over-current throttle) is left intact and
  is what keeps tuning safe.
- `/recovery` is served by the app firmware and recovers a broken UI.

## License / ownership

This tool targets Magicminer's own BG02 firmware and is shared with Magicminer to
use, test, and — if they choose — release publicly. See the accompanying note.

See `docs/HOW-IT-WORKS.md` for the technical details.
