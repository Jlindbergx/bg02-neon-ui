# BG02 NeonOS — roadmap

Features that can be built next for the BG02 display + web UI. Pick whatever
fits Magicminer's plans; each is a self-contained addition on top of the
current build.

| Feature | What it adds |
|---|---|
| **Magicminer branding** | Your logo, colours and name baked into the LCD and web UI (vendor look instead of "NeonOS"). |
| **Theme picker** | Let owners switch between a few looks (neon / clean / dark) from the dashboard. |
| **Custom fan-curve editor** | Set your own temp→fan% points instead of only auto/manual. |
| **More / configurable LCD pages** | Add or reorder on-device screens (e.g. a pool page, a profit page). |
| **Multi-language UI** | English, Chinese, Swedish — selectable. |
| **Fleet view** | Monitor and control several BG02s from one page (overview exists; this adds control). |
| **History charts** | Hashrate and temperature over time, stored on the miner. |
| **One-click vendor restore** | Return to the original Magicminer firmware/UI from the dashboard. |
| **Auto update-check** | The UI notices when a newer build is available. |

Current build (shipped): 3-page neon LCD with live data, neon web dashboard
with multi-miner overview, reject-rate warning, safe one-tap performance modes
(Eco / Rec. / Boost), live log, safety alerts (overheat / offline / high-reject /
fallback-pool, with optional desktop notifications), and network OTA flash tools. Mining firmware
and the factory recovery partition are untouched.
