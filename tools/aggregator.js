// NeonOS-samlare – läser alla minrar server-sida (ingen CORS) och serverar
// en kombinerad feed som neon-dashboarden kan läsa. Inga beroenden.
// Kör:  node aggregator.js    (lämna fönstret öppet)
const http = require("http");

const MINERS = [
  { name: "BG02 · NeonOS", ip: "192.168.0.5" },
  { name: "Bitaxe 1", ip: "192.168.0.4" },
  { name: "Bitaxe 2", ip: "192.168.0.54" },
  { name: "Bitaxe 3", ip: "192.168.0.122" },
  { name: "Bitaxe 4", ip: "192.168.0.252" }
];
const PORT = 8787;
// Bara det som översikten visar lämnas ut. Minrarnas hela svar innehåller plånboksadress, pool och nätverksnamn,
// och alla på nätet och alla webbsidor kan läsa det här flödet.
const FALT = ["hostname", "hashRate", "temp", "chipTemp", "vrTemp", "sharesAccepted", "sharesRejected"];
function urval(info) {
  const ut = {};
  for (const k of FALT) if (["string", "number"].includes(typeof info[k])) ut[k] = info[k];
    else if (k in info) ut[k] = null; // givaren finns men saknar värde: sidan ska visa okänd
  return ut;
}

function fetchMiner(m) {
  return new Promise(resolve => {
    const nere = () => resolve({ name: m.name, ip: m.ip, ok: false });
    const req = http.get({ host: m.ip, path: "/api/system/info", timeout: 3000 }, r => {
      let b = "";
      r.on("data", c => (b += c));
      r.on("end", () => { try { if (r.statusCode !== 200) return nere(); resolve({ name: m.name, ip: m.ip, ok: true, info: urval(JSON.parse(b)) }); } catch { nere(); } });
      r.on("close", nere); // bruten mitt i svaret: gör inget om svaret redan är klart
    });
    req.on("error", nere);
    req.on("timeout", () => { req.destroy(); nere(); });
  });
}

http.createServer(async (req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  if (req.url === "/all" || req.url === "/") {
    const data = await Promise.all(MINERS.map(fetchMiner));
    res.setHeader("Content-Type", "application/json");
    res.end(JSON.stringify(data));
  } else { res.statusCode = 404; res.end("not found"); }
}).listen(PORT, () => {
  console.log("NeonOS-samlare kor pa:  http://localhost:" + PORT + "/all");
  console.log("I dashboarden: Installningar -> Aggregator-URL -> http://<DEN-HAR-DATORNS-IP>:" + PORT);
  console.log("Lamna detta fonster oppet. Avsluta med Ctrl+C.");
});
