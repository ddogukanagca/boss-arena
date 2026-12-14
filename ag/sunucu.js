// Oda sunucusu: oyuncuları oda koduyla buluşturur, savaşı hesaplar, sonucu saniyede 15 kez herkese yollar.
// Çalıştır: npm start   (kendi bilgisayarında ws://localhost:4190; internette PORT'u barındıran site verir)
const http = require("http"), crypto = require("crypto"), { WebSocketServer } = require("ws"), A = require("../ayar.js"), Oda = require("./oda.js");
const PORT = +process.env.PORT || 4190, EN_ODA = 12, EN_KISI = 60, HARF = "ABCDEFGHJKLMNPRSTUVYZ23456789", IZIN = (process.env.IZIN || "").split(",").filter(Boolean); // IZIN: oyunun açıldığı adresler, virgülle (boşsa hepsi)
const odalar = new Map(), simdi = () => performance.now() / 1000, jeton = () => crypto.randomBytes(16).toString("hex");
const yeniKod = () => { let k; do k = Array.from({ length: 5 }, () => HARF[crypto.randomInt(HARF.length)]).join(""); while (odalar.has(k)); return k; };
const yolla = (k, m) => { const s = k.soket; if (!s || s.readyState !== 1) return; if (Buffer.isBuffer(m)) { if (s.bufferedAmount < 60000) s.send(m, { binary: true }); } else s.send(JSON.stringify(m)); }; // yavaş bağlantıda eski durumlar birikmez

const sunucu = http.createServer((q, r) => { r.setHeader("Access-Control-Allow-Origin", "*"); r.setHeader("Content-Type", "application/json; charset=utf-8"); r.end(JSON.stringify({ oyun: "boss-arena", surum: A.ag.surum, oda: odalar.size })); });
const ag = new WebSocketServer({ server: sunucu, maxPayload: 4096, perMessageDeflate: false, verifyClient: ({ origin }) => !IZIN.length || IZIN.includes(origin) });
ag.on("connection", (s) => {
  if (ag.clients.size > EN_KISI) return s.close(1013, "dolu"); let oda = null, k = null, hak = 120, hakZ = simdi(), yanlis = 0; s.canli = true; const soyle = (m) => s.readyState === 1 && s.send(JSON.stringify(m));
  s.on("pong", () => { s.canli = true; }); s.on("error", () => { });
  s.on("message", (v, ikili) => {
    const z = simdi(); hak = Math.min(120, hak + (z - hakZ) * 80); hakZ = z; if (--hak < 0) return s.close(1008, "çok hızlı"); if (ikili) return; let m; try { m = JSON.parse(v); } catch { return; } if (!m || typeof m !== "object" || typeof m.t !== "string") return; s.canli = true;
    if (m.t === "ping") return soyle({ t: "pong", z: m.z });
    if (!k) {
      if (m.t !== "kur" && m.t !== "gir") return; if (m.surum !== A.ag.surum) return soyle({ t: "hata", son: true, m: "Oyunun sürümü farklı. Sayfayı yenile." });
      if (m.t === "kur") { if (odalar.size >= EN_ODA) return soyle({ t: "hata", m: "Sunucu dolu, biraz sonra dene." }); const kod = yeniKod(); odalar.set(kod, oda = Oda.ac(kod, yolla)); }
      else { oda = odalar.get(String(m.kod || "").toUpperCase()); if (!oda) { if (++yanlis > 8) return s.close(1008, "çok deneme"); return soyle({ t: "hata", yok: true, m: "Bu kodla açık oda yok." }); } }
      const y = oda.gir(m.ad, typeof m.jeton === "string" ? m.jeton : "", jeton()); if (y.hata) { oda = null; return soyle({ t: "hata", m: y.hata }); }
      if (y.soket && y.soket !== s) { const e = y.soket; e.birakildi = true; e.close(4001, "başka pencere"); } k = y; k.soket = s; soyle({ t: "girdin", kod: oda.kod, jeton: k.jeton, no: k.no, savas: oda.durum === "savas" }); return oda.duyur();
    }
    if (m.t === "cik") { const o = oda, x = k; k = oda = null; o.cikarKisi(x); return; } oda.mesaj(k, m, z);
  });
  s.on("close", () => { if (k && !s.birakildi && oda.kisiler.includes(k)) oda.koptu(k, simdi()); });
});
// Saat: her oda saniyede tam 60 adım; gecikirse en çok 8 adım birden yetişir
const ADIM = 1000 / 60; let sonraki = performance.now();
const don = () => { const z = performance.now(); let n = 0; while (z >= sonraki && n++ < 8) { sonraki += ADIM; for (const [kod, o] of odalar) if (o.savas) try { o.adim(z / 1000); } catch (e) { console.error("oda", kod, e); for (const k of o.kisiler) yolla(k, { t: "hata", son: true, m: "Savaş bir hatayla durdu." }); odalar.delete(kod); } } if (z >= sonraki) sonraki = z + ADIM; const savas = [...odalar.values()].some((o) => o.savas); setTimeout(don, savas ? Math.max(1, sonraki - performance.now()) : 50); if (!savas) sonraki = performance.now() + 50; };
setInterval(() => { for (const [kod, o] of odalar) if (!o.bak(simdi())) odalar.delete(kod); }, 1000).unref(); setInterval(() => { for (const s of ag.clients) { if (!s.canli) { s.terminate(); continue; } s.canli = false; s.ping(); } }, 8000).unref();
process.on("SIGTERM", () => { for (const o of odalar.values()) for (const k of o.kisiler) yolla(k, { t: "hata", son: true, m: "Sunucu yeniden başlıyor. Bir dakika sonra yeniden oda kur." }); setTimeout(() => process.exit(0), 300); });
sunucu.listen(PORT, () => { console.log("Oda sunucusu hazır, kapı", PORT); don(); });
