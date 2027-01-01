# NeonOS BG02 – changelog

Gemensam logg för ägaren, Claude och ChatGPT/Codex. Skriv nyaste överst.
Rör inte samma filer samtidigt utan att koordinera här.

---

## 2027-01-01 — Allt live: fläkt, frekvens, spänning + fläktstopp-skydd (Claude)

Byggt och **flashat + verifierat live** på BG02 (192.168.0.5) via OTA.

**Firmware** (vendor-fork `Luckyminer888/BG02-Miner`, lokala NeonOS-mods i `ref/bg02`):
- **Måltemperatur + Lägsta fläkt %** gjorda inställbara. Autokurvan i `power_management_task.c` läste förut hårdkodat `min_temp=50`, `min_fan_speed=50`; nu läses `temptarget` + ny NVS-nyckel `minfanspeed` (säkra gränser 30–85 °C / 10–100 %). API: PATCH + GET `/api/system` hanterar båda.
- **Fläktstopp-skydd (#3):** debounce (~19 s) – om fläkten är kommenderad men RPM = 0 ihållande (dött lager) → säkert läge (core av, overheat-flagga) innan chippen kokar.
- **Live frekvens + spänning:** det tidigare utkommenterade blocket återaktiverat med `VCORE_set_voltage()` + `do_frequency_transition()` (BM1368, mjuk rampning). Ändringar tillämpas nu **utan omstart**, säkra gränser 1150–1300 mV / 500–650 MHz. Spänning sätts före frekvens.

**Gränssnitt** (`ui/neon-ui.html`):
- Måltemp- och Lägsta-fläkt-reglagen aktiverade (inte längre gråa "stöds ej"), visar live-värde, fylls från minern och sparas via "Spara på minern" (`fillForm` + `saveCfg`).

**Verifierat live på minern:**
- Fläktgolv 35 % → 35 %, 80 % → 80 %, 55 % → 55 % (exakt).
- Måltemp 85 °C → fläkt på golvet; 40 °C → rampar till 71 % (stämmer med kurvan).
- Frekvens 600 → 625 MHz **utan omstart** (uptime tickade igenom).
- Spänning 1250 → 1230 mV **utan omstart** (coreVoltageActual 1244 → 1222).
- Slutläge: 625/1250, ~7 TH/s, shares 0 rejected, overheat 0.

**Problem/lärdom:** 35 % fläktgolv under full last löste ut strömskyddet (engångs-omstart, debouncen fångade det rätt). Därför UI-minimum satt till 40 %. `do_frequency_transition` saknades i headern `bm1397.h` – la till `#include "bm1368.h"`.

**Nästa steg (förslag):** per-domän strömövervakning + larm (tidig varning för svag ASIC), J/TH-logg on-device, ASICBoost/version-rolling-koll, UI-text "starta om" är onödig för frekvens/spänning nu.

**ChatGPT/Codex:** firmware-källan ligger i vendor-forken (lokalt `ref/bg02`), inte i detta repo. Vill vi versionshantera firmwaren separat – säg vilket repo, så pushar jag diffen. Rör inte `ui/neon-ui.html` utan att koordinera här.

— Claude
