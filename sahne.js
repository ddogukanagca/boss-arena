// Menü ve bitiş ekranlarının arkasındaki 3D sahneler: oyunun kendi karakterleri, boss'un kendi arenasında poz verir.
// Boss'a göre değişen her şey ayar.js `gorunus` içindedir; yazılmamış boss'ta renginden üretilir.
const Sahne = (() => {
  const TAU = Math.PI * 2, kis = (x, a, b) => Math.min(b, Math.max(a, x)), kadro = (id) => KADRO.find((k) => k.id === id), hex = Motor.hex, $ = (i) => document.getElementById(i);
  const yumusak = (q) => 1 - (1 - kis(q, 0, 1)) ** 3, koyu = (c, k) => c.map((v) => v * k), kar = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  let st = null, ekran = "", t0 = null, etiketler = [], KAM = null, G = null;
  // Boss'un görünüşü: gök cisminin türü ve rengi, uçuşan parçalar, yerden yükseklik, boy
  function gorunus(id) { const g = AYAR.gorunus[id] || {}, r = hex(kadro(id).renk), c = g.renk ? hex(g.renk) : kar(r, [1, 1, 1], .62); return { gok: "ay", parca: "kor", yuzer: 0, boy: 1, ...g, c, krater: g.krater ? hex(g.krater) : kar(c, r, .35), r, olcek: AYAR.bosslar[id]?.olcek || 1 }; }

  // ---- oyuncular
  function kisi(id, anim, kare, [x, y, z = 0], yaw, o = {}) {
    let M = Motor.yerMat(x, y, z, yaw, o.boy || 1); if (o.yatik) { const a = -1.45, c = Math.cos(a), s = Math.sin(a), h = .22; M = Motor.carp(Motor.carp(M, new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, h, 1])), new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, -h * s, 0, -h * c, 1])); }
    return { veri: Motor.kisiYukle(id), anim: VERI[id].h.A[anim] ? anim : "idle", kare, M, beyaz: 0, kenar: o.kenar ?? .5, erime: o.erime || 0, renk: o.renk || kadro(id).renk, uzak: null, seffaf: 0, gecis: null, efekt: false };
  }
  function boss(anim, kare, yer, yaw, goz, o = {}) { const b = kisi(st.boss, anim, kare, yer, yaw, { ...o, boy: G.boy * G.olcek * (o.boy || 1) }), an = b.anim + "_g" + goz; return VERI[st.boss].h.A[an] ? [b, { ...b, anim: an, ayni: true }] : [b]; }
  // Dar pencerede görüş açısı büyür: 16:9'da görünen genişlik görünür kalır
  const genis = (aci, enCok) => Math.atan(Math.tan(aci * Math.PI / 360) * kis(16 / 9 * innerHeight / innerWidth, 1, enCok)) * 360 / Math.PI;
  function kamera(goz, hedef, aci, enCok = 1.9) { const f = Motor.norm(hedef.map((h, i) => h - goz[i])), u0 = Math.hypot(f[0], f[1]), s = [f[1] / u0, -f[0] / u0, 0], u = [s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]]; KAM = { goz, s, u, f }; Motor.kamera(goz, f, genis(aci, enCok)); }
  const yan = (p, a, b, on = 0) => p.map((v, i) => v + KAM.s[i] * a + KAM.u[i] * b - KAM.f[i] * on); // ekrana paralel düzlemde nokta
  const halka = (p, r1, r2, c, a0, a1, par, on, n = 64) => { for (let i = 0; i < n; i++) { const a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n, N = (r, t) => yan(p, Math.sin(t) * r, Math.cos(t) * r, on); Motor.dortgen(N(r1, a), N(r2, a), N(r2, b), N(r1, b), c, par); } };
  const kutup = (p, a, r, on) => yan(p, Math.sin(a) * r, Math.cos(a) * r, on);

  // ---- gök cisimleri: boss'un arkasındaki büyük daire. C: { c: yüz, k: leke, d: dış ışıma }
  const LEKE = [[-.35, .30, .20], [.32, -.22, .26], [.12, .52, .12], [-.22, -.48, .15], [.58, .28, .10], [-.62, -.12, .09], [.02, .06, .08], [.36, .62, .06]];
  const lekeler = (A, r, C, L = LEKE) => { for (const [x, y, k] of L) { Motor.disk(yan(A, x * r, y * r), r * k, C.k, .1, 0); Motor.disk(yan(A, (x - .02) * r, (y - .025) * r), r * k * .78, kar(C.c, C.k, .5), .15, 0); } };
  const GOK = {
    ay: { on: (A, r, C) => lekeler(A, r, C) },
    // Kor güneşi: dönen ışınlar, kararmış lekeler
    kor: { arka(A, r, C, z) { Motor.yildiz(A, r * 1.36, C.d, 18, .80, z * .05, -.35); Motor.yildiz(A, r * 1.22, kar(C.d, C.c, .4), 18, .86, -z * .07, -.25); }, on: (A, r, C) => lekeler(A, r, C, LEKE.slice(0, 5).map(([x, y, k]) => [y, -x, k * .8])) },
    // Orman ayı: çevresini dikenli dallar sarar
    dal: { arka(A, r, C) { for (let i = 0; i < 46; i++) { const a = i * TAU / 46, u = 1.08 + .20 * Math.abs(Math.sin(i * 2.7)), e = .10 * Math.sin(i * 1.9); Motor.cizgi(kutup(A, a, r * .97, .2), kutup(A, a + e, r * u, .2), r * .045, C.dal, true, 0); if (i % 3 === 0) Motor.cizgi(kutup(A, a + e * .6, r * 1.08, .2), kutup(A, a + e + .12, r * (u + .06), .2), r * .03, C.dal, true, 0); } halka(A, r * .955, r * 1.02, C.dal, 0, TAU, 0, .25); }, on: (A, r, C) => lekeler(A, r, C) },
    // Saat kadranı: çentikler ve dönen iki kol
    saat: { on(A, r, C, z) { halka(A, r * .93, r * .97, C.k, 0, TAU, 0, .1); for (let i = 0; i < 60; i++) { const a = i * TAU / 60, b = i % 5 === 0; Motor.cizgi(kutup(A, a, r * (b ? .78 : .87), .12), kutup(A, a, r * .92, .12), r * (b ? .045 : .016), C.k, false, 0); } for (const [h, u, w] of [[.20, .74, .035], [.017, .50, .055]]) { const a = -z * h + 1; Motor.cizgi(kutup(A, a + Math.PI, r * .12, .14), kutup(A, a, r * u, .14), r * w, kar(C.c, C.k, .7), false, 0); } } },
    // Girdap: içe dönen su kolları
    girdap: { on(A, r, C, z) { for (let j = 0; j < 5; j++) for (let i = 0; i < 16; i++) { const a = j * TAU / 5 + i * .17 - z * .22, q = .96 - i * .044, w = .035 * Math.sin((i + 1) / 17 * Math.PI) + .008, N = (b, u) => kutup(A, b, r * u, .1); Motor.dortgen(N(a, q - w), N(a, q + w), N(a + .18, q + w * .95 - .044), N(a + .18, q - w * .95 - .044), C.k, 0); } } },
    // Gül pencere: renkli cam dilimleri
    gul: { on(A, r, C, z, kara) { const R = [[.93, .45, .52], [.50, .62, .95], [.97, .80, .42], [.68, .50, .93]]; for (let i = 0; i < 24; i++) { const a = i * TAU / 24 + z * .02, c = kara ? koyu(R[i % 4], .16) : kar(R[i % 4], C.c, .15); halka(A, r * .80, r * .97, c, a + .02, a + TAU / 24 - .02, .1, .1, 3); } halka(A, r * .755, r * .80, C.k, 0, TAU, 0, .12); halka(A, r * .965, r * 1.02, C.k, 0, TAU, 0, .12); } },
  };
  const acikRenk = () => ({ c: G.c, k: G.krater, d: koyu(kar(G.r, G.c, .3), .34), dal: koyu(G.r, .14) }), karaRenk = () => ({ c: kar(koyu(G.r, .05), [.07, .05, .09], .6), k: kar(koyu(G.r, .03), [.05, .035, .07], .6), d: koyu(kar(G.r, [.8, .1, .15], .6), .20), dal: koyu(G.r, .10) });
  function gok(A, r, z, kara = false) { const C = kara ? karaRenk() : acikRenk(), T = GOK[G.gok] || GOK.ay; Motor.disk(A, r * (kara ? 1.34 : 1.14), C.d, -.6, kara ? .22 : .10); T.arka?.(A, r, C, z); Motor.disk(A, r, C.c, 0, kara ? 0 : .13); if (!kara) Motor.disk(yan(A, -r * .10, r * .10), r * .86, C.c.map((v) => Math.min(1, v * 1.07)), .05, .13); T.on(A, r, C, z, kara); }

  // ---- uçuşan parçalar
  const PARCA = {
    guve(p, b, yon, z, c) { const k = .35 + .65 * Math.abs(Math.sin(z)), c1 = Math.cos(yon), s1 = Math.sin(yon), N = (x, y) => yan(p, (x * c1 - y * s1) * b, (x * s1 + y * c1) * b); for (const w of [-1, 1]) { Motor.dortgen(N(0, .2), N(w * .9 * k, .75), N(w * .95 * k, .1), N(0, -.05), c, .35); Motor.dortgen(N(0, 0), N(w * .62 * k, -.05), N(w * .45 * k, -.6), N(0, -.25), koyu(c, .6), .2); Motor.disk(N(w * .6 * k, .38), b * .12, [1, .33, .41], .02, .5); } Motor.cizgi(N(0, .35), N(0, -.4), b * .13, [.95, .92, 1], true, .03); },
    kor(p, b, yon, z, c) { const s = .6 + .4 * Math.sin(z * 1.7); Motor.disk(p, b * .34, kar(c, [1, .95, .7], s * .7), 0, .9, 1, 0); },
    yaprak(p, b, yon, z, c) { const a = yon + z * .12, k = .25 + .75 * Math.abs(Math.sin(z * .25)), N = (x, y) => yan(p, (x * Math.cos(a) - y * Math.sin(a)) * b, (x * Math.sin(a) + y * Math.cos(a)) * b); Motor.dortgen(N(0, .7), N(.30 * k, 0), N(0, -.7), N(-.30 * k, 0), koyu(c, .95), .3); Motor.cizgi(N(0, .7), N(0, -.8), b * .07, koyu(c, .4), false, .02); },
    cark(p, b, yon, z, c) { Motor.yildiz(p, b * .62, koyu(c, .9), 8, .74, z * .12, 0); Motor.disk(p, b * .22, [.06, .08, .14], .05, 0); },
    kabarcik(p, b, yon, z, c) { halka(p, b * .34, b * .50, c, 0, TAU, .5, 0, 12); Motor.disk(yan(p, -b * .14, b * .16), b * .08, [1, 1, 1], .05, .4, 1, 0); },
    cam(p, b, yon, z, c, i) { const a = yon + z * .1, k = Math.sin(z * .3), N = (x, y) => yan(p, (x * k * Math.cos(a) - y * Math.sin(a)) * b, (x * k * Math.sin(a) + y * Math.cos(a)) * b), R = [[.93, .35, .45], [.45, .62, 1], [1, .80, .40], [.70, .48, .98]][i % 4]; Motor.dortgen(N(-.4, .5), N(.45, .25), N(.1, -.7), N(-.3, -.2), R, .3); },
  };
  function parcalar(z, n, bas, son, dag) { const P = PARCA[G.parca] || PARCA.kor, c = kar(G.r, [1, 1, 1], .30); for (let i = 0; i < n; i++) { const q = (z * (.05 + .03 * (i % 4)) + i * .381) % 1, a = i * 2.4, g = Math.sin(q * Math.PI); P(bas.map((v, k) => v + (son[k] - v) * q + [0, Math.cos(a + q * 3) * dag * q, Math.sin(a * 1.7) * dag * .5 * q][k]), (.30 + .17 * (i % 3)) * g + .01, Math.sin(z + i) * .6, z * (7 + i % 3) + i, c, i); } }
  const isik = (x, y, z, c, g) => [x, y, z, ...c, g], bossIsik = () => kar(G.r, [1, 1, 1], .25);

  // ---- 1. Menü: takım bir çemberde boss'a bakar; sahne sürüklenerek çevrilir
  const MERKEZ = [-1.2, 0], CEMBER = 2.15, ACI = [207, 153, 92, 268].map((a) => a * Math.PI / 180), ACI8 = [200, 160, 122, 238, 88, 272, 56, 304].map((a) => a * Math.PI / 180); // dörtten kalabalıkta çember açılır, boss'un önü boş kalır
  const cember = () => CEMBER + Math.max(0, st.yer.length - 4) * .2, yer = (i) => { const a = (st.yer.length > 4 ? ACI8 : ACI)[i], r = cember(); return [MERKEZ[0] + Math.cos(a) * r, MERKEZ[1] + Math.sin(a) * r]; };
  const bakis = { yon: 0, egim: 0, hiz: 0, tut: false };
  const BOSSX = 6.6;
  // Giriş ekranı menüyle aynı sahnedir; "Tek oyna" deyince kamera takımın arkasına süzülür. giris.v: 1 açılış bakışı, 0 menü
  const giris = { hedef: 0, v: 0 }, girisAc = (a, hemen) => { giris.hedef = a ? 1 : 0; if (hemen) giris.v = giris.hedef; bakis.hiz = 0; if (a) bakis.yon = bakis.egim = 0; document.body.classList.toggle("giris", !!a); };
  function menu(z, goz, dt) {
    if (!bakis.tut) { bakis.yon += bakis.hiz * dt; bakis.hiz *= Math.exp(-dt * 4); }
    giris.v = giris.hedef > giris.v ? Math.min(giris.hedef, giris.v + dt / 1.1) : Math.max(giris.hedef, giris.v - dt / 1.1); const G1 = giris.v * giris.v * (3 - 2 * giris.v), ar = (m, g) => m + (g - m) * G1;
    const a = bakis.yon + Math.sin(z * .25) * ar(.012, .05), e = ar(.13 + Math.max(0, st.yer.length - 4) * .035, .02) + bakis.egim, uz = ar(6.6, 9.4) + Math.max(0, st.yer.length - 4) * .32, p = [MERKEZ[0] - Math.cos(a) * uz * Math.cos(e), MERKEZ[1] - Math.sin(a) * uz * Math.cos(e), .80 + uz * Math.sin(e)], kay = ar(innerWidth > 760 ? .29 : 0, 0), b = a + kay, dik = ar(.17 - Math.max(0, st.yer.length - 4) * .05, .11) - bakis.egim * 1.05; // kay: soldaki menüye yer açar
    kamera(p, [p[0] + Math.cos(b) * 10, p[1] + Math.sin(b) * 10, p[2] + dik * 10], ar(52, 50));
    const L = boss("idle", z * 6, [BOSSX, 0, G.yuzer + (G.yuzer ? .15 * Math.sin(z * 1.1) : 0)], Math.PI, goz, { kenar: .9 }); st.yer.forEach((id, i) => { if (!id) return; const [x, y] = yer(i); L.push(kisi(id, "idle", z * 8 + i * 2.3, [x, y, .06], Math.atan2(-y, BOSSX - x), { kenar: i ? .7 : 1.1 })); });
    const ek = () => {
      const A = [26, 0, 13]; gok(A, 9.4, z); parcalar(z, 24, [3, -1, .5], [11, 0, 8], 7);
      const c = kar(G.r, G.c, .3), [mx, my] = MERKEZ, CEMBER = cember(); Motor.halka(mx, my, .05, CEMBER - .05, CEMBER + .05, c, 0, TAU, 64, .35); Motor.halka(mx, my, .05, CEMBER + .85, CEMBER + .92, c, 0, TAU, 64, .2); for (let i = 0; i < 24; i++) { const q = i * TAU / 24 + z * .03; Motor.halka(mx, my, .05, CEMBER + .97, CEMBER + (i % 6 ? 1.08 : 1.28), c, q - .02, q + .02, 1, .25); }
      st.yer.forEach((id, i) => { const [x, y] = yer(i), k = id ? hex(kadro(id).renk) : [.45, .45, .55]; Motor.halka(x, y, .06, .62, .74, k, 0, TAU, 28, .5); if (id) Motor.halka(x, y, .055, 0, .62, koyu(k, .28), 0, TAU, 28, .1); else for (let j = 0; j < 8; j++) Motor.halka(x, y, .06, .30, .36, k, j * TAU / 8 + z * .3, j * TAU / 8 + .4 + z * .3, 3, .3); });
      const q = Math.atan2(0 - MERKEZ[1], BOSSX - MERKEZ[0]); Motor.dortgen([mx + CEMBER + 1.3, .22, .05], [mx + CEMBER + 1.3, -.22, .05], [mx + CEMBER + 1.85, 0, .05], [mx + CEMBER + 1.85, 0, .05], c, .4);
    };
    return { kisiL: L, ek, isiklar: [isik(MERKEZ[0] - 2.4, -1, 3, [.95, .92, 1], 95), isik(BOSSX - 2.4, 0, 3.6, bossIsik(), 120), isik(MERKEZ[0], 2.6, 2.6, [.85, .88, 1], 60)] };
  }

  // Gök cismini ekranın istenen yerine koyar: yatay (sağ +) ve dikey, görüş konisi oranıyla; arena duvarının önünde kalır
  function gokYeri(yatay, dikey, yari) { const ah = VERI["arena_" + kadro(st.boss).arena].h, al = Hesap.arenaBuyut(ah, Hesap.haritaKat(AYAR, ah, (st.takim || st.yer.filter(Boolean)).length)).alan, k = Math.min(36, al.mx + al.r - 2.2 - KAM.goz[0]), e = k / KAM.f[0]; return [KAM.goz.map((v, i) => v + (KAM.f[i] + KAM.s[i] * yatay + KAM.u[i] * dikey) * e), yari * e]; }

  // ---- 2. Zafer: gök dolar, takım hasarı kadar yüksek taşların üstünde
  const SIRA = { 1: [0], 2: [1.5, -1.5], 3: [0, 2.4, -2.4], 4: [1.5, -1.5, 4.1, -4.1] }, sira = (n) => Array.from({ length: n }, (_, i) => n < 5 ? [0, SIRA[n][i]] : i < 4 ? [0, SIRA[4][i]] : [2.5, [0, 2.9, -2.9, 5.8][i - 4]]); // [derinlik, yan]: beşinciden sonrası arka sırada
  function tas(x, y, h, w, der, c) { const a = y + w, b = y - w, X = x - der, Y = x + der; Motor.dortgen([X, a, 0], [X, b, 0], [X, b, h], [X, a, h], koyu(c, .62), 0); Motor.dortgen([X, a, h], [X, b, h], [Y, b, h], [Y, a, h], c, .02); Motor.dortgen([X - .01, a, h - .07], [X - .01, b, h - .07], [X - .01, b, h], [X - .01, a, h], koyu(c, 1.35), .05); for (const s of [-1, 1]) { const u = y + w * s; Motor.dortgen([X, u, 0], [Y, u, 0], [Y, u, h], [X, u, h], koyu(c, .4), 0); } for (let z = .42; z < h - .12; z += .42) Motor.dortgen([X - .01, a, z], [X - .01, b, z], [X - .01, b, z + .035], [X - .01, a, z + .035], koyu(c, .42), 0); }
  const boylar = (g) => { const K = st.ozet.kisiler, en = Math.max(...K.map((k) => k.pay)) || 1; return K.map((k, i) => .22 + 1.0 * k.pay / en * yumusak(g - .25 - i * .12)); };
  function zafer(z, goz, dt, g) {
    const YX = sira(st.takim.length), Y = YX.map((q) => q[1]), X = YX.map((q) => q[0]), H = boylar(g).map((h, i) => h + (X[i] ? 1.1 : 0)); kamera([-11, Math.sin(z * .22) * .2, 2.3], [0, 0, 3.6], 47, 1.75); const yerde = VERI[st.boss].h.A.yerde;
    const L = st.takim.map((id, i) => kisi(id, "idle", z * 8 + i * 2.3, [X[i], Y[i], H[i]], Math.PI - Y[i] * .06, { kenar: i === st.ozet.no ? 1.1 : .7 })); L.push(...boss(yerde ? "yerde" : "darbe", yerde ? 10 : 4, [6, 0, 0], Math.PI, goz, { erime: .42 + .05 * Math.sin(z) }));
    const [A, r] = gokYeri(0, .185, .215 * yumusak(.35 + g * .5)), ek = () => { gok(A, r, z); st.takim.forEach((id, i) => { tas(X[i], Y[i], H[i], .86, .75, kar([.30, .29, .38], G.r, .10)); const c = hex(kadro(id).renk); const x = X[i] - .77; Motor.dortgen([x, Y[i] + .86, 0], [x, Y[i] - .86, 0], [x, Y[i] - .86, .06], [x, Y[i] + .86, .06], c, .5); }); parcalar(z, 32, [5, 0, 1], [14, 0, 9], 6); };
    return { kisiL: L, ek, gok: [A, r], isiklar: [isik(-3, 2.6, 3.4, [1, .95, .9], 110), isik(-3, -2.6, 3.4, [.95, .95, 1], 110), isik(5, 0, 3, bossIsik(), 110)] };
  }

  // ---- 3. Yenilgi: gök kararır, yanan yay boss'un kalan canı; takım yerde, boss ayakta
  const DUSUS = [[.2, 1.2], [-.3, -.4], [.6, 2.3], [-.2, -1.5], [.1, .6], [-.1, 2.8], [.2, -.9], [0, 1.9]]; // [öne arkaya kayma, dönüş]
  function yenilgi(z, goz, dt, g) {
    const n = st.takim.length, YX = sira(n), Y = YX.map((q) => q[1]); kamera([-9.5, Math.sin(z * .2) * .15, 1.5], [0, 0, 2.75], 48, 1.7);
    const L = st.takim.map((id, i) => kisi(id, "darbe", 3, [.3 + DUSUS[i][0] + YX[i][0], Y[i] - .5, 0], DUSUS[i][1], { yatik: true, kenar: i === st.ozet.no ? .8 : .45 })); L.push(...boss("idle", z * 6, [2.6, 4.5, G.yuzer * .35 + .1 * Math.sin(z * 1.1) * (G.yuzer ? 1 : 0)], Math.PI + .45, goz, { kenar: 1, renk: "#ff5468" }));
    const [A, r] = gokYeri(.09, .135, .235), ek = () => {
      const k = st.ozet.kalan * yumusak((g - .2) / 1.2), e = st.eniyi; gok(A, r, z, true); halka(A, r * 1.02, r * 1.12, [.20, .13, .20], 0, TAU, .02, .25); halka(A, r * 1.01, r * 1.15, [.90, .18, .25], 0, TAU * k, .55, .35); if (AYAR.bosslar[st.boss]?.faz) for (const f of AYAR.bosslar[st.boss].faz.esik) halka(A, r * 1.0, r * 1.17, [.04, .02, .06], TAU * f - .012, TAU * f + .012, 0, .45, 2);
      if (e > 0) halka(A, r * 1.02, r * 1.22, [1, .95, 1], TAU * e - .012, TAU * e + .012, .5, .5, 2); Motor.yildiz(kutup(A, TAU * k, r * 1.08, .6), r * (.18 + .02 * Math.sin(z * 5)), [1, .75, .7], 4, .10, .4, .2); parcalar(z, 22, [2, 3, 1], [9, -5, 7], 7);
    };
    return { kisiL: L, ek, gok: [A, r], isiklar: [isik(-.4, 3.2, 3.6, kar(G.r, [1, .4, .45], .5), 130), isik(-1.6, -1.2, 2.8, [1, .62, .66], 120), isik(-1.4, 2, 2.2, [.9, .6, .7], 60)] };
  }

  // ---- karakterlerin üstündeki yazılar
  function etiketKur() {
    const E = $("etiket"), o = st.ozet; etiketler = []; E.replaceChildren(); E.hidden = false;
    const ekle = (sinif, p, html, renk, tikla) => { const e = document.createElement(tikla ? "button" : "div"); e.className = sinif; e.innerHTML = html; if (renk) e.style.setProperty("--renk", renk); if (tikla) e.onclick = () => tikla(e); E.append(e); etiketler.push({ e, p }); };
    if (ekran === "menu") st.yer.forEach((id, i) => { const [x, y] = yer(i); ekle("ekYer" + (i ? "" : " ben") + (id ? "" : " bos"), () => [x, y, id ? 2.45 : .75], id ? `<b>${kadro(id).ad}</b><span>${i ? "Yapay zeka" : "Sen"}</span>` : "<b>Boş yer</b><span>Rol seç</span>", id ? kadro(id).renk : "#8b8799", (e) => st.yerSec?.(i, e)); if (st.etiket) { const e = etiketler.at(-1).e, [ad, alt, renk] = st.etiket[i]; e.querySelector("b").textContent = ad; e.querySelector("span").textContent = alt; if (renk) e.querySelector("span").style.color = renk; } });
    if (ekran === "menu" && st.bossEtiket) { ekle("ekYer ekBoss" + (st.bossEtiket[2] ? " ben" : ""), () => [BOSSX, 0, G.yuzer + 4.5 * G.olcek * G.boy], "<b></b><span></span>", kadro(st.boss).renk, st.bossSec); const e = etiketler.at(-1).e; e.querySelector("b").textContent = st.bossEtiket[0]; e.querySelector("span").textContent = st.bossEtiket[1]; }
    if (ekran !== "menu") { const YX = sira(st.takim.length), Y = YX.map((q) => q[1]); st.takim.forEach((id, i) => ekle("ekPay" + (i === o.no ? " ben" : ""), (g) => ekran === "zafer" ? [YX[i][0], Y[i], boylar(g)[i] + (YX[i][0] ? 1.1 : 0) + 2.2] : [.3 + DUSUS[i][0] + YX[i][0], Y[i] - .5, .85], `<b>%${Math.round(o.kisiler[i].pay * 100)}</b><span></span>`, kadro(id).renk)); E.querySelectorAll(".ekPay span").forEach((s, i) => { s.textContent = (st.adlar?.[i] || kadro(st.takim[i]).ad) + (i === o.no ? " (sen)" : ""); }); }
  }
  function etiketYaz(g) { for (const { e, p } of etiketler) { const r = Motor.ekrana(p(g)), var_ = r && r[0] > -.1 && r[0] < 1.1; e.style.visibility = var_ ? "" : "hidden"; if (var_) { e.style.left = r[0] * 100 + "%"; e.style.top = r[1] * 100 + "%"; } } }

  const EKRAN = { menu, zafer, yenilgi }; let onceZ = 0;
  function kare(z, goz) {
    if (!st) return null; t0 ??= z; const g = z - t0, s = EKRAN[ekran](z, goz, kis(z - onceZ, 0, .05), g), K = document.documentElement.style; onceZ = z; etiketYaz(g);
    if (s.gok) { const [A, r] = s.gok, m = Motor.ekrana(A), u = Motor.ekrana(yan(A, 0, r)); if (m && u) { K.setProperty("--ayx", m[0] * 100 + "vw"); K.setProperty("--ayy", m[1] * 100 + "vh"); K.setProperty("--ayr", (m[1] - u[1]) * 100 + "vh"); } } return s;
  }
  const css = (c) => `rgb(${c.map((v) => Math.round(kis(v, 0, 1) * 255)).join(" ")})`;
  function ac(ad, durum) { const ilk = ekran !== ad || st?.boss !== durum.boss; // menü: { rol, boss, yer: [4 rol ya da null], yerSec }; bitiş: { boss, takim, ozet, eniyi }
    st = { eniyi: 0, ...durum }; G = gorunus(st.boss); if (ekran !== ad) t0 = null; ekran = ad; document.body.dataset.sahne = ad; const K = document.documentElement.style; K.setProperty("--boss", kadro(st.boss).renk); K.setProperty("--gok", css(G.c)); K.setProperty("--gokYazi", css(koyu(kar(G.r, [.5, .45, .6], .4), .26))); Oyun.sahneAc(kare, ilk); etiketKur();
  }
  function kapat() { st = null; ekran = ""; delete document.body.dataset.sahne; Oyun.sahneAc(null); $("etiket").replaceChildren(); $("etiket").hidden = true; }

  // ---- menüde sahneyi sürükleyerek çevirme
  function surukle() {
    const c = $("ekran"); let x = 0, y = 0, t = 0; const bitir = () => { bakis.tut = false; document.body.classList.remove("cekiyor"); };
    c.addEventListener("pointerdown", (e) => { if (ekran !== "menu" || giris.hedef || e.button) return; bakis.tut = true; bakis.hiz = 0; x = e.clientX; y = e.clientY; t = e.timeStamp; try { c.setPointerCapture(e.pointerId); } catch { } document.body.classList.add("cekiyor", "cevirdi"); });
    c.addEventListener("pointermove", (e) => { if (!bakis.tut) return; const dx = e.clientX - x, dy = e.clientY - y, dt = Math.max(8, e.timeStamp - t) / 1000, k = 3.4 / innerWidth; bakis.yon += dx * k; bakis.egim = kis(bakis.egim + dy * .0022, -.11, .55); bakis.hiz = kis(bakis.hiz * .6 + dx * k / dt * .4, -2.5, 2.5); x = e.clientX; y = e.clientY; t = e.timeStamp; });
    for (const o of ["pointerup", "pointercancel", "lostpointercapture"]) c.addEventListener(o, bitir); c.addEventListener("dblclick", () => { if (ekran !== "menu") return; bakis.yon = ((bakis.yon + Math.PI) % TAU + TAU) % TAU - Math.PI; bakis.hiz = -bakis.yon * 4; bakis.egim = 0; });
  }
  return { girisAc, giriste: () => ekran === "menu" && !!giris.hedef, ac, kapat, surukle, gorunus, bakis };
})();
