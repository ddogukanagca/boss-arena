// Zorluk ölçümü: aynı boss'u farklı takımlarla oynatır. Çalıştır: node denge.js [maç sayısı] [boss] [kolay | normal | zor]
// Hedef (2026-12-14, kralice, Normal): her rol tek başına %40-50, dörtlüler %60-70; boss takıma göre ayarlanır (hesap.js takimDenge)
const D = require("./dunya.js"), { hazirla } = require("./mac.js"), N = +process.argv[2] || 40, boss = process.argv[3] || "kralice", zorluk = process.argv[4] || "normal";
const TAKIM = [["savasci", "tank", "sifaci", "nisanci"], ["suikastci", "tank", "sifaci", "nisanci"], ["tank", "sifaci", "nisanci", "buyucu"], ["savasci", "tank", "suikastci"], ["savasci", "tank"], ["savasci"]];
for (const t of TAKIM) {
  let zafer = 0, adim = 0, sersem = 0; const durum = {}, yedi = {};
  for (let s = 1; s <= N; s++) {
    const d = hazirla(t, boss, s, zorluk); d.kisiler[0].bot = true;
    while (!d.sonuc && d.zaman < 400) { for (const o of D.adim(d)) { if (o.ad === "canGitti") yedi[t[o.no]] = (yedi[t[o.no]] || 0) + 1; if (o.ad === "sersem") sersem++; } if (d.savas) { adim++; durum[d.boss.durum] = (durum[d.boss.durum] || 0) + 1; } }
    zafer += d.sonuc === "zafer";
  }
  const top = Object.values(durum).reduce((a, b) => a + b, 0);
  console.log(`${t.join("+")}: galibiyet %${Math.round(zafer / N * 100)}, ${(adim / 60 / N).toFixed(0)} sn, sersem ${(sersem / N).toFixed(1)}`);
  console.log("   boss:", Object.entries(durum).map(([k, v]) => `${k} %${Math.round(v / top * 100)}`).join(", "), "| yenen vuruş:", Object.entries(yedi).map(([k, v]) => `${k} ${(v / N).toFixed(0)}`).join(", "));
}
