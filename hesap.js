// Saf hesaplar: ekranı, tuşları, çizimi bilmez. Veri alır, veri döndürür. Testleri: node test.js
const Hesap = (() => {
  const kis = (v, a, b) => Math.max(a, Math.min(b, v)), TAU = Math.PI * 2;
  const aciFark = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
  const donustur = (a, hedef, adim) => { const d = aciFark(a, hedef); return Math.abs(d) <= adim ? hedef : a + Math.sign(d) * adim; };
  const uzaklik = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  // Tohumlu rastgele sayı (0-1): sırasını d.tohum içinde tutar, aynı tohum hep aynı diziyi verir
  function rastgele(d) { d.tohum = (d.tohum + 0x6D2B79F5) >>> 0; let t = d.tohum; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  // Koni isabeti: (kaynak, yön) önünde, menzil ve yarım açı (derece) içinde mi?
  function konide(k, yon, h, menzil, aciDer, hYaricap = 0) { const d = uzaklik(k, h); if (d - hYaricap > menzil) return false; if (d < hYaricap + .6) return true; const pay = Math.asin(kis(hYaricap / d, 0, 1)); return Math.abs(aciFark(yon, Math.atan2(h.y - k.y, h.x - k.x))) <= aciDer * Math.PI / 180 + pay; }
  // Dünya sınırı: yuvarlak arena + koridor + kapı. acik: kapı kırıldı mı, perde: savaş başladı mı (geri çıkış kapalı)
  // alan: { r: yarıçap, mx: merkezin x'i }. Büyük arenada merkez kayar ki kapı hep aynı yerde kalsın
  const ARENA = 15.4, KAPI = -17.5, ALAN = { r: ARENA, mx: 0 };
  // Arenayı kapının hizasından başlayarak k katına açar. Kapı ve koridor (|y| < 3,5) yerinde kalır, aradaki geçiş yumuşaktır
  function acilim(k, alan = ALAN) {
    const x0 = alan.mx - alan.r, M = x0 + alan.r * k; return (x, y, z = 0) => {
      const q = kis(Math.max(x - x0, Math.abs(y) - 3.5) / 4, 0, 1), e = q * q * (3 - 2 * q), s = 1 + (k - 1) * e, u = Math.hypot(x - alan.mx, y); if (u <= alan.r || e < 1) return [x0 + (x - x0) * s, y * s, z * (1 + (s - 1) * .5), s];
      const v = alan.r * k + u - alan.r, t = 1 - kis((u - alan.r - 6) / 14, 0, 1); return [M + (x - alan.mx) / u * v, y / u * v, z * (1 + (k - 1) * .5 * t), 1]; // duvarın dışı (ağaçlar, dağlar, ay) şişmez, yalnız uzaklaşır
    };
  }
  // Arenanın kişi sayısına göre katı (A: ayar.js)
  const haritaKat = (A, h, kisi) => { const L = (h.alan?.r || ARENA) > 30 ? A.haritaBuyuk : A.harita; return L[Math.min(L.length, Math.max(1, kisi)) - 1]; };
  function arenaBuyut(h, k) { // arena başlığının büyütülmüş kopyası; çizilen köşeler motor.js'te aynı acilim ile taşınır
    if (k === 1) return { ...h, alan: h.alan || ALAN, kat: 1 }; const A = h.alan || ALAN, n = acilim(k, A), x0 = A.mx - A.r, daire = ([x, y, r]) => { const [a, b, , s] = n(x, y); return [a, b, r * s]; };
    return { ...h, kat: k, alan: { r: A.r * k, mx: x0 + A.r * k }, engel: h.engel.map(daire), siper: (h.siper || []).map(daire), yuksek: (h.yuksek || []).map((t) => { const [x, y, , s] = n(t.x, t.y); return { x, y, r: t.r * s, h: t.h * (1 + (s - 1) * .5), rampa: t.rampa.map(([a, boy, en]) => [a, boy * s, en * s]) }; }), isik: h.isik.map(([x, y, z, ...q]) => [...n(x, y, z).slice(0, 3), ...q]), parilti: h.parilti.map(([x, y, z, ...q]) => [...n(x, y, z).slice(0, 3), ...q]) };
  }
  // Yüksek yerler: yuvarlak teras { x, y, r, h } ve ona çıkan rampalar [yön, boy, en]. Yerin yüksekliğini verir
  function zemin(x, y, yuksek = []) {
    let z = 0; for (const t of yuksek) { const dx = x - t.x, dy = y - t.y, u = Math.hypot(dx, dy); if (u <= t.r) { z = Math.max(z, t.h); continue; } for (const [a, boy, en] of t.rampa) { const c = Math.cos(a), s = Math.sin(a), g = dx * c + dy * s; if (g > 0 && g < t.r + boy && Math.abs(dy * c - dx * s) <= en / 2) z = Math.max(z, t.h * kis((t.r + boy - g) / boy, 0, 1)); } } return z;
  }
  // Duvarından geçilmez: ayağın (z) bir adımdan (esik) yüksek olan teras ve rampa yanları dışarı iter
  function yuksekItme(x, y, z, r, yuksek = [], esik = .5) {
    for (const t of yuksek) {
      let dx = x - t.x, dy = y - t.y, u = Math.hypot(dx, dy), rampada = false;
      for (const [a, boy, en] of t.rampa) { const c = Math.cos(a), s = Math.sin(a), g = dx * c + dy * s, p = dy * c - dx * s; if (g <= 0 || g > t.r + boy || Math.abs(p) >= en / 2 + r) continue; const h = t.h * kis((t.r + boy - g) / boy, 0, 1); if (h - z <= esik) { if (Math.abs(p) <= en / 2) rampada = true; continue; } if (g > t.r * .9) { const q = (p < 0 ? -1 : 1) * (en / 2 + r); x = t.x + c * g - s * q; y = t.y + s * g + c * q; dx = x - t.x; dy = y - t.y; u = Math.hypot(dx, dy); } }
      if (!rampada && t.h - z > esik && u < t.r + r && u > 1e-5) { x = t.x + dx / u * (t.r + r); y = t.y + dy / u * (t.r + r); }
    } return [x, y];
  }
  function sinirla(x, y, r, engeller, acik, perde, alan = ALAN) {
    if (x < KAPI + 1.1 && !perde) { // koridor ve kapı boşluğu
      x = Math.max(x, -30.2 + r); const yarim = (x > KAPI - 1 ? 2.45 : 3.0) - r; y = kis(y, -yarim, yarim); if (!acik) x = Math.min(x, KAPI - .6 - r); return [x, y];
    }
    for (const [ex, ey, er] of engeller) { const dx = x - ex, dy = y - ey, d = Math.hypot(dx, dy), m = er + r; if (d < m && d > 1e-5) { x = ex + dx / d * m; y = ey + dy / d * m; } }
    const ux = x - alan.mx, d = Math.hypot(ux, y), m = alan.r - r;
    if (d > m) { if (!perde && acik && x < 0 && Math.abs(y) < 2.45) return [x, kis(y, -2.45 + r, 2.45 - r)]; x = alan.mx + ux * m / d; y *= m / d; }
    return [x, y];
  }
  // Kamera duvarın içine girmesin: hedeften geriye giderken ilk çıkışta durur
  function kameraUzak(hx, hy, dx, dy, uzak, engeller = [], perde = false, alan = ALAN) {
    let son = .6; for (let u = .6; u <= uzak; u += .15) { const x = hx + dx * u, y = hy + dy * u, ic = (Math.hypot(x - alan.mx, y) < alan.r + (perde ? .5 : 1) && !(perde && x < KAPI + 2.7)) || (!perde && x < -14 && x > -30.2 && Math.abs(y) < 2.9); if (!ic || engeller.some((e) => Math.hypot(x - e[0], y - e[1]) < e[2] * .8 && Math.hypot(hx - e[0], hy - e[1]) > e[2] * .8)) break; son = u; } return son;
  }
  // a'dan b'ye giden doğru bir siperin içinden geçiyor mu?
  function siperde(a, b, siperler) { const dx = b.x - a.x, dy = b.y - a.y, u2 = dx * dx + dy * dy || 1; return siperler.some(([x, y, r]) => { const t = ((x - a.x) * dx + (y - a.y) * dy) / u2; return t > .1 && t < .98 && Math.hypot(a.x + dx * t - x, a.y + dy * t - y) < r; }); }
  // Doğru parçası (p1-p2) ile küre merkezi arasındaki en kısa uzaklık ve o noktanın yeri
  function parcaUzak(p1, p2, c) { const d = [p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]], u2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1, t = kis(((c[0] - p1[0]) * d[0] + (c[1] - p1[1]) * d[1] + (c[2] - p1[2]) * d[2]) / u2, 0, 1), q = [p1[0] + d[0] * t, p1[1] + d[1] * t, p1[2] + d[2] * t]; return { uzak: Math.hypot(q[0] - c[0], q[1] - c[1], q[2] - c[2]), q }; }
  // Bir parça gövde kürelerine ([x, y, z, yarıçap]) değiyor mu? Değiyorsa değdiği yer
  function degiyor(p1, p2, kureler, pay = 0) { let iyi = null, en = 0; for (const c of kureler) { const { uzak, q } = parcaUzak(p1, p2, c), ic = c[3] + pay - uzak; if (ic > en) { en = ic; const k = Math.min(1, c[3] / (uzak || 1)); iyi = [c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k, c[2] + (q[2] - c[2]) * k]; } } return iyi; }
  // Nişangâhın gösterdiği nokta: gözden bakış yönüne ilk çarpan gövde, yoksa yer, yoksa uzak
  function nisanNoktasi(goz, yon, kureler, uzak) {
    let en = Infinity; for (const [x, y, z, r] of kureler) { const d = [goz[0] - x, goz[1] - y, goz[2] - z], b = d[0] * yon[0] + d[1] * yon[1] + d[2] * yon[2], c = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] - r * r, q = b * b - c; if (q >= 0 && -b - Math.sqrt(q) > 0) en = Math.min(en, -b - Math.sqrt(q)); }
    const boss = en < Infinity; if (!boss) en = yon[2] < -.01 ? Math.min(uzak, -goz[2] / yon[2]) : uzak; return { nokta: goz.map((v, i) => v + yon[i] * en), boss };
  }
  // Kareleri eşit aralıklı olmayan hareketler: kare <-> saniye. A: { fps, zaman? }
  function sureAt(A, kare) { const Z = A.zaman; if (!Z) return kare / A.fps; const i = kis(Math.floor(kare), 0, Z.length - 2); return Z[i] + (Z[i + 1] - Z[i]) * kis(kare - i, 0, 1); }
  function kareAt(A, sn) { const Z = A.zaman; if (!Z) return sn * A.fps; let i = 0; while (i < Z.length - 2 && Z[i + 1] <= sn) i++; return i + kis((sn - Z[i]) / (Z[i + 1] - Z[i]), 0, 1); }
  // Havada uçan küçük düşmanlar (güveler): vurulacak küreler [x, y, z, yarıçap]
  const guveKure = (m, r) => [m.x, m.y, (m.z || 0) + 1.25, r];
  // Kurulan takıma göre denge. Takımın toplam vuruşu kişi başı hedefin altındaysa eksiği botlar (bot yoksa herkes) daha sert vurarak kapatır;
  // boss'un canı takımın son vuruş gücüyle, boss'un hasarı takımın dayanıklılığıyla orantılıdır. Böylece her rolle kazanılabilir.
  function takimDenge(A, roller, insan = 1) {
    const G = A.takimGuc, n = roller.length, vur = roller.map((r) => G.vur[r] ?? G.hedef), hedef = G.hedef * n, eksik = hedef - vur.reduce((t, x) => t + x, 0), botlu = n > insan, dolduran = (i) => !botlu || i >= insan, pay = vur.reduce((t, x, i) => t + (dolduran(i) ? x : 0), 0), kat = kis(1 + eksik / pay, 1, G.enCok);
    const K = vur.map((x, i) => dolduran(i) ? kat : 1), toplam = vur.reduce((t, x, i) => t + x * K[i], 0);
    const N = Math.min(n, G.etki.length) - 1, kalabalik = Math.max(1, n / 4), yakin = roller.filter((r) => A.roller[r].attack.menzil).length, sifa = roller.some((r) => A.roller[r].skill.sifa || A.roller[r].ulti.sifa),
      ham = Math.max(.45, Math.exp(n === 1 ? G.tek[roller[0]] ?? 0 : roller.reduce((t, r) => t + (G.dayan[r] ?? 0), 0) * G.etki[N] / kalabalik + G.yakinCift[N] * yakin * (yakin - 1) / 2 / kalabalik ** 2 + (sifa ? 0 : G.sifasiz[N]) + (yakin ? 0 : G.yakinsiz[N]))), hasar = Math.min(ham, G.enHasar[N]); // sınırı aşan dayanıklılık hasara değil boss'un canına gider: kimse tek vuruşta ölmez
    return { vur: K, bot: botlu ? kat : 1, can: toplam / hedef * (ham / hasar) ** G.tasma, hasar };
  }
  // Menüde takımın altında yazan kısa denge notu: oyunun bu takıma göre neyi değiştirdiğini söyler
  function takimNotu(A, roller) {
    const D = takimDenge(A, roller), G = A.takimGuc, T = { ...D, hasar: D.hasar / G.olagan[Math.min(roller.length, G.olagan.length) - 1] }, L = [], y = (k) => "%" + Math.round(Math.abs(k - 1) * 100); if (roller.length === 1) return "Tek kişilik denge: boss'un canı ve hasarı düşük, bir kez son nefesle kalkarsın.";
    if (T.bot > 1.04) L.push(`botlar ${y(T.bot)} daha sert vurur`); if (T.hasar < .95) L.push(`boss ${y(T.hasar)} daha hafif vurur`); else if (T.hasar > 1.05) L.push(`boss ${y(T.hasar)} daha sert vurur`); if (Math.abs(T.can - 1) > .05) L.push(`boss'un canı ${y(T.can)} ${T.can > 1 ? "fazla" : "az"}`);
    return L.length ? `Takımına göre: ${L.join(", ")}.` : "Takımın dengeli, boss olağan gücünde.";
  }
  return { takimDenge, takimNotu, haritaKat, zemin, yuksekItme, acilim, arenaBuyut, guveKure, sureAt, kareAt, kis, parcaUzak, degiyor, nisanNoktasi, siperde, ALAN, TAU, aciFark, donustur, uzaklik, rastgele, konide, sinirla, kameraUzak, ARENA, KAPI };
})();
if (typeof module !== "undefined") module.exports = Hesap;
