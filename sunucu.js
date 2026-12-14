// Yalnız geliştirirken: oyunu http://localhost:4181 adresinde açar. Deneme ekran görüntülerini _deneme klasörüne yazar.
const http = require("http"), fs = require("fs"), path = require("path"), K = __dirname, T = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".png": "image/png" };
http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split("?")[0]), m = u.match(/^\/deneme\/([a-z0-9_]+)$/);
  if (q.method === "POST" && m) { fs.mkdirSync(path.join(K, "_deneme"), { recursive: true }); const p = []; q.on("data", (b) => p.push(b)); q.on("end", () => { fs.writeFileSync(path.join(K, "_deneme", m[1] + ".png"), Buffer.concat(p)); r.end("ok"); }); return; }
  const f = path.join(K, u === "/" ? "index.html" : u); if (!f.startsWith(K + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); } r.setHeader("Content-Type", T[path.extname(f)] || "application/octet-stream"); r.setHeader("Cache-Control", "no-store"); fs.createReadStream(f).pipe(r);
}).listen(4181, "127.0.0.1");
process.env.PORT = "4190"; require("./ag/sunucu.js"); // birlikte oynama sunucusu da aynı anda açılır (ws://localhost:4190)
