// veri\ içindeki büyük dosyalardan yalnız kuralların baktığı kısmı alır: ag/basliklar.json. Sunucu 74 MB yerine bunu okur.
// Karakter, boss ya da arena değişince çalıştır: node ag/baslik.js
const fs = require("fs"), path = require("path"), vm = require("vm"), V = path.join(__dirname, "..", "veri"), CIKTI = path.join(__dirname, "basliklar.json");
function cikar() {
  const S = {}; for (const f of fs.readdirSync(V).sort()) { if (!f.endsWith(".js") || f === "palet.js") continue; const k = { VERI: {} }; vm.runInNewContext(fs.readFileSync(path.join(V, f), "utf8"), k); const ad = f.slice(0, -3), h = k.VERI[ad]?.h; if (!h) continue;
    if (h.A) { const { id, tip, arena } = h; S[ad] = { id, tip, arena, A: Object.fromEntries(Object.entries(h.A).filter(([a]) => !/_g\d$/.test(a)).map(([a, q]) => { const { kr, yapi, ...ek } = q; return [a, ek]; })) }; } else { const { mesh, kanat, ...ek } = h; S[ad] = ek; } }
  return JSON.stringify(S);
}
module.exports = { cikar, CIKTI };
if (require.main === module) { const s = cikar(); fs.writeFileSync(CIKTI, s); console.log("ag/basliklar.json yazıldı,", (s.length / 1024).toFixed(0), "KB"); }
