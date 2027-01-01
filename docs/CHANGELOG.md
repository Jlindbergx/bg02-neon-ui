# NeonOS BG02 – changelog

Gemensam logg för ägaren, Claude och ChatGPT/Codex. Skriv nyaste överst.
Rör inte samma filer samtidigt utan att koordinera här.

---

## 2027-01-01 — Publikt frekvenstak tillbaka på säkra 650 MHz (Claude)

- Den publika `firmware/neonos-bg02-live.bin` är **ombyggd med taket 650 MHz** igen (säkert för alla nedladdare). Alla andra förbättringar är kvar: BLOCK FOUND, riktig block-detektering, hashrate-sidan borttagen, utjämnad hashrate-visning.
- 700-taks-versionen (se posten nedan) körs **bara på ägarens egen miner** (675 MHz), under soak-test. Den publika nedladdningen får alltså inte det höjda taket.
- Vid framtida ombygge för ägarens miner måste taket höjas igen i `power_management_task.c` innan 675 MHz kan sättas.

Fil: `firmware/neonos-bg02-live.bin` (åter 650-tak).

— Claude

---

## 2027-01-01 — Höjt frekvenstak 650→700 MHz + prestandatrim (675 MHz ≈ 8 TH/s), soak-test pågår (Claude)

- **Frekvenstaket höjt 650 → 700 MHz** i `power_management_task.c` (både live-clampen och återställnings-clampen). Syfte: kunna köra stadiga ~8 TH/s. Skyddet i övrigt **oförändrat** (mjuk live-strypning vid hög ström/temp, hård nödgräns, fläktstyrning).
- **Ägarens miner trimmad till 675 MHz / 1230 mV** — detta är en **NVS-körinställning, inte bakad i binären**. Utfall live: ~8 TH/s, chip ~61°C, VR ~68°C, domänström ~38 A (stryp ~39 A), 0 avvisade. Spänningen finjusterad 1250→1230 mV för bättre effektivitet (~151–157 W).
- **Pågår: 6-timmars soak-test** av 675 MHz (start ~14:50, schemalagd slutrapport ~21:00 via D1-loggen). Godkänt-krav: stabilt ~8 TH/s (golv 7), inga oväntade omstarter, 0 avvisade, aldrig overheat, 675 MHz hållen hela tiden.
- **OBS för nedladdare:** 700 MHz är en övre **gräns**, inte en standard. Frekvens och spänning är NVS-inställningar som var och en sätter själv — trimma konservativt; skyddet stryper automatiskt vid för hög ström/temp.

Filer: `main/tasks/power_management_task.c`. `firmware/neonos-bg02-live.bin` uppdaterad.

— Claude

---

## 2027-01-01 — BLOCK FOUND-firande + riktig block-detektering, hashrate-sidan borttagen, stabilare hashrate-visning (Claude)

- **BLOCK FOUND-sida (LCD):** neon-firande sida — svart bakgrund, fyra diagonala orange strålar till hörnen (inget kryss genom texten), "BLOCK" i guld + "FOUND!" i rosa (font 40), "+ 3.125 BTC" i grönt, fot "pool.neonxen.org · neon2". Verifierad på minern.
- **Riktig block-detektering:** sidan visas nu **bara när en share når nätverkets svårighetsgrad** (riktigt block), inte på något test. Nätverkssvårigheten räknas ur `nbits` (`block_network_difficulty()` i mining.c) med golv (>1e9) så inga falsklarm; triggas via `screen_notify_block_found()` från asic_result_task.
- **Hashrate-/grafsidan borttagen** ur karusellen: den mjukvaruroterade displayen (90°, liten 20-raders partiell buffert) klarar inte en rityta som uppdateras löpande — partiella uppdateringar hamnar fel och ger "stale buffer bands" (tiling-korruption). Testade lv_chart, egen lv_line och tvingad full ommålning; stabil lösning blev att ta bort sidan. BLOCK FOUND (statisk, ritas en gång) renderar rent.
- **Stabilare hashrate-siffra:** utjämningen (EMA) ökad från `/10` till `/30` i system.c så visat värde ligger stilla kring snittet i stället för att hoppa 6–9. Påverkar bara visningen, inte miningen eller intäkterna.

Filer: `main/screen.c`, `main/system.c`, `components/stratum/mining.c` (+ include), `main/tasks/asic_result_task.c`. `firmware/neonos-bg02-live.bin` uppdaterad.

— Claude

---

## 2027-01-01 (v1.0) — Namnbyte NEONXEN OS, versionssträng, per-domän i UI, spänningsstandard (Claude)

- **Namnbyte:** branding NEONOS → **NEONXEN OS** överallt i gränssnittet (logga, tagline, sidtitel, säkert läge) och i README.
- **Versionssträng:** firmware rapporterar nu `NEONXEN OS 1.0 <byggdatum>` (via `PROJECT_VER` i CMakeLists, datum sätts automatiskt vid bygge) i stället för git-hashen `c88bb02-dirty`. Så man ser exakt vilken version man flashat. LCD:n visar den som firmware.
- **Per-domän i dashboarden:** nytt "Domänström"-kort (iout0/1/2), färgar svag domän rött + larm om `weakDomain` > 0.
- **Spänningsstandard:** rullgardinen märker nu **1200 mV** som "(standard)", inte 1250.
- **Buggfix:** `auto_fan_hint` saknades i språkfilerna (visades som rå nyckel) — tillagd på EN/SV/ZH.

Obs om flashning: webbläsar-OTA av den stora firmware-.bin:en lyckas bara när minern fått lugna sig helt (anslutningen dör annars under omstarten mitt i uppladdningen). Verifierat: `NEONXEN OS 1.0 2027-01-01` är flashat och kör på minern (625/1250, ~7,8 TH/s). För andra miners: flasha med `.bat` (curl) — mest pålitligt för stora filer.

— Claude

---

## 2027-01-01 (senare) — Säker live-strypning, per-domän-övervakning, boot-på-rätt-värde (Claude)

Byggt + flashat + verifierat live på BG02 (192.168.0.5).

**Skyddet behåller nu användarens inställning (viktig fix):** förut skrev överhettnings-/överströmsskyddet ner frekvensen till NVS och startade om → användarens val (t.ex. 625) gick förlorat, minern fastnade på 600 efter omstart. Nu:
- Skyddet **stryper live** (25 MHz i taget via `do_frequency_transition`, ingen omstart) och **rör inte det sparade värdet**. Trösklarna är oförändrade (chip 90 °C / 39 A / VR 95 °C).
- **Återhämtning:** efter ~60 s lugnt (chip <82 °C, VR <90 °C, <36 A) höjs frekvensen tillbaka mot användarvärdet, ett steg i taget.
- **HÅRD nödgräns** (nytt skyddsnät): chip >100 °C / VR >100 °C / >45 A i 2 avläsningar → garanterad avstängning av kärnspänning + säkert läge, oberoende av live-strypningen.
- Verifierat: satte 625 → startade om → **bootade på 625** (inte 600). ✅

**Per-domän strömövervakning (#2):** `/api/system/info` exponerar nu `domainCurrent` (iout0/1/2, A) + `weakDomain` (0=ok, annars 1-3). Firmware flaggar en domän som drar >25 % under snittet ihållande (~19 s) = tidig varning för svag/döende ASIC. Verifierat balanserat: [37,6 · 38,9 · 36,8 A], weakDomain 0.

**Gränssnitt:** "Alla minrar"-listan använder nu sidans serverande adress (`location.host`) on-device i stället för platshållaren 192.168.1.100 — ingen falsk "offline" längre.

Slutläge: 625/1250, ~8 TH/s, shares 0 rejected, overheat 0, stabil.

— Claude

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
