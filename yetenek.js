// Büyücü, şifacı, çağırıcı, keşiş, simyacı ve ozanın yetenekleri. dunya.js'in parçasıdır: ekranı bilmez, durumu (d) değiştirir, olanı `olay` ile bildirir.
// Sayılar ayar.js `roller` içindedir; burada yalnız ne olduğu yazar. `tip` hangi yeteneğin çalışacağını söyler.
const YetenekKur = (A, H, I) => { // I: dunya.js'in iç işlevleri
  const { kis, aciFark, donustur, uzaklik, degiyor, guveKure, rastgele, KAPI } = H, { ayar, olay, bossaVur, iyilestir, yasayan, bossVar, guveler, guveOldur, yerZ, vucut, yukOran, duzMu, kapiyaVur, arena } = I;
  const DUZ = { attack: 0, attack2: 1, attack3: 2 }, lerp = (a, b, q) => a + (b - a) * q, boss2 = (d) => [d.boss.x, d.boss.y, 2.1 * ayar(d.boss).olcek];
  const yeniKisi = () => ({ akis: 0, akisT: 0, nefesB: 0, karsi: 0, ritim: 0, ritimT: 9, ritimD: true, basli: false, bag: null, hizT: 0 }), yeniBoss = () => ({ tutuk: 0, tutukZ: -99, yavas: 0 });

  // ---- nişan: botlar boss'a, oyuncu nişangâhın gösterdiği yere. en: en çok bu kadar uzağa
  function hedef(d, v, en = 99) { const R = () => (rastgele(d) - .5) * .6, g = v.bot && yakinGuve(d, v), T = g ? [g.x, g.y, 1.25 + (g.z || 0)] : v.bot || !v.nisan ? bossVar(d) ? boss2(d).map((x, i) => x + (i < 2 ? R() : 0)) : [v.x + Math.cos(v.yaw) * 9, v.y + Math.sin(v.yaw) * 9, 1] : v.nisan, u = Math.hypot(T[0] - v.x, T[1] - v.y); return u > en ? [v.x + (T[0] - v.x) / u * en, v.y + (T[1] - v.y) / u * en, T[2]] : T; }
  const yakinGuve = (d, v) => duzMu(v.anim) && guveler(d).filter((g) => uzaklik(g, v) < 7).sort((p, q) => uzaklik(p, v) - uzaklik(q, v))[0];
  // ---- uçan şeyler. patla: çarpınca alan hasarı { r }; don: boss'a kıvrılma; del: delip geçer; dost: değdiği arkadaşı iyileştirir; yc: yerçekimi; alan: düştüğü yerde kalan; sac: çarpınca saçılan ruh
  function at(d, v, T, hiz, ek) {
    const x = v.x + Math.cos(v.yaw) * .8, y = v.y + Math.sin(v.yaw) * .8, z = 1.35 + v.z, dx = T[0] - x, dy = T[1] - y, u = Math.max(.6, Math.hypot(dx, dy)), yon = Math.atan2(dy, dx) + (ek.sap || 0), s = u / hiz, vz = ek.yc ? (T[2] - z) / s + ek.yc * s / 2 : (T[2] - z) / u * hiz;
    const m = { no: d.sayac++, kim: v.no, x, y, z, hiz: [Math.cos(yon) * hiz, Math.sin(yon) * hiz, vz], omur: 0, menzil: 24, boy: 1, vurdu: 0, ek: 1, ...ek }; m.on = [x, y, z]; d.mermi.push(m); olay(d, "firladi", { no: v.no, tur: m.tur, yuk: m.yuk || 0 }); return m;
  }
  function carp(d, m, p, bosta) { // m biter: bosta true ise boss'a doğrudan değdi
    const v = d.kisiler[m.kim]; olay(d, "carpti", { no: m.kim, tur: m.tur, x: p[0], y: p[1], z: p[2], r: m.patla?.r || 0, boy: m.boy, buyuk: !!m.buyuk && !(m.del && m.vurdu & 1) });
    if (m.patla) patla(d, v, p[0], p[1], m.patla.r, bosta ? 0 : m.h * .75, { tur: "", sessiz: true, ne: m.ne, buyuk: !!m.buyuk }); if (m.alan) alanKoy(d, v, { ...m.alan, x: p[0], y: p[1] }); if (m.buz && bossVar(d) && uzaklik(d.boss, { x: p[0], y: p[1] }) < (m.patla?.r || 0) + 1.4) d.boss.yavas = m.buz;
    if (m.sac) for (let i = 0; i < m.sac.n; i++) { const a = Math.atan2(m.hiz[1], m.hiz[0]) + Math.PI + (i - (m.sac.n - 1) / 2) * 1.1, r = { no: d.sayac++, kim: m.kim, x: p[0] + Math.cos(a) * .9, y: p[1] + Math.sin(a) * .9, z: Math.max(1, p[2]), hiz: [Math.cos(a) * 9, Math.sin(a) * 9, 2.5], omur: 0, menzil: 22, boy: .8, vurdu: 0, ek: 1, tur: "ruh", h: m.sac.h, don: 7, bekle: .25, ne: "yuklu" }; r.on = [r.x, r.y, r.z]; d.mermi.push(r); }
    if (m.tutustur) tutustur(d, v, p[0], p[1]); return false;
  }
  function mermiAdim(d, m, dt) {
    const v = d.kisiler[m.kim], hz = Math.hypot(...m.hiz); m.omur += dt; if (m.yc) m.hiz[2] -= m.yc * dt;
    if (m.don && bossVar(d) && !d.boss.gizli && m.omur > (m.bekle || 0)) { const T = boss2(d), a = Math.atan2(m.hiz[1], m.hiz[0]), q = Math.atan2(T[1] - m.y, T[0] - m.x), f = Math.abs(aciFark(a, q)); if (f < 1.3 || m.bekle) { const y = donustur(a, q, m.don * dt), g = Math.hypot(m.hiz[0], m.hiz[1]); m.hiz[0] = Math.cos(y) * g; m.hiz[1] = Math.sin(y) * g; m.hiz[2] += (((T[2] - m.z) / Math.max(1, Math.hypot(T[0] - m.x, T[1] - m.y)) * g) - m.hiz[2]) * kis(m.don * dt, 0, 1); } }
    const p = [m.x, m.y, m.z], q = p.map((x, i) => x + m.hiz[i] * dt), kalin = A.nisan.okPay + .12 * m.boy; if (!d.kapi.acik && q[0] > KAPI - .3) { kapiyaVur(d, 30); return carp(d, m, q); }
    for (const g of guveler(d)) { const n = degiyor(p, q, [guveKure(g, ayar(d.boss).uzak.yaricap)], kalin); if (n) { guveOldur(d, g, m.kim); if (!m.del) return carp(d, m, n); } }
    if (m.dost) for (const k of yasayan(d)) if (k !== v && !(m.vurdu & 2 << k.no) && Math.hypot(k.x - q[0], k.y - q[1]) < 1.1) { m.vurdu |= 2 << k.no; iyilestir(d, k, m.dost, m.kim); }
    if (bossVar(d) && !(m.vurdu & 1)) { const n = degiyor(p, q, vucut(d), kalin); if (n) { m.vurdu |= 1; bossaVur(d, v, m.h, { buyuk: !!m.buyuk, nokta: n, denge: m.denge || 1, kusursuz: !!m.kusursuz, ne: m.ne }); if (m.ucuncu) sifaOku(d, v, n); if (!m.del) return carp(d, m, n, true); olay(d, "carpti", { no: m.kim, tur: m.tur, x: n[0], y: n[1], z: n[2], r: m.tur === "mizrak" ? 2.4 : 0, delen: true, boy: m.boy, buyuk: true }); } }
    if (q[2] < yerZ(d, q[0], q[1]) + .05 || q[2] < 4 && arena(d).siper.some(([x, y, r]) => Math.hypot(q[0] - x, q[1] - y) < r * .75)) return carp(d, m, p); [m.x, m.y, m.z] = q; if (m.omur * hz < m.menzil) return true; return m.patla ? carp(d, m, p) : false;
  }
  // ---- bir yerde patlama: boss ve güveler etkilenir
  function patla(d, v, x, y, r, h, { tur = "", denge = 1, sessiz = false, ne = "ulti", buyuk = true } = {}) {
    if (!sessiz) olay(d, "patladi", { no: v.no, tur, x, y, r }); for (const g of guveler(d)) if (Math.hypot(g.x - x, g.y - y) < r + .3) guveOldur(d, g, v.no); const b = d.boss, B = ayar(b), u = Math.hypot(b.x - x, b.y - y); if (!h || !bossVar(d) || b.gizli || u > r + B.yaricap) return false;
    const a = Math.atan2(y - b.y, x - b.x), k = Math.min(u, .9); bossaVur(d, v, h, { buyuk, denge, ne, nokta: [b.x + Math.cos(a) * k, b.y + Math.sin(a) * k, 1.9 * B.olcek] }); return true;
  }
  // ---- yerde kalanlar (d.alan): asit, yag, zehir, delik, duman, yem, ruh, gec (gecikmeli patlama)
  function alanKoy(d, v, a) { const q = { no: d.sayac++, kim: v.no, tikT: 0, yas: 0, ...a }; q.sure = q.t; d.alan.push(q); olay(d, "alanKondu", { no: v.no, tur: q.tur, x: q.x, y: q.y, r: q.r }); return q; }
  function tutustur(d, v, x, y) { for (const q of d.alan.slice()) if (q.kim === v.no && q.t > 0 && (q.tur === "asit" || q.tur === "yag") && Math.hypot(q.x - x, q.y - y) < 4.6) { q.t = 0; alanKoy(d, v, { tur: "gec", ad: "alev", x: q.x, y: q.y, r: 2.5, t: .12 + .1 * (q.tur === "yag"), h: ayar(v).tutusma, ne: "duz" }); } }
  function alanAdim(d, q, dt) {
    const v = d.kisiler[q.kim], b = d.boss, B = ayar(b), u = Math.hypot(b.x - q.x, b.y - q.y), ustte = bossVar(d) && !b.gizli && u < q.r + .6; q.t -= dt; q.yas += dt; q.tikT -= dt;
    if (q.takip) { if (v.durum === "yatik") return false; q.x = v.x; q.y = v.y; }
    if (q.tur === "gec") { if (q.t > 0) return true; const oldu = patla(d, v, q.x, q.y, q.r, q.h, { tur: q.ad, denge: q.denge || 1, ne: q.ne || "ulti" }); if (q.sifa) for (const k of yasayan(d)) if (uzaklik(k, q) < q.r) iyilestir(d, k, q.sifa, q.kim); if (q.tut && oldu) tut(d, v, q.tut); return false; }
    if (q.t <= 0) return false;
    if (q.h && q.tikT <= 0 && ustte && q.tur !== "yem") { q.tikT += .5; if (q.tikT < 0) q.tikT = .5; bossaVur(d, v, q.h, { tur: "tik", nokta: [b.x + (q.x - b.x) / (u || 1) * .6, b.y + (q.y - b.y) / (u || 1) * .6, 1.2] }); } if (q.tur === "yag" && ustte) b.yavas = Math.max(b.yavas, .2);
    if (q.tur === "delik") { for (const g of d.orak.slice()) { const w = Math.hypot(g.x - q.x, g.y - q.y); if (w > 8) continue; const k = 7 * dt / Math.max(.5, w) * 1.2; g.x += (q.x - g.x) * k; g.y += (q.y - g.y) * k; if (w < 1) { if (g.tur === "guve") guveOldur(d, g, q.kim); else d.orak = d.orak.filter((x) => x !== g); } } if (bossVar(d) && !b.gizli && u > .8 && u < 9 && !String(b.anim).startsWith("ulti")) { b.x += (q.x - b.x) / u * 1.5 * dt; b.y += (q.y - b.y) / u * 1.5 * dt; } if (q.t <= dt) patla(d, v, q.x, q.y, q.r + 1.2, q.son, { tur: "delik", denge: 2, ne: "ulti" }); }
    if (q.tur === "ruh" && q.tikZ <= q.yas && bossVar(d) && !b.gizli && u < 7.5) { q.tikZ = q.yas + 1.1; bossaVur(d, v, q.vur, { tur: "tik", nokta: boss2(d) }); olay(d, "ruhVurdu", { no: q.kim, x: q.x, y: q.y }); }
    return true;
  }
  // Yem: boss ona vurursa patlar. Dönen true ise vuruş ona gitti
  function yemVur(d, x, y, r) { let oldu = false; for (const q of d.alan) if (q.tur === "yem" && q.t > 0 && Math.hypot(q.x - x, q.y - y) < r + .6) { q.t = 0; oldu = true; olay(d, "yemVuruldu", { no: q.kim, x: q.x, y: q.y }); if (q.patlar) patla(d, d.kisiler[q.kim], q.x, q.y, 3.4, q.patlar, { tur: "ayna", denge: 2, ne: "skill" }); } return oldu; }
  const yem = (d) => d.alan.findLast((q) => q.tur === "yem" && q.t > 0), bulut = (d, k) => d.alan.findLast((q) => q.tur === "duman" && q.t > 0 && q.yas > .15 && Math.hypot(q.x - k.x, q.y - k.y) < q.r), dumanda = (d, k) => !!bulut(d, k);
  // Boss'un baktığı yer: yem varsa o; hedef dumandaysa ve başka hedef yoksa boşlukta gezinen bir nokta
  function hedefYeri(d, k) { const y = yem(d); if (y) return { ...k, x: y.x, y: y.y, z: 0, yaw: 0 }; const q = bulut(d, k); if (q) { return { ...k, x: q.x + Math.cos(d.zaman * 1.4) * (q.r + 2.5), y: q.y + Math.sin(d.zaman * 1.4) * (q.r + 2.5), z: 0 }; } return k; }
  const gorunen = (d, L) => { const G = L.filter((k) => !dumanda(d, k)); return G.length ? G : L; };
  function tut(d, v, sure) { const b = d.boss; if (b.gizli || String(b.anim).startsWith("ulti") && b.durum === "saldiri" || d.zaman - b.tutukZ < 11 || b.durum === "sersem" || b.durum === "yerde" || b.durum === "oldu") return false; b.durum = "serbest"; b.anim = "idle"; b.kare = 0; b.sira = []; b.uyari = false; b.tehlike = 9; b.av = b.kay = null; b.tutuk = sure; b.tutukZ = d.zaman; olay(d, "tutuldu", { no: v.no, sure }); return true; }
  function uyut(d, v, sure) { const b = d.boss, B = ayar(b); if (!bossVar(d) || b.gizli || String(b.anim).startsWith("ulti") && b.durum === "saldiri" || d.zaman - b.tutukZ < 11 || b.durum === "sersem" || b.durum === "yerde") return false; b.tutukZ = d.zaman; b.sira = []; b.cokuk = false; b.tehlike = 9; b.kare = 0; b.av = b.kay = null; if (B.hamle) { b.durum = "yerde"; b.anim = "yerde"; b.sure = b.sureTam = sure; } else { b.durum = "sersem"; b.anim = "darbe"; b.sure = b.sureTam = sure; } olay(d, "uyudu", { no: v.no }); return true; }

  function sifaOku(d, v, n) { const k = yasayan(d).filter((k) => k.can < k.canMax).sort((a, b) => a.can / a.canMax - b.can / b.canMax)[0]; if (k) { iyilestir(d, k, ayar(v).sifaOk, v.no); olay(d, "sifaUctu", { no: v.no, kime: k.no, x: n[0], y: n[1], z: n[2] }); } }
  // ---- vuruş anı: a.tip'e göre ne çıkar. Dönen true ise dunya.js başka bir şey yapmaz
  function isabet(d, v, a) {
    const P = ayar(v), q = duzMu(v.anim) ? yukOran(v) : 0, G = P.gergin, tam = q >= 1, Y = A.yukleme, kusursuz = tam && v.yuk <= Y.sure + Y.kusursuz, odul = kusursuz ? Y.odul : 1, sira = DUZ[v.anim], h = q > 0 && G ? lerp(a.hasar, G.hasar, q) * odul : a.hasar, yuk = { h, yuk: q, buyuk: tam, kusursuz, denge: 1 + 1.2 * q, ne: q > 0 ? "yuklu" : "duz" };
    if (a.tip === "kure") { const T = hedef(d, v); if (q > 0) at(d, v, T, 9.5, { ...yuk, tur: "kure", boy: 1.2 + 2 * q, patla: { r: 1.3 + 1.7 * q }, don: .7, menzil: 26 }); else at(d, v, T, 12.5, { ...yuk, tur: "kure", boy: sira === 2 ? 1.5 : 1, sap: [.24, -.24, 0][sira], don: 2.6, buyuk: sira === 2, patla: sira === 2 ? { r: 1.7 } : null }); return true; }
    if (a.tip === "isik") { const T = hedef(d, v); if (q > 0) at(d, v, T, 32, { ...yuk, tur: "mizrak", boy: 1 + q, del: true, dost: G.sifa * q, menzil: 28 }); else at(d, v, T, 27, { ...yuk, tur: "isik", boy: sira === 2 ? 1.4 : 1, buyuk: sira === 2, ucuncu: sira === 2 }); return true; }
    if (a.tip === "kirbac" && q > 0) { at(d, v, hedef(d, v), 11, { ...yuk, tur: "kafa", boy: 1.2 + q, patla: { r: 1.5 }, sac: { n: 1 + Math.round(2 * q), h: G.ruh }, menzil: 24 }); return true; }
    if (a.tip === "sise") {
      const T = hedef(d, v, 15); if (q > 0) { const K = q < .5 ? "ates" : q < 1 ? "buz" : "zehir"; at(d, v, T, 14, { ...yuk, tur: "sise", cins: K, boy: 1.3 + q * .7, yc: 18, patla: { r: 1.7 + q }, buyuk: q >= .5, buz: K === "buz" ? 3 : 0, alan: K === "zehir" ? { tur: "zehir", r: 2.6, t: 4, h: G.zehir } : null }); }
      else at(d, v, T, 15, { ...yuk, tur: "sise", cins: ["asit", "yag", "ates"][sira], yc: 18, buyuk: sira === 2, patla: { r: sira === 2 ? 1.8 : 1 }, alan: sira < 2 ? { tur: ["asit", "yag"][sira], r: 1.7, t: 5, h: sira ? 0 : P.asit } : null, tutustur: sira === 2 }); return true;
    }
    if (a.tip === "nota") { const T = hedef(d, v); v.ritimT = 0; v.ritimD = false; if (v.bot) v.ritim = rastgele(d) < .65 ? Math.min(3, v.ritim + 1) : 0; if (q > 0) { d.yarik.push({ x: v.x, y: v.y, yaw: v.yaw, yol: .5, vurdu: false, kim: v.no, tip: "akor", hasar: h, boy: 24, en: .7 + .6 * q, hiz: 24, denge: 1 + q, ne: "yuklu" }); olay(d, "yarikAcildi", { no: v.no, tip: "akor" }); if (!d.kapi.acik && v.x > KAPI - 14) kapiyaVur(d, 45); } else at(d, v, T, 18, { ...yuk, h: h * (1 + P.ritim.kat * v.ritim), tur: "nota", boy: 1 + .25 * v.ritim, buyuk: v.ritim > 1 }); return true; }
    const uz = a.menzil || 14, T = hedef(d, v, uz);
    switch (a.tip) {
      case "ayna": { const g = v.kY ?? v.yaw + Math.PI; alanKoy(d, v, { tur: "yem", x: v.x, y: v.y, yaw: v.yaw, r: .6, t: a.sure, patlar: a.hasar, id: v.id }); v.itme = [Math.cos(g) * 17, Math.sin(g) * 17]; v.dokunulmaz = Math.max(v.dokunulmaz, .35); return true; }
      case "delik": alanKoy(d, v, { tur: "delik", x: T[0], y: T[1], z: 1.9 + yerZ(d, T[0], T[1]), r: 2.6, t: a.sure, h: a.hasar, son: a.sonHasar }); return true;
      case "bag": { const D = yasayan(d).filter((k) => k !== v && uzaklik(k, v) < 16), k = v.bot ? D.sort((p, q) => p.can / p.canMax - q.can / q.canMax)[0] : D.map((k) => [k, Math.abs(aciFark(v.yaw, Math.atan2(k.y - v.y, k.x - v.x))) + uzaklik(k, v) * .02]).sort((p, q) => p[1] - q[1])[0]?.[0]; v.bag = { no: (k || v).no, t: a.sure, tikT: 0 }; olay(d, "bagKuruldu", { no: v.no, kime: v.bag.no }); return true; }
      case "ruh": alanKoy(d, v, { tur: "ruh", x: T[0], y: T[1], r: .7, t: a.sure, vur: a.vur, tikZ: .5 }); return true;
      case "el": alanKoy(d, v, { tur: "gec", ad: "el", x: T[0], y: T[1], r: 2.4, t: .5, h: a.hasar, denge: 1.5, tut: a.sure }); return true;
      case "karsila": v.karsi = a.sure; olay(d, "karsiladi", { no: v.no }); return true;
      case "karsilik": { const b = d.boss, oldu = bossVar(d) && patla(d, v, v.x + Math.cos(v.yaw) * 1.6, v.y + Math.sin(v.yaw) * 1.6, 2.8, v.karsiH || a.hasar, { tur: "karsilik", denge: 4, ne: "skill" }); if (oldu) b.itme = [Math.cos(v.yaw) * 5, Math.sin(v.yaw) * 5]; return true; }
      case "avuc": alanKoy(d, v, { tur: "gec", ad: "avuc", x: T[0], y: T[1], r: 3, t: .55, h: a.hasar, denge: 3 }); return true;
      case "duman": alanKoy(d, v, { tur: "duman", x: v.x, y: v.y, r: a.yaricap, t: a.sure }); return true;
      case "kazan": { const g = Math.atan2(T[1] - v.y, T[0] - v.x), u = Math.max(3, Math.hypot(T[0] - v.x, T[1] - v.y)); [-2.6, 0, 2.6].forEach((x, i) => alanKoy(d, v, { tur: "gec", ad: "kazan", x: v.x + Math.cos(g) * (u + x), y: v.y + Math.sin(g) * (u + x), r: 2.2 + .5 * i, t: .3 + .36 * i, h: a.hasar * (1 + .25 * i), denge: 1.3 })); return true; }
      case "ahenk": for (let i = 0; i < 3; i++) alanKoy(d, v, { tur: "gec", ad: "ahenk", takip: true, x: v.x, y: v.y, r: a.yaricap, t: .02 + .28 * i, h: a.hasar, sifa: a.sifa, ne: "skill" }); return true;
      case "ninni": if (bossVar(d) && uzaklik(v, d.boss) < 20) { olay(d, "patladi", { no: v.no, tur: "ninni", x: d.boss.x, y: d.boss.y, r: 3.6 }); bossaVur(d, v, a.hasar, { buyuk: true, ne: "ulti", nokta: boss2(d) }); uyut(d, v, a.sure); } return true;
    } return false;
  }

  // ---- vurulmadan hemen önce: karşılama ve nefes. Dönen true ise hasar gelmez
  function savun(d, v) {
    const P = ayar(v), nefes = P.nefes && v.durum === "saldiri" && duzMu(v.anim) && v.yuk > .18 && !v.yuklu && v.nefesB <= 0; if (v.karsi <= 0 && !nefes) return false; const E = v.karsi > 0;
    v.karsi = 0; v.yuk = 0; v.dokunulmaz = Math.max(v.dokunulmaz, .75); if (E) v.bekle.skill = Math.min(v.bekle.skill, P.skill.iade); else v.nefesB = P.nefes.bekleme; v.karsiH = E ? P.skill.hasar : P.nefes.hasar; olay(d, "durdurdu", { no: v.no, e: E });
    if (bossVar(d) && !d.boss.gizli && uzaklik(v, d.boss) < 7) { const g = Math.atan2(d.boss.y - v.y, d.boss.x - v.x), u = uzaklik(v, d.boss); v.yaw = g; if (u > 2.8) v.itme = [Math.cos(g) * (u - 2) * 6, Math.sin(g) * (u - 2) * 6]; } v.durum = "saldiri"; v.anim = "karsilik"; v.kare = 0; v.vurulan = 0; v.isabetN = 0; v.yuklu = false; v.takip = false; return true;
  }
  // ---- her adımda kişi: tempo, ritim, ikinci basış
  const ruhu = (d, v) => d.alan.find((q) => q.tur === "ruh" && q.kim === v.no && q.t > 0), ikinci = (d, v) => !!v.zip || !!ruhu(d, v);
  function kisi(d, v, k, dt) {
    const P = ayar(v); for (const a of ["nefesB", "karsi", "hizT", "akisT"]) v[a] = Math.max(0, v[a] - dt); if (v.akisT <= 0) v.akis = 0; v.kY = k.x || k.y ? Math.atan2(k.y, k.x) : null;
    if (P.ritim) { v.ritimT += dt; const bas = k.attack && !v.basli; v.basli = !!k.attack; if (bas && !v.bot && !v.ritimD && v.ritimT > .08) { v.ritimD = true; const tam = Math.abs(v.ritimT - P.ritim.an) < P.ritim.pay; v.ritim = tam ? Math.min(3, v.ritim + 1) : 0; olay(d, "ritim", { no: v.no, tam, kat: v.ritim }); } if (v.ritimT > 1.3) v.ritim = 0; }
    if (v.durum === "kacis" && P.kacisTur === "isinlan") v.gizli = true;
    const r = ruhu(d, v); if (r && r.yas > .3 && k.skill && (v.durum === "serbest" || v.durum === "saldiri" && (duzMu(v.anim) || v.vurulan > 0))) { const eski = [v.x, v.y]; v.x = r.x; v.y = r.y; v.z = yerZ(d, r.x, r.y); r.t = 0; v.durum = "serbest"; v.dokunulmaz = Math.max(v.dokunulmaz, .35); olay(d, "yerDegisti", { no: v.no, x: eski[0], y: eski[1], x2: v.x, y2: v.y }); olay(d, "isinlandi", { no: v.no, x: eski[0], y: eski[1], sessiz: true }); for (const [x, y] of [eski, [v.x, v.y]]) patla(d, v, x, y, 2.6, P.skill.hasar, { tur: "ruh", ne: "skill" }); }
  }
  function kacis(d, v) { const P = ayar(v); if (P.kacisTur === "golge") alanKoy(d, v, { tur: "yem", x: v.x, y: v.y, yaw: v.yaw, r: .6, t: 1.5, patlar: 0, id: v.id }); if (P.kacisTur === "dumanli") alanKoy(d, v, { tur: "duman", x: v.x, y: v.y, r: 1.7, t: 1 }); if (P.kacisTur === "kay") for (const k of yasayan(d)) if (uzaklik(k, v) < 5.5) k.hizT = 3; }
  // Boss'a vuruş değince: keşişin akışı
  function vurdu(d, v, ne) { const P = ayar(v); if (P.akis && ne === "duz") { v.akis = Math.min(P.akis.enCok, v.akis + 1); v.akisT = P.akis.sure; } }
  const bitti = (d, v) => { if (ayar(v).akis && duzMu(v.anim) && !v.isabetN && v.akis) { v.akis = 0; olay(d, "akisBitti", { no: v.no }); } }, tempo = (v) => { const P = ayar(v); return (P.akis && duzMu(v.anim) ? 1 + P.akis.hiz * v.akis : 1) * (v.hizT > 0 && duzMu(v.anim) ? 1.15 : 1); }, kat = (v, duz) => ayar(v).akis && duz ? 1 + ayar(v).akis.hasar * v.akis : 1;
  function adim(d, dt) {
    const biten = new Set(d.alan.slice().filter((q) => !alanAdim(d, q, dt))); d.alan = d.alan.filter((q) => !biten.has(q));
    for (const v of d.kisiler) if (v.bag) { const g = v.bag, k = d.kisiler[g.no]; g.t -= dt; g.tikT -= dt; if (g.t <= 0 || v.durum === "yatik" || k.durum === "yatik" || uzaklik(v, k) > 20) { v.bag = null; continue; } if (g.tikT <= 0) { g.tikT += .5; iyilestir(d, k, ayar(v).skill.can * (k === v ? .6 : 1), v.no); } }
  }
  // Boss tutuluyorsa true: o adım kıpırdamaz
  function bossTut(d, b, dt) { b.yavas = Math.max(0, b.yavas - dt); if (b.tutuk <= 0) return false; b.tutuk -= dt; b.hx = b.hy = 0; if (b.tutuk <= 0) { b.bekleT = Math.max(b.bekleT, .5); olay(d, "kurtuldu"); } return true; }

  // ---- botlar: E ve Q'yu ne zaman kullanacakları. Dönen komut parçası ya da null
  function bot(d, v, u, c) {
    const P = ayar(v), b = d.boss, E = v.bekle.skill <= 0, Q = v.bekle.ulti <= 0, R = () => rastgele(d), T = boss2(d), yar = yasayan(d).filter((k) => k.can < k.canMax * .65), tehlike = b.tehlike < .4 && u < 6.5; if (v.durum !== "serbest") return null;
    switch (P.skill.tip) {
      case "ayna": if (E && u < 5 && tehlike) return { skill: true, x: Math.cos(c), y: Math.sin(c), nisan: T }; if (Q && (guveler(d).length > 1 || R() < .01)) return { ulti: true, nisan: T }; return null;
      case "bag": if (Q && (d.kisiler.some((k) => k.durum === "yatik") || yar.length > 1)) return { ulti: true, nisan: T }; if (E && yar.length) return { skill: true, nisan: T }; return null;
      case "ruh": { const r = ruhu(d, v); if (r) return tehlike && u < 4.5 && r.yas > .4 && uzaklik(r, b) > 5 && R() < .2 ? { skill: true, nisan: T } : null; if (E && R() < .03) { const a = c + (v.zar - .5); return { skill: true, nisan: [b.x + Math.cos(a) * 6.5, b.y + Math.sin(a) * 6.5, 0] }; } if (Q && b.durum !== "yerde" && R() < .02) return { ulti: true, nisan: T }; return null; }
      case "karsila": if (E && b.tehlike < .22 && u < 5 && R() < .12) return { skill: true, nisan: T }; if (Q && R() < .03) return { ulti: true, nisan: T }; return null;
      case "duman": if (E && u < 5.5 && tehlike && R() < .1) return { skill: true, nisan: T }; if (Q && R() < .02) return { ulti: true, nisan: T }; return null;
      case "ahenk": if (E && (u < P.skill.yaricap || yar.some((k) => uzaklik(k, v) < P.skill.yaricap)) && R() < .05) return { skill: true, nisan: T }; if (Q && b.durum === "serbest" && u < 16 && R() < .03) return { ulti: true, nisan: T }; return null;
    } return null;
  }
  return { yeniKisi, yeniBoss, mermiAdim, isabet, savun, kisi, kacis, vurdu, bitti, tempo, kat, adim, bossTut, bot, yemVur, hedefYeri, gorunen, dumanda, ikinci, tiplimi: (P) => !!P.skill.tip };
};
if (typeof module !== "undefined") module.exports = YetenekKur;
