// NEONXEN OS-samlare – läser alla minrar server-sida (ingen CORS) och serverar
// en kombinerad feed som neon-dashboarden kan läsa. Inga beroenden.
// Kör:  node aggregator.js    (lämna fönstret öppet)
const http = require("http");

// Edit this list to match your own miners (name + LAN IP).
const MINERS = [
  { name: "BG02", ip: "192.168.1.100" },
  { name: "Bitaxe 1", ip: "192.168.1.101" }
];
const PORT = 8787;

function fetchMiner(m) {
  return new Promise(resolve => {
    const req = http.get({ host: m.ip, path: "/api/system/info", timeout: 3000 }, r => {
      let b = "";
      r.on("data", c => (b += c));
      r.on("end", () => { try { resolve({ name: m.name, ip: m.ip, ok: true, info: JSON.parse(b) }); } catch { resolve({ name: m.name, ip: m.ip, ok: false }); } });
    });
    req.on("error", () => resolve({ name: m.name, ip: m.ip, ok: false }));
    req.on("timeout", () => { req.destroy(); resolve({ name: m.name, ip: m.ip, ok: false }); });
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
  console.log("NEONXEN OS-samlare kor pa:  http://localhost:" + PORT + "/all");
  console.log("I dashboarden: Installningar -> Aggregator-URL -> http://<DEN-HAR-DATORNS-IP>:" + PORT);
  console.log("Lamna detta fonster oppet. Avsluta med Ctrl+C.");
});
