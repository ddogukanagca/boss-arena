// Sunucu ile tarayıcının ortak dili: komutu ve durumu küçültür, geleni denetler. Ekranı, ağı ve saati bilmez.
const Paket = (() => {
  const BAYRAK = ["kos", "attack", "skill", "ulti", "kacis", "basili", "kilit", "kanat"], ANLIK = ["attack", "skill", "ulti", "kacis", "kanat"]; // ANLIK: basıldığı an bir kez sayılan tuşlar
  const yuv = (x, k = 1e4) => Math.round(x * k) / k, sayi = (x, en) => typeof x === "number" && Number.isFinite(x) ? Math.max(-en, Math.min(en, x)) : 0;
  const BOS = { x: 0, y: 0 };
  // Komut -> [x, y, tuşlar, nişan x, y, z]
  function komutYaz(k) { let b = 0; BAYRAK.forEach((ad, i) => { if (k[ad]) b |= 1 << i; }); return [yuv(k.x, 1e3), yuv(k.y, 1e3), b, ...(k.nisan ? k.nisan.map((n) => yuv(n, 1e2)) : [])]; }
  // Gelen dizi güvenilmezdir: her sayı sınırlanır, yürüme yönü en çok 1 uzunluğunda olur
  function komutOku(L) {
    if (!Array.isArray(L)) return { ...BOS }; const k = { x: sayi(L[0], 1), y: sayi(L[1], 1) }, u = Math.hypot(k.x, k.y), b = sayi(L[2], 255) | 0; if (u > 1) { k.x /= u; k.y /= u; } BAYRAK.forEach((ad, i) => { if (b & 1 << i) k[ad] = true; }); if (L.length >= 6) k.nisan = [sayi(L[3], 500), sayi(L[4], 500), sayi(L[5], 100)]; return k;
  }
  const surdur = (k) => { const y = { ...k }; for (const a of ANLIK) delete y[a]; return y; }; // komut gelmeyince: yürümeye devam, vuruşu yineleme
  const degisti = (a, b) => !a || a[2] !== b[2] || Math.hypot(a[0] - b[0], a[1] - b[1]) > .08; // yazılmış iki komut: tuş ya da yürüme yönü farklı mı
  const ekle = (k, gec) => { const y = { ...k }; for (const a of ANLIK) if (gec[a]) y[a] = true; return y; }; // geç kalan tuş kaybolmaz
  // Durum: ekranın kendi tuttukları (on, olay) ve haritanın adı gönderilmez
  const sade = (ad, v) => ad === "on" || ad === "olay" || ad === "arena" ? undefined : typeof v === "number" ? yuv(v) : v;
  const durumYaz = (d, ek) => JSON.stringify({ ...ek, d }, sade);
  // Gelen durumu eldekinin içine yazar. Oyuncu ve boss nesneleri aynı kalır, çünkü ekran onlara bağlıdır
  function durumUygula(d, y) {
    const { kisiler, boss, ...ek } = y; Object.assign(d, ek); kisiler.forEach((k, i) => Object.assign(d.kisiler[i], k)); Object.assign(d.boss, boss);
    for (const m of d.mermi) m.on ||= [m.x, m.y, m.z]; for (const m of d.orak) m.on ||= [m.x, m.y, m.yon, m.z || 0]; return d;
  }
  return { komutYaz, komutOku, degisti, surdur, ekle, durumYaz, durumUygula, yuv, BOS };
})();
if (typeof module !== "undefined") module.exports = Paket;
