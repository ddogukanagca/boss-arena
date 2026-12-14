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
  const guveKure = (m, r) => [m.x, m.y, 1.25, r];
  return { guveKure, sureAt, kareAt, kis, parcaUzak, degiyor, nisanNoktasi, siperde, ALAN, TAU, aciFark, donustur, uzaklik, rastgele, konide, sinirla, kameraUzak, ARENA, KAPI };
})();
if (typeof module !== "undefined") module.exports = Hesap;
