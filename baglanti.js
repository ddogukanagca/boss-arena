// Oda sunucusuyla konuşur: bağlanır, kopunca yeniden dener, gelen durumu tahmin.js'e verir. Ekranı bilmez; olanları `dinle` ile haber verir.
const Baglanti = (() => {
  const dinle = { oda() { }, basla() { }, bitti() { }, hata() { }, durum() { }, koptu() { } }, SAKLA = "boss-arena-oda"; // durum: "bos" | "baglaniyor" | "uyaniyor" | "acik" | "yeniden"
  let sonK = null, s = null, kimlik = null, hal = "bos", T = null, benNo = 0, bekleyen = null, zincir = Promise.resolve(), gonder = [], rtt = 100, istek = null, deneme = 0, kapat = false, sonGelen = 0, geldiler = [];
  const yapay = +new URLSearchParams(location.search).get("gec") || 0; // yalnız deneme: ?gec=80 her iki yöne bu kadar milisaniye ekler
  let sirada = 0; const gecir = (f) => { if (!yapay) return f(); const z = performance.now(); sirada = Math.max(sirada + .01, z + yapay * (1 + Math.random() * .25)); setTimeout(f, sirada - z); }, // sıra bozulmaz, gerçek hat gibi
    halYaz = (h, ek) => { hal = h; dinle.durum(h, ek); };
  const yerel = /^(localhost|127\.\d+\.\d+\.\d+|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|)$/.test(location.hostname), adres = () => yerel ? `ws://${location.hostname || "localhost"}:4190` : AYAR.ag.sunucu;
  const yolla = (m) => { const v = JSON.stringify(m); gecir(() => { if (s?.readyState === 1) s.send(v); }); };
  const sakla = () => { try { if (kimlik) sessionStorage.setItem(SAKLA, JSON.stringify(kimlik)); else sessionStorage.removeItem(SAKLA); } catch { } };
  function baglan() {
    const w = s = new WebSocket(adres()), ilk = performance.now(); w.binaryType = "arraybuffer"; const uyan = setTimeout(() => { if (s === w && w.readyState === 0) halYaz("uyaniyor"); }, 2500); let acildi = false;
    w.onopen = () => { clearTimeout(uyan); acildi = true; if (s !== w) return w.close(); deneme = 0; yolla(kimlik ? { t: "gir", kod: kimlik.kod, jeton: kimlik.jeton, ad: kimlik.ad, surum: AYAR.ag.surum } : { ...istek, surum: AYAR.ag.surum }); yolla({ t: "ping", z: performance.now() }); };
    w.onmessage = (e) => { if (s === w) { const v = e.data; gecir(() => { if (s === w) typeof v === "string" ? yazi(JSON.parse(v)) : ikili(v); }); } };
    w.onclose = (e) => { clearTimeout(uyan); if (s !== w) return; s = null; if (kapat || e.code === 4001) { const m = e.code === 4001 ? "Bu oda başka bir pencerede açıldı." : ""; return birak(m); }
      deneme++; const sure = (performance.now() - ilk) / 1000; if (kimlik ? deneme > 14 : deneme > 14 || e.code === 1013 || e.code === 1008) return birak(e.code === 1013 ? "Sunucu dolu, biraz sonra dene." : kimlik ? "Bağlantı geri gelmedi." : "Sunucuya ulaşılamadı. İnternetini kontrol edip yeniden dene."); halYaz(kimlik ? "yeniden" : "uyaniyor"); setTimeout(() => { if (!s && !kapat && hal !== "bos") baglan(); }, acildi || sure > 5 ? 1000 : Math.min(8000, 1000 * deneme)); };
  }
  function birak(m = "") { const vardi = hal !== "bos"; kapat = true; const w = s; s = null; w?.close(); kimlik = istek = T = bekleyen = null; geldiler = []; gonder = []; sakla(); halYaz("bos"); if (vardi) dinle.koptu(m); }
  async function coz(v) { const a = new DecompressionStream("deflate-raw"), y = a.writable.getWriter(); y.write(v).catch(() => { }); y.close().catch(() => { }); return JSON.parse(await new Response(a.readable).text()); }
  function ikili(v) { const p = coz(v); zincir = zincir.then(async () => { const q = await p; sonGelen = performance.now(); if (T) geldiler.push(q); }).catch(() => { }); }
  function yazi(m) {
    if (m.t === "pong") { rtt = rtt * .7 + (performance.now() - m.z) * .3; return; }
    if (m.t === "girdin") { const ad = kimlik?.ad || istek?.ad || ""; const geri = !!kimlik; kimlik = { kod: m.kod, jeton: m.jeton, ad }; benNo = m.no; sakla(); halYaz("acik"); if (m.savas) yolla({ t: "devam" }); else if (geri) T = null; return; }
    if (m.t === "h") { T?.haber(m.i, m.a, m.k); return; }
    if (m.t === "oda") return dinle.oda(m); if (m.t === "basla") { if (m.devam && T) { T.hazir = false; return; } T = null; geldiler = []; return dinle.basla(m); } // kopup dönünce savaş yeniden kurulmaz
    if (m.t === "bitti") return dinle.bitti(m.ozet); if (m.t === "atildi") return birak("Oda sahibi seni odadan çıkardı."); if (m.t === "hata") { if (m.son || m.yok || !kimlik) return birak(m.m); dinle.hata(m.m); }
  }
  // Savaş kurulunca çağrılır; bundan sonra dünya Tahmin ile ilerler
  function savas(d, no) { T = Tahmin.kur(d, no); geldiler = []; gonder = []; }
  // Sekme uyuduysa biriken eski olaylar üst üste patlamasın diye yalnız sonuncular gösterilir.
  // Her karede: gelen durumları uygular. once: uygulamadan hemen önce çağrılır (ekran eski yerleri saklar). Dönen: gösterilecek olaylar
  function uygula(once) { if (!T) return []; if (!geldiler.length) { if (!T.bayat()) return []; once(); return T.tazele(); } const L = geldiler; geldiler = []; once(); if (L.length > 1) L.at(-1).o = L.slice(L.length > 5 ? -2 : 0).flatMap((p) => p.o); return T.geldi(L.at(-1), benNo, Math.min(40, Math.ceil(rtt / 16.7) + 4)); }
  function ilerle(k) { const r = T.ilerle(k); gonder.push(r.komut); const acele = Paket.degisti(sonK, r.komut); if (gonder.length >= 3 || acele) { sonK = r.komut; yolla({ t: "k", a: T.adim - gonder.length + 1, k: gonder }); gonder = []; } return r.olay; }
  setInterval(() => { if (hal === "acik") yolla({ t: "ping", z: performance.now() }); }, 2000);
  const basla = (i) => { if (s) { const w = s; s = null; w.close(); } kapat = false; deneme = 0; kimlik = null; istek = i; T = null; halYaz("baglaniyor"); baglan(); };
  return {
    dinle, yolla, savas, uygula, ilerle, var_: () => yerel || !!AYAR.ag.sunucu, kur: (ad) => basla({ t: "kur", ad }), gir: (kod, ad) => basla({ t: "gir", kod, ad }), cik() { yolla({ t: "cik" }); const w = s; s = null; setTimeout(() => w?.close(), 300 + yapay * 2); birak(); },
    // Sayfa yenilenirse aynı odaya döner
    geriDon() { let k = null; try { k = JSON.parse(sessionStorage.getItem(SAKLA)); } catch { } if (!k?.kod || !k.jeton) return false; basla(null); kimlik = k; return true; },
    savasta: () => !!T, bekle: () => !T || T.beklesin(), hiz: () => T?.hiz || 1, bilgi: () => ({ hal, rtt: Math.round(rtt), kod: kimlik?.kod || "", no: benNo, sessiz: T ? performance.now() - sonGelen : 0, onde: T?.gecmis, pay: T?.pay }),
  };
})();
