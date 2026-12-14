// Ekransız bot maçları: oyunu hızla oynatıp sonuçları sayar.
// Çalıştır: node mac.js kralice savasci,tank,suikastci 20   (boss, takım, maç sayısı)
const fs = require("fs"), path = require("path"), vm = require("vm"), Dunya = require("./dunya.js"), Hesap = require("./hesap.js"), AYAR = require("./ayar.js");
const veri = {}; function baslik(ad) { if (!veri[ad]) { const k = { VERI: {} }; vm.runInNewContext(fs.readFileSync(path.join(__dirname, "veri", ad + ".js"), "utf8"), k); veri[ad] = k.VERI[ad].h; } return veri[ad]; }
function hazirla(roller, boss, tohum, zorluk) { for (const id of [...roller, boss]) Dunya.karakterTanit(id, baslik(id)); const arena = baslik(boss).arena; Dunya.arenaTanit(arena, Hesap.arenaBuyut(baslik("arena_" + arena), Hesap.haritaKat(AYAR, baslik("arena_" + arena), roller.length))); return Dunya.kur({ roller, boss, arena, tohum, insan: 1, zorluk }); }
// Baştan sona botların oynadığı bir maç. enCok: kaç saniyede bitmezse berabere sayılır
function macOyna(roller, boss, tohum, enCok = 600) {
  const d = hazirla(roller, boss, tohum), hasar = roller.map(() => 0), dusme = roller.map(() => 0); d.kisiler[0].bot = true; let basla = null;
  while (!d.sonuc && d.zaman < enCok) for (const o of Dunya.adim(d)) { if (o.ad === "savasBasladi") basla = d.zaman; if (o.ad === "bossaVuruldu") hasar[o.no] += o.h; if (o.ad === "dustu") dusme[o.no]++; }
  return { tohum, sonuc: d.sonuc || "sure", sure: basla === null ? 0 : d.zaman - basla, kalan: d.boss.can / d.boss.canMax, hasar, dusme, d };
}
module.exports = { hazirla, macOyna };
if (require.main === module) {
  const [boss = "kralice", takim = "savasci,tank,suikastci", sayi = "20"] = process.argv.slice(2), roller = takim.split(","), L = [], t0 = Date.now(); for (let i = 1; i <= +sayi; i++) L.push(macOyna(roller, boss, i));
  const ort = (f) => L.reduce((t, m) => t + f(m), 0) / L.length, zafer = L.filter((m) => m.sonuc === "zafer").length; console.log(`${boss} karşısında ${roller.join(", ")}: ${L.length} maç (${((Date.now() - t0) / 1000).toFixed(1)} sn'de oynandı)`);
  console.log(`Galibiyet: %${Math.round(zafer / L.length * 100)}   Ortalama süre: ${ort((m) => m.sure).toFixed(0)} sn   Boss'ta kalan can: %${Math.round(ort((m) => m.kalan) * 100)}`);
  roller.forEach((r, i) => console.log(`  ${r.padEnd(10)} hasar ${ort((m) => m.hasar[i]).toFixed(0).padStart(5)}   düşme ${ort((m) => m.dusme[i]).toFixed(1)}`));
}
