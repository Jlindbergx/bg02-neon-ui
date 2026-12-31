"""Checks model detection and the BD03 lock against a mock miner on 127.0.0.1. Never contacts a real miner.
Needs Python 3 and playwright with Chrome/Chromium. Run: python3 test/test_bd03.py [chrome-path]"""
import http.server, json, pathlib, sys, threading
from playwright.sync_api import sync_playwright
UI = pathlib.Path(__file__).resolve().parent.parent / "ui/neon-ui.html"
BASE = dict(frequency=525, coreVoltage=1150, coreVoltageActual=1140, hashRate=1700, chipTemp=55, vrTemp=60, temp=40, power=80,
            fanspeed=50, fanrpm=3000, sharesAccepted=10, sharesRejected=0, asicDetected=1, asicCount=1, uptimeSeconds=600,
            version="v0.7.0", stratumUser="addr.w1", stratumURL="pool.example", stratumPort=3333, fallbackStratumURL="b.example",
            fallbackStratumPort=3333, fallbackStratumUser="addr.w1", allowUpdate=0)
state = {"info": {}, "patch": [], "post": []}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, code, body=b"", ct="application/json"):
        self.send_response(code); self.send_header("content-type", ct); self.send_header("content-length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/": return self.out(200, UI.read_bytes(), "text/html; charset=utf-8")
        if p == "/api/system/info": return self.out(200, json.dumps({**BASE, **state["info"]}).encode())
        if p == "/api/system/up": state["post"].append(p); return self.out(200)
        self.out(404)
    def body(self): return self.rfile.read(int(self.headers.get("content-length") or 0))
    def do_PATCH(self): state["patch"].append(json.loads(self.body())); self.out(200)
    def do_POST(self): self.body(); state["post"].append(self.path); self.out(200)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = total = 0
def ok(name, cond, extra=""):
    global fails, total
    total += 1; fails += not cond; print(("OK   " if cond else "FAIL ") + name, "" if cond else extra)
CASES = [  # name, info, expected (isBG02, isDual)
    ("BD03 by minerModel", dict(minerModel="BD03", hostname="Magicminer", ASICModel="BM1370"), (False, True)),
    ("BD03 by full name", dict(minerModel="Magicminer BD03", hostname="neon6", ASICModel="BM1370"), (False, True)),
    ("BD03 without model, default hostname", dict(hostname="Magicminer", ASICModel="BM1370"), (False, True)),
    ("BD04", dict(minerModel="BD04", hostname="Magicminer", ASICModel="BM1370"), (False, True)),
    ("BL04", dict(minerModel="BL04", hostname="Luckyaxe", ASICModel="BM1370"), (False, True)),
    ("BG02", dict(minerModel="BG02", hostname="Magicminer", ASICModel="BM1368", asicCount=9, asicDetected=9), (True, False)),
    ("BG02 renamed", dict(minerModel="BG02", hostname="neon2", ASICModel="BM1368"), (True, False)),
    ("BG01 unchanged", dict(minerModel="BG01", hostname="Magicminer", ASICModel="BM1366"), (True, False)),
    ("Bitaxe Gamma", dict(hostname="bitaxe", ASICModel="BM1370", boardVersion="601"), (False, False)),
]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv) > 1 else None, args=["--no-sandbox"])
    for name, info, want in CASES:
        state.update(info=info, patch=[], post=[])
        c = b.new_context(); pg = c.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
        pg.route("https://**", lambda r: r.abort())
        pg.goto(f"http://127.0.0.1:{srv.server_port}/"); pg.wait_for_function("lastData !== null")
        got = tuple(pg.evaluate("[isBG02, isDual]"))
        ok(f"{name}: detected", got == want, got)
        ok(f"{name}: presets {'shown' if want[0] else 'hidden'}", (pg.evaluate("$('tuneCard').style.display") != "none") == want[0])
        pg.evaluate("$('cfgForm').requestSubmit()"); pg.wait_for_function("$('cfgMsg').textContent !== ''"); pg.wait_for_timeout(150)
        if want[1]:
            ok(f"{name}: save sends pool but no frequency/voltage", len(state["patch"]) == 1 and state["patch"][0]["stratumURL"] == "pool.example" and not {"frequency", "coreVoltage"} & set(state["patch"][0]), state["patch"])
            state["patch"].clear(); state["post"].clear()
            pg.evaluate("applyPreset(625,1250)"); pg.evaluate("uploadBin('wwwFile','/api/system/OTAWWW','wwwMsg',false)"); pg.evaluate("uploadBin('fwFile','/api/system/OTA','fwMsg',true)"); pg.wait_for_timeout(150)
            ok(f"{name}: preset and OTA send nothing", state["patch"] == [] and state["post"] == [], state)
            ok(f"{name}: OTA buttons disabled", pg.evaluate("$('btnFw').disabled && $('btnWww2').disabled"))
            for lang in ("sv", "zh", "en"):
                pg.evaluate(f"setLang('{lang}')"); pg.evaluate("render(lastData)")
                ok(f"{name}: lock text {lang}", pg.evaluate("document.querySelector(\"[data-i18n='perf_unlocked']\").textContent === L[LANG].perf_locked && !!L[LANG].ota_locked_model"))
        else:
            ok(f"{name}: save still sends frequency and voltage", len(state["patch"]) == 1 and state["patch"][0].get("frequency") == 525 and state["patch"][0].get("coreVoltage") == 1150, (state["patch"], pg.evaluate("$('cfgMsg').textContent")))
            ok(f"{name}: OTA buttons enabled", not pg.evaluate("$('btnFw').disabled || $('btnWww2').disabled"))
        ok(f"{name}: no page errors", errs == [], errs); c.close()
    # A BD03 as its firmware v0.7.0 answers: no /api/system/info (redirect to the page), data in /api/overview, LTC in GH/s
    OV = dict(model_name="BD03", hostname="Magicminer", asic_model="BM1370", fw_version="v0.7.0", hashrate_ghs=1712.4, hashrate_10m_ghs=1690.0,
              power_watts=30.0, voltage_mv=12050, temp_vr=61, temp_cores=[58.5, -1, -1, -1], fan_speed_pct=45, fan1_rpm=3100, fan_auto=2,
              freq_target_mhz=800, voltage_target_mv=1200, voltage_actual_mv=1195, best_diff=1234567890, best_diff_session=4321, uptime_sec=3700,
              shares_accepted=20, shares_rejected=0, stratum_url="pool.example", stratum_port=3333, stratum_user="addr.w1", stratum={"using_secondary": False},
              hash_stats={"asics": [{"total_ghs": 1712.4, "error_count": 0}]},
              ltc=dict(hashrate_ghs=0.1084, hashrate_1h_ghs=0.107, power_watts=48.0, temp_vr=64, freq_target_mhz=2200, voltage_target_mv=1300,
                       shares_accepted=7, shares_rejected=1, best_diff=99000, stratum_url="<b>ltc.example</b>", stratum_port=3334, stratum_user="ltcaddr.w1"))
    hits = []; mode = {"ov": OV, "down": False}
    class BD(H):
        def cors(self, code, body=b"", ct="application/json", loc=None):
            self.send_response(code); self.send_header("access-control-allow-origin", "*"); self.send_header("content-type", ct)
            if loc: self.send_header("location", loc)
            self.send_header("content-length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            p = self.path.split("?")[0]; hits.append(p)
            if mode["down"]: return self.cors(503)
            if p == "/api/overview": return self.cors(200, json.dumps(mode["ov"]).encode())
            if p == "/": return self.cors(200, b"<html>vendor page</html>", "text/html")
            self.cors(302, loc="/")
    bd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), BD); threading.Thread(target=bd.serve_forever, daemon=True).start()
    state.update(info={"minerModel": "BG02"}, patch=[], post=[]); c = b.new_context(); pg = c.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("https://**", lambda r: r.abort())
    pg.goto(f"http://127.0.0.1:{srv.server_port}/?ip=127.0.0.1:{bd.server_port}"); pg.wait_for_function("lastData !== null")
    tx = lambda i: pg.evaluate(f"$('{i}').textContent").strip()
    ok("overview: recognised as dual miner", pg.evaluate("[isBG02, isDual]") == [False, True])
    ok("overview: SHA-256 1.71 TH/s", tx("hash") == "1.71 TH/s", tx("hash"))
    ok("overview: LTC 108.4 MH/s", tx("ltcHash") == "108.4 MH/s" and pg.evaluate("$('ltcCard').style.display") == "", tx("ltcHash"))
    ok("overview: total power, efficiency on SHA part only", tx("power") == "78.0W" and tx("eff") == "17.5 J/TH", (tx("power"), tx("eff")))
    ok("overview: temperatures", tx("chipT") == "58.5°C" and tx("vrT") == "61°C", (tx("chipT"), tx("vrT")))
    ok("overview: missing board sensor is unknown, not 0", tx("boardT") == "—", tx("boardT"))
    ok("overview: unknown overheat state is not shown as off", tx("overheat") == "—", tx("overheat"))
    ok("overview: best difficulty", tx("best") == "1.23G", tx("best"))
    ok("overview: pool text is escaped", pg.evaluate("!$('ltcInfo').querySelector('b')") and "<b>ltc.example</b>:3334" in tx("ltcInfo"))
    ok("overview: settings are read-only", pg.evaluate("$('cfgForm').style.display") == "none")
    hits.clear(); pg.evaluate("poll()"); pg.wait_for_timeout(300)
    ok("overview: later polls go straight to /api/overview", hits == ["/api/overview"], hits)
    if len(sys.argv) > 2: pg.set_viewport_size({"width": 1280, "height": 1500}); pg.screenshot(path=sys.argv[2], full_page=True)
    mode["ov"] = {**OV, "temp_cores": [-1], "temp_vr": -1}; mode["ov"].pop("ltc"); pg.evaluate("poll()"); pg.wait_for_timeout(300)
    ok("overview: dead sensors are unknown and LTC card hides", tx("chipT") == "—" and tx("vrT") == "—" and pg.evaluate("$('ltcCard').style.display") == "none", (tx("chipT"), tx("vrT")))
    mode["down"] = True; pg.evaluate("poll().then(poll)"); pg.wait_for_timeout(500)
    ok("overview: no contact is reported", "show" in pg.evaluate("$('err').className"))
    ok("overview: nothing was written to the miner", state["patch"] == [] and state["post"] == [])
    ok("overview: no page errors", errs == [], errs); c.close(); bd.shutdown()
    b.close()
srv.shutdown(); print(f"{total - fails}/{total} passed"); sys.exit(bool(fails))
