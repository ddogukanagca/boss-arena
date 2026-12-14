// Gecikmeyi gizler. Oyuncunun bilgisayarı aynı kuralları birkaç adım önden işletir: tuşa basınca beklemeden hareket edersin.
// Sunucunun gerçek durumu gelince geçmiş onunla değiştirilir, aradaki adımlar kendi komutlarınla yeniden oynatılır. Ekranı ve ağı bilmez.
const Tahmin = (() => {
  const dugum = typeof module !== "undefined", D = dugum ? require("../dunya.js") : Dunya, P = dugum ? require("./paket.js") : Paket;
  const KESIN = new Set(["zafer", "yenilgi", "dustu", "fazDegisti", "savasBasladi", "kapiKirildi", "sonNefes", "sersem", "avBasladi"]); // büyük anlar: yalnız sunucu söyleyince gösterilir, geri alınmaz
  const EN_AZ = 2, YAKIN = 14, EN_ONDE = 70, anahtar = (o) => [o.ad, o.no, o.hamle, o.tur, o.saldiri, o.kim].join("|");
  // no: bu ekranın oyuncusu, -1 ise boss'u o yönetir
  function kur(d, no) {
    const T = { d, no, adim: 0, sunucu: 0, hazir: false, hiz: 1, hedef: EN_AZ, pay: null, gecmis: 0 }; let kom = new Map(), uzak = [], haber = new Map(), gosterilen = [], anlik = null, bayat = false; // uzak: ötekilerin son bilinen komutu (boss: uzak.boss); haber: onların ileri adımlardaki tuşları
    const oku = (c) => c ? P.surdur(P.komutOku(c)) : undefined;
    function komutlar(benim, n) { const K = uzak.slice(); K.boss = uzak.boss; const h = haber.get(n); if (h) for (const [i, k] of h) { K[i] = k; uzak[i] = P.surdur(k); } K[no < 0 ? "boss" : no] = benim; return K; }
    // Ekranda bir kez görünen olay, yeniden oynatmada ikinci kez görünmez
    function yeniler(L, n, kullanildi) { return L.filter((o) => { if (KESIN.has(o.ad)) return false; const a = anahtar(o), e = gosterilen.find((g) => g.a === a && Math.abs(g.n - n) <= YAKIN && !kullanildi.has(g)); if (e) { kullanildi.add(e); return false; } const g = { a, n }; gosterilen.push(g); kullanildi.add(g); return true; }); }
    // Bir adım ileri. Dönen: gösterilecek olaylar ve yollanacak komut
    T.ilerle = (k) => { const c = P.komutYaz(k), y = P.komutOku(c); T.adim++; kom.set(T.adim, y); const L = D.adim(d, komutlar(y, T.adim)).filter((o) => !KESIN.has(o.ad)); for (const o of L) gosterilen.push({ a: anahtar(o), n: T.adim }); return { olay: L, komut: c }; };
    T.beklesin = () => !T.hazir || T.adim - T.sunucu > EN_ONDE; // bağlantı durduysa önden gitmeyi bırak
    // Son gerçek durumdan bugüne yeniden oynat
    function yeniden() {
      P.durumUygula(d, JSON.parse(anlik.d)); uzak = anlik.k.map(oku); uzak.boss = oku(anlik.kb); bayat = false; const kullanildi = new Set(), olay = []; let son = P.BOS; T.gecmis = T.adim - anlik.a;
      for (let n = anlik.a + 1; n <= T.adim; n++) { son = kom.get(n) || P.surdur(son); olay.push(...yeniler(D.adim(d, komutlar(son, n)), n, kullanildi)); } return olay;
    }
    // Başka bir oyuncunun tuşu değişti (i: -1 ise boss). Geçmiş bir adımsa dünya yeniden oynatılır
    T.haber = (i, n, c) => { if (!anlik || n <= anlik.a || n > T.adim + 120 || i === no) return; if (!haber.has(n)) haber.set(n, new Map()); haber.get(n).set(i < 0 ? "boss" : i, P.komutOku(c)); if (n <= T.adim) bayat = true; };
    T.tazele = () => bayat ? yeniden() : []; T.bayat = () => bayat;
    // Sunucunun durumu geldi. Dönen: gösterilecek olaylar
    T.geldi = (p, kisiNo, onde = 6) => {
      if (p.a <= T.sunucu && T.hazir) return []; const olay = []; T.sunucu = p.a;
      for (const { a, ...o } of p.o) { const k = anahtar(o), i = KESIN.has(o.ad) ? -1 : gosterilen.findIndex((g) => g.a === k && Math.abs(g.n - a) <= YAKIN); if (i >= 0) gosterilen.splice(i, 1); else olay.push(o); }
      if (!T.hazir || T.adim < p.a) { T.adim = p.a + onde; T.hazir = true; kom.clear(); } const pay = p.p.find(([n]) => n === kisiNo)?.[1]; T.pay = pay ?? null;
      if (pay !== null && pay !== undefined) { // komutlar sunucuya tam zamanında varsın: geç kalıyorsa biraz hızlan, çok erkense yavaşla
        if (pay < 1) T.hedef = Math.min(10, T.hedef + .5); else T.hedef = Math.max(EN_AZ, T.hedef - .01); const f = T.hedef - pay; if (Math.abs(f) > 20) { T.adim = Math.max(p.a, T.adim + Math.round(f)); T.hiz = 1; } else T.hiz = 1 + Math.max(-.05, Math.min(.05, f * .012)); }
      anlik = { a: p.a, d: JSON.stringify(p.d), k: p.k, kb: p.kb }; olay.push(...yeniden()); for (const n of haber.keys()) if (n <= p.a) haber.delete(n);
      for (const n of kom.keys()) if (n <= p.a) kom.delete(n); gosterilen = gosterilen.filter((g) => g.n > p.a - 40); return olay;
    };
    return T;
  }
  return { kur };
})();
if (typeof module !== "undefined") module.exports = Tahmin;
