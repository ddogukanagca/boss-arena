// Savaşın özeti: dunya.js'in olaylarını sayar, bitişte gösterilecek sayıları çıkarır. Ekranı ve saati bilmez.
const Ozet = (() => {
  const bos = (n) => ({ basla: null, sure: 0, sonVuran: "", kisiler: Array.from({ length: n }, () => ({ hasar: 0, tutulan: 0, iyilik: 0, kusursuz: 0, sirttan: 0, guve: 0, dusme: 0 })) });
  // Her olayda bir kez çağrılır
  function say(o, olay, d) {
    const k = o.kisiler[olay.no];
    if (olay.ad === "savasBasladi") o.basla = d.zaman;
    else if (olay.ad === "bossaVuruldu") { k.hasar += olay.h; if (olay.kusursuz) k.kusursuz++; if (olay.arkadan) k.sirttan++; }
    else if (olay.ad === "kalkanTuttu" || olay.ad === "kubbeTuttu") k.tutulan += olay.h;
    else if (olay.ad === "iyilesti" && o.kisiler[olay.kim]) o.kisiler[olay.kim].iyilik += olay.h;
    else if (olay.ad === "guveOldu" && k) k.guve++;
    else if (olay.ad === "canGitti") k.sonHamle = olay.hamle;
    else if (olay.ad === "dustu") { k.dusme++; o.sonVuran = k.sonHamle || ""; }
    if (o.basla !== null && (olay.ad === "zafer" || olay.ad === "yenilgi")) o.sure = d.zaman - o.basla;
  }
  // Bitiş ekranının okuduğu düz veri. no: ekranın sahibi olan oyuncu
  function sonuc(o, d, no) {
    const top = o.kisiler.reduce((t, k) => t + k.hasar, 0), B = d.boss;
    return { sonuc: d.sonuc, sure: o.sure, boss: B.id, zorluk: d.zorluk, kalan: B.can / B.canMax, faz: B.faz, sonVuran: o.kisiler[no].sonHamle || o.sonVuran, no, kisiler: o.kisiler.map((k, i) => ({ ...k, id: d.kisiler[i].id, bot: d.kisiler[i].bot, pay: top ? k.hasar / top : 0 })) };
  }
  // Kişisel rekor: kazanınca en kısa süre, kazanamayınca boss'ta bırakılan en az can. Her boss, kişi sayısı ve zorluk ayrı tutulur
  const anahtar = (s) => s.boss + "-" + s.kisiler.length + "-" + s.zorluk;
  function rekorla(eski = {}, s) {
    const y = { deneme: (eski.deneme || 0) + 1, zafer: eski.zafer || 0, sure: eski.sure ?? null, kalan: eski.kalan ?? null }; let yeni = false;
    if (s.sonuc === "zafer") { y.zafer++; y.kalan = 0; if (y.sure === null || s.sure < y.sure) { yeni = true; y.sure = s.sure; } }
    else if (y.kalan === null || s.kalan < y.kalan) { yeni = eski.kalan != null; y.kalan = s.kalan; }
    return { kayit: y, yeni, onceki: { sure: eski.sure ?? null, kalan: eski.kalan ?? null } };
  }
  const saat = (sn) => { const t = Math.max(0, Math.round(sn)); return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0"); };
  return { bos, say, sonuc, rekorla, anahtar, saat };
})();
if (typeof module !== "undefined") module.exports = Ozet;
