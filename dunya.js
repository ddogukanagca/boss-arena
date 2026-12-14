// Oyunun kuralları: ekranı, sesi, tuşları bilmez. Durumu (d) ve komutları alır, bir adım ilerletir.
// Durum düz veridir (JSON'a çevrilebilir): aynı tohum ve aynı komutlar hep aynı sonucu verir.
// Ekranın bilmesi gerekenleri d.olay listesine yazar; oyun.js onları ses, kıvılcım ve yazıya çevirir.
const Dunya = (() => {
  const dugum = typeof module !== "undefined", yetenekKur = dugum ? require("./yetenek.js") : YetenekKur, A = dugum ? require("./ayar.js") : AYAR, H = dugum ? require("./hesap.js") : Hesap;
  const { kis, aciFark, donustur, uzaklik, konide, sinirla, zemin, yuksekItme, rastgele, siperde, degiyor, guveKure, sureAt, kareAt, KAPI, ALAN } = H;
  let Y; // yetenek.js: altı rolün yetenekleri (dosyanın sonunda kurulur)
  const ADIM = 1 / 60; // oyun her bilgisayarda saniyede tam 60 adım ilerler

  // ---- değişmeyen bilgiler: duruma yazılmaz, bir kez tanıtılır
  const hareket = {}, yer = {}, ayarlar = {};
  const karakterTanit = (id, h) => { hareket[id] = h.A; }, arenaTanit = (id, h) => { yer[id] = { engel: h.engel, siper: h.siper || [], alan: h.alan || ALAN, yuksek: h.yuksek || [] }; };
  function bossAyar(id) { const B = { ...A.boss, olcek: 1, ...A.bosslar[id] }; if (B.hareket) B.hareket = Object.fromEntries(Object.entries(B.hareket).map(([k, h]) => [k, h.yaricap ? { ...h, yaricap: h.yaricap * B.olcek } : h])); for (const ad of ["attack", "skill", "ulti"]) { B[ad] = { ...B[ad] }; for (const m of ["menzil", "yaricap"]) if (B[ad][m]) B[ad][m] *= B.olcek; } return B; }
  const ayar = (v) => ayarlar[v.id] ||= v.tip === "boss" ? bossAyar(v.id) : { ...A.oyuncu, ...A.roller[v.id] };
  const fps = (v) => hareket[v.id][v.anim].fps, kareSayi = (v) => hareket[v.id][v.anim].n;
  const kok = (v, f) => { const K = hareket[v.id][v.anim].kok, i = kis(Math.floor(f), 0, K.length - 1), j = Math.min(K.length - 1, i + 1); return K[i] + (K[j] - K[i]) * kis(f - i, 0, 1); };

  const yerZ = (d, x, y) => zemin(x, y, yer[d.arena].yuksek); // o noktada yerin yüksekliği
  // ---- vurulan gövde ve vuran silah (Blender'dan kare kare gelir)
  function vucut(d) { // boss'un gövde küreleri, dünyadaki yerleriyle
    const b = d.boss, B = ayar(b), L = hareket[b.id][b.anim]?.vucut; if (b.gizli) return []; const o = B.olcek, c = Math.cos(b.yaw), s = Math.sin(b.yaw); if (!L) return [1, 2.2, 3.2].map((z) => [b.x, b.y, z * o, B.yaricap]);
    return L[Math.floor(Math.max(0, b.kare)) % L.length].map(([x, y, z, r]) => [b.x + (x * c - y * s) * o, b.y + (x * s + y * c) * o, z * o, r * o]);
  }
  const gozler = (d) => { const b = d.boss, L = hareket[b.id][b.anim]?.goz, o = ayar(b).olcek, c = Math.cos(b.yaw), s = Math.sin(b.yaw); return !L || b.gizli ? [] : L[Math.floor(Math.max(0, b.kare)) % L.length].map(([x, y, z, r]) => [b.x + (x * c - y * s) * o, b.y + (x * s + y * c) * o, z * o, r * o]); }; // boss'un kanat gözleri
  function silahlar(v, f) { // karenin kesrinde silahın uçları: [[p1, p2, kalınlık], ...]
    const H_ = hareket[v.id][v.anim], o = ayar(v).olcek || 1, S = H_.silah, q = kis(f * 4, 0, S.length - 1), i = Math.floor(q), j = Math.min(S.length - 1, i + 1), t = q - i, c = Math.cos(v.yaw), s = Math.sin(v.yaw), N = (k) => { const [x, y, z] = [0, 1, 2].map((m) => S[i][k + m] + (S[j][k + m] - S[i][k + m]) * t); return [v.x + (x * c - y * s) * o, v.y + (x * s + y * c) * o, z * o + (v.z || 0)]; };
    return H_.kalin.map((r, k) => [N(k * 6), N(k * 6 + 3), r * o]);
  }
  // Yakın vuruş: isabet karesinin çevresindeki kısa sürede silah boss'un gövdesine değerse bir kez sayılır
  function silahDegdi(d, v, a, f0, f1) {
    // silah ya da alan etkisi güveleri de biçer
    if (d.orak.length && !v.gizli) { const i = a.kare.findIndex((k) => f1 > k - 1.6 && f0 < k + 1.6); if (i >= 0) for (const g of guveler(d)) { const u = uzaklik(v, g), r = ayar(d.boss).uzak.yaricap; if (a.alan ? a.alan < 9 && u < a.alan : a.menzil ? hareket[v.id][v.anim].silah ? silahlar(v, f1).some(([p, q, k]) => degiyor(p, q, [guveKure(g, r)], k + (a.pay || 0))) : konide(v, v.yaw, g, a.menzil, 70, r) : false) guveOldur(d, g, v.no); } }
    if (!bossVar(d) || !hareket[v.id][v.anim].silah || !a.menzil || v.gizli) return; let K = null;
    for (let i = 0; i < a.kare.length; i++) {
      if (v.degdi & 1 << i || a.yakala && i < a.kare.length - 1) continue; const [p0, p1] = a.pencere?.[i] || [a.kare[i] - 1.3, a.kare[i] + 1.2], s = Math.max(f0, p0), e = Math.min(f1, p1); if (e <= s) continue; K ||= vucut(d);
      for (let f = s; f <= e && !(v.degdi & 1 << i); f += .08) for (const [p, q, r] of silahlar(v, f)) { const n = degiyor(p, q, K, r + (a.pay || 0) + yukOran(v) * A.yukleme.pay); if (n) { v.degdi |= 1 << i; yakinVur(d, v, a, i === a.kare.length - 1, n); break; } }
    }
  }
  function yakinVur(d, v, a, son, nokta) {
    const b = d.boss, Y = A.yukleme, q = yukOran(v), tam = q >= 1, kusursuz = tam && v.yuk <= Y.sure + Y.kusursuz, buyuk = tam || !duzMu(v.anim) || v.anim === "attack3", kirici = v.kirici > 0 && duzMu(v.anim); if (kirici) v.kirici = 0;
    bossaVur(d, v, (son && a.sonHasar || a.hasar) * (1 + (Y.hasar - 1) * q) * (kusursuz ? Y.odul : 1), { buyuk: son && buyuk, denge: (a.denge || 1) * (1 + (Y.denge / Y.hasar - 1) * q) * (kirici ? ayar(v).kirici.kat : 1), nokta, kusursuz, kirici }); if (a.yanma) yak(d, v, a.yanma);
    if (a.it) { const q = bossYonu(d, v); b.itme = [Math.cos(q) * a.it, Math.sin(q) * a.it]; olay(d, "bossItildi", { no: v.no }); if (b.durum === "av") { b.durum = "serbest"; b.av = null; b.hedef = v.no; b.hedefT = 5; b.bekleT = .5; olay(d, "avBozuldu", { no: v.no }); } }
  }

  // Yükleme oranı: 0 kısa basış, 1 tam dolu (yalnız düz vuruşta)
  const yukOran = (v) => duzMu(v.anim) ? kis((v.yuk - A.yukleme.esik) / (A.yukleme.sure - A.yukleme.esik), 0, 1) : 0;

  const zor = (d) => A.zorluk[d.zorluk];
  // ---- kurulum. roller: ilki odayı kuran oyuncu; insan: baştan kaç kişi gerçek oyuncu
  function kur({ roller, boss, arena, tohum = 1, insan = 1, iceride = false, zorluk = "normal", bossOyuncu = false }) { // bossOyuncu: boss'u bir insan yönetir // iceride: kapı kırılmış, herkes arenanın eşiğinde (tekrar deneme)
    const d = { tohum: tohum >>> 0, zaman: 0, savas: false, sonuc: null, sonucT: 0, sayac: 0, mermi: [], orak: [], bolge: [], yarik: [], alan: [], kubbe: [], olay: [], kapi: { can: A.kapi.can, acik: false, t: 0 }, arena, zorluk };
    const varlik = (id, tip, no) => { const v = { no, id, tip, x: 0, y: 0, z: 0, yaw: 0, anim: "idle", kare: 0, durum: "serbest", sure: 0, vurulan: 0 }; v.can = v.canMax = ayar(v).can; return v; };
    d.kisiler = roller.map((id, no) => ({ ...varlik(id, "rol", no), insan: no < insan, bot: no >= insan, bekle: { skill: 0, ulti: 6 }, kalkan: 0, kalkanNo: no, dokunulmaz: 0, dusN: 0, yerdeT: 7, koruma: 0, korumaH: 0, turKoruma: {}, isinZ: -9, kacisB: 0, zar: rastgele(d), bt: 0, kacBot: 0, tehlikeB: 0, komboNo: 0, komboT: 0, gizli: false, yakaladi: false, degdi: 0, takip: false, nisan: null, isabetN: 0, yuk: 0, yuklu: false, kirici: 0, onden: 0, vurKat: 1, nefes: A.sonNefes.kez, zip: null, ...Y.yeniKisi(), uzakT: 0, tehdit: 0, avZ: -99, alis: { say: {}, acik: "", t: 0, arka: 0 }, itme: [0, 0], x: -24.6 + [0, .5, .5, 2.1][no % 4] - (no > 3 ? 1.6 : 0), y: [0, 1.5, -1.6, .9][no % 4] * (no > 3 ? -1 : 1) }));
    d.boss = { ...varlik(boss, "boss", -1), x: yer[arena].alan.mx + (yer[arena].alan.r > 30 ? -4 : 5.5), yaw: Math.PI, denge: 0, ofke: false, hedef: -1, hedefT: 0, ultiT: 14, bekleT: 1.2, yagan: 0, saldiriNo: 0, yanma: { sure: 0, hasar: 0, t: 0, no: 0 }, itme: [0, 0], faz: 1, sira: [], hamle: "", yorgun: 0, gizli: false, bulut: null, vurdu: 0, uyari: false, tehlike: 9, hx: 0, hy: 0, yonu: 1, yonuT: 0, isinT: 0, gecen: 0, durak: 0, cokuk: false, dengeKat: 1, sik: 1, hasarKat: 1, korumaT: 0, baski: 0, kacis: [], kay: null, karsi: "", avT: 8, av: null, baskiZ: -99, ortaZ: -99, ...Y.yeniBoss(), oyuncu: bossOyuncu, bekle: bossOyuncu ? { ...A.bossOyuncu.ilk } : {} };
    { const B = ayar(d.boss), n = Math.min(B.takim?.can.length ?? 8, roller.length) - 1; const T = H.takimDenge(A, roller, insan); d.denge = { can: T.can, hasar: T.hasar, bot: T.bot }; d.kisiler.forEach((k, i) => { k.vurKat = T.vur[i]; }); d.boss.can = d.boss.canMax = B.can * (B.takim ? B.takim.can[n] : .45 + .1833 * roller.length) * T.can * zor(d).can * (bossOyuncu ? A.bossOyuncu.can : 1); d.boss.dengeKat = (B.takim ? B.takim.denge[n] : 1) * T.can; d.boss.sik = B.takim ? B.takim.sik[n] : 1; d.boss.hasarKat = (B.takim?.hasar?.[n] ?? 1) * T.hasar; } if (iceride) { d.kapi.acik = true; d.kapi.can = 0; d.kapi.t = 9; d.kisiler.forEach((k, i) => { k.x = Math.max(-12.5, yer[arena].alan.mx - 19) - (i ? .9 : 0); k.y = [0, -2, 2, 3.4][i % 4] * (i > 3 ? -1.4 : 1); k.x -= i > 3 ? 1.2 : 0; }); } hatirla(d); return d;
  }
  // Önceki adımın yeri: ekran iki adımın arasını yumuşatmak için kullanır
  function hatirla(d) { for (const v of [...d.kisiler, d.boss]) v.on = [v.x, v.y, v.yaw, v.kare, v.anim, v.z]; for (const m of d.mermi) m.on = [m.x, m.y, m.z]; for (const m of d.orak) m.on = [m.x, m.y, m.yon, m.z || 0]; }
  const olay = (d, ad, bilgi = {}) => d.olay.push({ ad, ...bilgi });
  const yasayan = (d) => d.kisiler.filter((k) => k.durum !== "yatik"), bossVar = (d) => d.savas && d.boss.can > 0;
  const duzMu = (ad) => ad.startsWith("attack");
  const bossYonu = (d, v) => Math.atan2(d.boss.y - v.y, d.boss.x - v.x);

  // ---- can, denge, kapı
  function kapiyaVur(d, h) { const k = d.kapi; if (k.acik) return; k.can -= h; olay(d, "kapiVuruldu"); if (k.can <= 0) { k.acik = true; k.t = 0; olay(d, "kapiKirildi"); } }
  // Boss tekrara alışır: oyuncu aynı saldırıyı üst üste yaparsa hasarı biraz düşer; hep arkadan vurana kanat şokuyla karşılık verir
  function alis(d, v, tur, ne = "") {
    const Z = zor(d).alis, b = d.boss, Q = v.alis; if (!Z) return false; const U = A.alisma, duz = ne ? ne === "duz" : duzMu(v.anim) && !tur, ilk = v.isabetN === 0;
    const aci = Math.abs(aciFark(b.yaw, Math.atan2(v.y - b.y, v.x - b.x))), arkada = aci > 2, ad = ne && ne !== "duz" ? ne : ne ? "duz" : tur && tur !== "yarik" ? "ulti" : duz ? yukOran(v) >= 1 ? "yuklu" : "duz" : v.anim;
    if (ilk) {
      if (d.zaman - Q.t > U.unut) { Q.say = {}; Q.arka = 0; } Q.t = d.zaman; const pay = ad === "duz" ? (ayar(v).kombo ? U.duz : U.tek) * (ayar(v).alisPay || 1) : 1;
      for (const k in Q.say) if (k !== ad && (Q.say[k] -= U.azal * pay) <= 0) delete Q.say[k]; Q.say[ad] = Math.min(Z.esik + .2, (Q.say[ad] || 0) + pay);
      if (Q.acik && (Q.say[Q.acik] || 0) < Z.esik - U.gec) { delete Q.say[Q.acik]; Q.acik = ""; olay(d, "alismaGecti", { no: v.no }); }
      if (Q.say[ad] >= Z.esik && Q.acik !== ad) { Q.acik = ad; olay(d, "alisti", { no: v.no, ne: ad }); }
      Q.arka = arkada ? Q.arka + pay : Math.max(0, Q.arka - U.azal); if (Q.arka >= U.arka && ayar(b).hamle?.kanat && uzaklik(v, b) < 5) { Q.arka = 0; b.karsi = "kanat"; olay(d, "arkayiGordu", { no: v.no }); }
    }
    return ad === Q.acik;
  }
  const tikMi = (t) => t === "yanma" || t === "tik"; // süren küçük hasar: alışma, denge ve isabet sayılmaz
  // ek: { buyuk, denge (kat), tur: "yanma" | "kesik" | "yarik" }
  function bossaVur(d, v, h, { buyuk = false, denge = 1, tur = "", nokta = null, kusursuz = false, kirici = false, goz = false, ne = "" } = {}) {
    const b = d.boss, B = ayar(b); if (!bossVar(d) || b.gizli || d.sonuc) return; /* sonuç belliyken hasar yok: yenilgi zafere dönmez */ const ser = b.durum === "sersem"; const arkadan = !tur && ayar(v).arkadan > 1 && Math.abs(aciFark(b.yaw, Math.atan2(v.y - b.y, v.x - b.x))) > 1.9;
    h *= (.85 + rastgele(d) * .3) * v.vurKat * Y.kat(v, ne ? ne === "duz" : !tur && duzMu(v.anim)); if (ser) h *= 1.6; if (arkadan) h *= ayar(v).arkadan; if (B.faz) h *= B.faz.alinan[b.faz - 1]; if (b.durum === "yerde") { h *= B.yerde.hasar; denge *= B.yerde.denge; }
    const alisik = !b.oyuncu && !tikMi(tur) && !ser && b.durum !== "yerde" && alis(d, v, tur, ne); if (alisik) h *= 1 - zor(d).alis.direnc;
    b.can = Math.max(0, b.can - h); b.baski += h / b.canMax; v.tehdit += h; if (!tikMi(tur)) { v.isabetN++; Y.vurdu(d, v, ne || (!tur && duzMu(v.anim) ? "duz" : "")); } if (!ser && !tikMi(tur) && b.korumaT <= 0) b.denge += h * denge / (B.denge * b.dengeKat); olay(d, "bossaVuruldu", { no: v.no, h, buyuk: !!buyuk, ser, arkadan, tur, nokta, kusursuz, kirici, alisik, goz, ne });
    if (b.can <= 0) { d.sonuc = "zafer"; d.sonucT = 0; b.durum = "oldu"; b.anim = B.hamle ? "yerde" : "darbe"; b.kare = 0; d.orak = []; d.bolge = []; d.alan = []; d.mermi = []; olay(d, "zafer"); }
    else if (b.denge >= 1 && !ser) { b.durum = "sersem"; b.tutuk = 0; b.sure = b.sureTam = B.sersem?.sure || 3.2; if (B.sersem) { b.dengeKat *= B.sersem.art; b.korumaT = b.sure + B.sersem.koruma; } b.anim = B.hamle ? "yerde" : "darbe"; b.kare = 0; b.denge = 0; b.sira = []; b.cokuk = false; b.yorgun = 0; b.tehlike = 9; olay(d, "sersem"); }
  }
  // nereden: hasarın geldiği yer; tank kayarken önden geleni kalkanla karşılar. hamle: vuranın adı (özet ekranı için)
  function canAl(d, v, h, nereden = null, hamle = "") {
    if (v.durum === "yatik" || v.dokunulmaz > 0 || d.sonuc) return false; if (v.koruma > 0 && h * zor(d).hasar * d.boss.hasarKat <= v.korumaH * A.koruma.agir || v.turKoruma[hamle] > d.zaman) return false; if (Y.savun(d, v)) return false; const kalkanla = v.onden > 0 && nereden && Math.abs(aciFark(v.yaw, Math.atan2(nereden.y - v.y, nereden.x - v.x))) < 1.25; h *= zor(d).hasar * d.boss.hasarKat; if (kalkanla) { olay(d, "kalkanTuttu", { no: v.no, h: h * (1 - ayar(v).onden.kat) }); h *= ayar(v).onden.kat; } if (v.kalkan > 0) { olay(d, "kubbeTuttu", { no: v.kalkanNo, h: h * .7 }); h *= .3; } v.can -= h; olay(d, "canGitti", { no: v.no, h, hamle, x: nereden?.x, y: nereden?.y });
    v.koruma = A.koruma.sure; v.korumaH = h; if (A.koruma.tur[hamle]) v.turKoruma[hamle] = d.zaman + A.koruma.tur[hamle];
    if (v.can <= 0 && d.kisiler.length === 1 && v.nefes > 0) { const N = A.sonNefes; v.nefes--; v.can = v.canMax * N.can; v.dokunulmaz = N.sure; v.durum = "darbe"; v.sure = .5; v.anim = "darbe"; v.kare = 0; d.orak = []; d.bolge = []; const q = Math.atan2(v.y - d.boss.y, v.x - d.boss.x); v.itme = [Math.cos(q) * N.itme, Math.sin(q) * N.itme]; olay(d, "sonNefes", { no: v.no }); } // tek başına oynayan bir kez ayağa kalkar
    else if (v.can <= 0) { v.can = 0; v.durum = "yatik"; v.sure = v.yerdeT = A.oyuncu.kalkma[Math.min(v.dusN++, A.oyuncu.kalkma.length - 1)]; v.anim = "darbe"; v.kare = 0; olay(d, "dustu", { no: v.no }); if (!yasayan(d).length) { d.sonuc = "yenilgi"; d.sonucT = 0; olay(d, "yenilgi"); } }
    else if (v.kalkan <= 0 && !kalkanla && !(v.durum === "saldiri" && v.anim === "ulti")) { v.durum = "darbe"; v.sure = A.koruma.kilit; v.anim = "darbe"; v.kare = 0; }
    return true;
  }
  function iyilestir(d, v, h, kim) { if (v.durum === "yatik") return; const e = v.can; v.can = Math.min(v.canMax, v.can + h); if (v.can > e) olay(d, "iyilesti", { no: v.no, h: v.can - e, kim }); }

  // ---- rol: komut { x, y, kos, attack, skill, ulti, kacis, basili (düz vuruş tuşu hâlâ basılı mı), nisan: [x, y, z] (nişangâhın gösterdiği yer), kilit (boss'a kilitli mi) }
  function saldir(d, v, ad, k) {
    const K = ayar(v).kombo; if (ad === "attack" && K) { const i = v.komboT > 0 ? v.komboNo : 0; ad = K[i]; v.komboNo = (i + 1) % K.length; v.komboT = v.komboNo ? .7 : 0; } else v.komboT = 0; // kombo: 1, 2, 3 ve yeniden 1; ara verilirse baştan
    v.durum = "saldiri"; v.yakaladi = false; v.anim = ad; v.kare = 0; v.vurulan = 0; v.isabetN = 0; v.yuk = 0; v.yuklu = false; if (v.bekle[ad] !== undefined) v.bekle[ad] = ayar(v)[ad].bekleme;
    hedefle(d, v, ad, k); olay(d, "saldirdi", { no: v.no, saldiri: ad });
  }
  function hedefle(d, v, ad, k) {
    // Yetenek nişangâhın gösterdiği yere gider. Düz vuruş, boss'a kilitliyken ya da nişangâh ona yakınken boss'u takip eder.
    const b = d.boss, yon = k.nisan ? Math.atan2(k.nisan[1] - v.y, k.nisan[0] - v.x) : v.yaw, u = uzaklik(v, b), by = bossYonu(d, v); v.degdi = 0; v.nisan = k.nisan || null;
    v.takip = bossVar(d) && !b.gizli && (v.bot || duzMu(ad) && (!!k.kilit || u < 6.5 && Math.abs(aciFark(yon, by)) < A.nisan.yardim * Math.PI / 180 + Math.asin(Math.min(1, ayar(b).yaricap / (u || 1)))));
    v.yaw = v.takip ? by : d.kapi.acik ? yon : 0;
  }
  function isabet(d, v, a, son) {
    const b = d.boss, buyuk = !duzMu(v.anim) || v.anim === "attack3", ek = { buyuk: son && buyuk, denge: a.denge }, menzil = a.menzil || a.alan || 12;
    if (a.sifa && !a.tip) { const kalkan = []; for (const k of d.kisiler) if (uzaklik(v, k) < 12) { if (a.kaldir && k.durum === "yatik") { k.durum = "serbest"; k.can = k.canMax * .5; kalkan.push(k.no); } iyilestir(d, k, a.sifa, v.no); } olay(d, "sifaPatladi", { no: v.no, x: v.x, y: v.y, r: 12, kalkan }); if (!a.hasar) return; }
    if (a.kubbe) { d.kubbe.push({ no: v.no, ...a.kubbe }); olay(d, "kubbeAcildi", { no: v.no }); }
    const mermi = (m) => { m = { no: d.sayac++, kim: v.no, x: v.x, y: v.y, z: 1.35 + v.z, omur: 0, buyuk, ...m }; m.on = [m.x, m.y, m.z]; d.mermi.push(m); };
    if (a.tip && Y.isabet(d, v, a)) return;
    if (!d.kapi.acik && v.x > KAPI - menzil - 1.5) { if (a.uzak) mermi({ x: v.x + .8, hiz: [A.nisan.okHiz, 0, 0], h: 30, buyuk: false, menzil: a.uzak }); else kapiyaVur(d, buyuk ? 45 : 30); return; }
    if (a.yarik) { d.yarik.push({ x: v.x, y: v.y, yaw: v.yaw, yol: .5, vurdu: false, kim: v.no, ...a.yarik }); olay(d, "yarikAcildi", { no: v.no, tip: a.yarik.tip }); if (a.yarik.tip) return; }
    if (a.yakala && !son) { if (bossVar(d) && v.yakaladi) bossaVur(d, v, a.hasar, { tur: "kesik" }); return; }
    if (a.zipkin) { const T = v.nisan || [v.x + Math.cos(v.yaw) * a.uzak, v.y + Math.sin(v.yaw) * a.uzak, 1], x = v.x + Math.cos(v.yaw) * .9, y = v.y + Math.sin(v.yaw) * .9, z = 1.2 + v.z, u = Math.max(.5, Math.hypot(T[0] - x, T[1] - y, T[2] - z)); mermi({ x, y, z, hiz: [0, 1, 2].map((i) => (T[i] - [x, y, z][i]) / u * a.zipkin.hiz), h: a.hasar, menzil: a.uzak * A.nisan.okHiz / a.zipkin.hiz, tur: "zipkin", buyuk: true }); olay(d, "mermiAtildi", { no: v.no, tur: "zipkin" }); return; }
    if (a.ok) return okAt(d, v, a, mermi);
    if (a.uzak) { // ok ya da küre düz gider, kendiliğinden dönmez
      const x = v.x + Math.cos(v.yaw) * .9, y = v.y + Math.sin(v.yaw) * .9, z = 1.35 + v.z, R = () => (rastgele(d) - .5) * .7, yakinGuve = v.bot && guveler(d).filter((g) => uzaklik(g, v) < 8).sort((p, q) => uzaklik(p, v) - uzaklik(q, v))[0], T = yakinGuve ? [yakinGuve.x, yakinGuve.y, 1.25 + (yakinGuve.z || 0)] : v.bot || !v.nisan ? bossVar(d) ? [b.x + R(), b.y + R(), 2.2 * ayar(b).olcek + R()] : [x + Math.cos(v.yaw) * 20, y + Math.sin(v.yaw) * 20, z] : v.nisan;
      const ayrik = buyuk ? (v.vurulan - 1 - (a.kare.length - 1) / 2) * .05 : 0, q = Math.atan2(T[1] - y, T[0] - x) + ayrik, yer_ = Math.max(1, Math.hypot(T[0] - x, T[1] - y)), e = Math.atan2(T[2] - z, yer_), h = A.nisan.okHiz;
      mermi({ x, y, z, hiz: [Math.cos(q) * Math.cos(e) * h, Math.sin(q) * Math.cos(e) * h, Math.sin(e) * h], h: a.hasar, menzil: a.uzak }); olay(d, "mermiAtildi", { no: v.no });
    }
    else if (a.alan) { if (bossVar(d) && uzaklik(v, b) < a.alan) bossaVur(d, v, a.hasar, ek); }
    else if (!hareket[v.id][v.anim].silah && bossVar(d) && konide(v, v.yaw, b, a.menzil, 80, ayar(b).yaricap)) { const g = Math.atan2(v.y - b.y, v.x - b.x), r = ayar(b).yaricap; yakinVur(d, v, a, son, [b.x + Math.cos(g) * r, b.y + Math.sin(g) * r, 1.9 * ayar(b).olcek]); } // silah verisi olmayan roller
  }
  // Nişancının oku: düz vuruşta 1, 2, 3 ok yelpaze gibi açılır; yüklenmişse tek, hızlı ve ağır ok çıkar, kanat gözüne gelirse çok vurur
  function okAt(d, v, a, mermi) {
    const b = d.boss, P = ayar(v), q = yukOran(v), G = P.gergin, tam = q >= 1, kusursuz = tam && v.yuk <= A.yukleme.sure + A.yukleme.kusursuz, n = q > 0 ? 1 : a.ok, x = v.x + Math.cos(v.yaw) * .9, y = v.y + Math.sin(v.yaw) * .9, z = 1.35 + v.z, R = () => (rastgele(d) - .5) * .6;
    let T = v.nisan; if (v.bot) { const guve = guveler(d).filter((g) => uzaklik(g, v) < 8).sort((p, q) => uzaklik(p, v) - uzaklik(q, v))[0], goz = q > .5 ? gozler(d) : []; T = guve && q === 0 ? [guve.x, guve.y, 1.25 + (guve.z || 0)] : goz.length ? goz[Math.floor(rastgele(d) * goz.length)].slice(0, 3) : bossVar(d) ? [b.x + R(), b.y + R(), 2.2 * ayar(b).olcek + R()] : null; } T ||= [x + Math.cos(v.yaw) * 20, y + Math.sin(v.yaw) * 20, z];
    const yon = Math.atan2(T[1] - y, T[0] - x), e = Math.atan2(T[2] - z, Math.max(1, Math.hypot(T[0] - x, T[1] - y))), h = A.nisan.okHiz * (1 + (G.hiz - 1) * q);
    for (let i = 0; i < n; i++) { const s = yon + (i - (n - 1) / 2) * A.nisan.yelpaze; mermi({ x, y, z, hiz: [Math.cos(s) * Math.cos(e) * h, Math.sin(s) * Math.cos(e) * h, Math.sin(e) * h], h: q > 0 ? (a.hasar + (G.hasar - a.hasar) * q) * (kusursuz ? A.yukleme.odul : 1) : a.hasar, menzil: a.uzak, buyuk: tam, yuk: q, kusursuz, denge: 1 + q, goz: q > 0 ? 1 + (G.goz - 1) * q : 0, tur: "ok" }); } olay(d, "mermiAtildi", { no: v.no, tur: "ok", yuk: q });
  }
  // Zıpkın saplandı: oyuncu E'ye yeniden basınca kendini oraya çeker. Boss'a saplandıysa onunla birlikte gezer
  function saplan(d, m, x, y, z, boss) { const v = d.kisiler[m.kim], Z = ayar(v).skill.zipkin, b = d.boss; if (v.durum === "yatik") return; v.zip = { x, y, z: Math.max(z, yerZ(d, x, y)), t: Z.sure, boss, ox: x - b.x, oy: y - b.y }; olay(d, "zipkinSaplandi", { no: v.no, x, y, z: v.zip.z, boss }); }
  function cekilBasla(d, v) { const P = ayar(v); v.durum = "cekil"; v.sure = .9; v.anim = "cekil"; v.kare = 0; v.yuk = 0; v.dokunulmaz = Math.max(v.dokunulmaz, .25); v.z0 = v.z; v.u0 = Math.max(.1, uzaklik(v, v.zip)); olay(d, "cekildi", { no: v.no, x: v.zip.x, y: v.zip.y }); }
  function yak(d, v, y) { const b = d.boss; if (b.yanma.sure <= 0) { olay(d, "bossYandi"); b.yanma.t = .5; } b.yanma = { ...b.yanma, sure: y.sure, hasar: y.hasar, no: v.no }; }
  // Suikastçının kaybolması: gizliyken hasar almaz; E boss'un arkasında, Q boss'un yanında ortaya çıkar
  function gizlen(d, v, a, f0, f1) {
    const b = d.boss, [g0, g1] = a.gizli, m = ayar(d.boss).yaricap + ayar(v).yaricap + .5, tasi = (q) => { const eski = [v.x, v.y]; v.x = b.x + Math.cos(q) * m; v.y = b.y + Math.sin(q) * m; v.yaw = bossYonu(d, v); olay(d, "isinlandi", { no: v.no, x: eski[0], y: eski[1] }); };
    if (f0 < g0 && f1 >= g0) { v.yakaladi = bossVar(d) && !b.gizli && uzaklik(v, b) < (a.yakala || a.isinlan) && (a.yakala || v.bot || Math.abs(aciFark(v.yaw, bossYonu(d, v))) < .5); olay(d, "kayboldu", { no: v.no }); }
    v.gizli = f1 >= g0 && f1 < g1; if (v.gizli) v.dokunulmaz = Math.max(v.dokunulmaz, .25);
    if (f0 < g1 && f1 >= g1) { if (v.yakaladi && bossVar(d)) tasi(a.isinlan ? b.yaw + Math.PI : Math.atan2(v.y - b.y, v.x - b.x)); else if (a.isinlan) { const eski = [v.x, v.y]; v.x += Math.cos(v.yaw) * 4; v.y += Math.sin(v.yaw) * 4; olay(d, "isinlandi", { no: v.no, x: eski[0], y: eski[1] }); } }
  }
  const yukleniyor = (v, P, k, dt) => !!P.yukKare && duzMu(v.anim) && !v.yuklu && !!k.basili && v.yuk < A.yukleme.enCok && v.vurulan === 0 && (v.yuk > 0 || v.kare + dt * fps(v) >= P.yukKare[P.kombo.indexOf(v.anim)]);
  function kisiAdim(d, v, k, dt) {
    const P = ayar(v), b = d.boss; let vx = 0, vy = 0;
    for (const ad in v.bekle) v.bekle[ad] = Math.max(0, v.bekle[ad] - dt); for (const ad of ["kalkan", "dokunulmaz", "koruma", "kacisB", "kirici", "onden"]) v[ad] = Math.max(0, v[ad] - dt); if (v.durum !== "saldiri") { v.komboT = Math.max(0, v.komboT - dt); v.gizli = false; }
    if (v.durum === "yatik") { v.akis = v.ritim = v.karsi = v.hizT = 0; v.sure -= dt; v.kare = 3; if (v.sure <= 0 && !d.sonuc) { v.durum = "serbest"; v.can = v.canMax * .5; v.dokunulmaz = 1.5; } return; }
    Y.kisi(d, v, k, dt);
    if (v.zip) { const Z = v.zip; Z.t -= dt; if (Z.boss) { if (b.gizli || !bossVar(d)) Z.t = 0; Z.x = b.x + Z.ox; Z.y = b.y + Z.oy; } if (Z.t <= 0 && v.durum !== "cekil" || v.durum === "darbe" || v.durum === "kacis") v.zip = null; else if (k.skill && (v.durum === "serbest" || v.durum === "saldiri" && (duzMu(v.anim) || v.vurulan > 0))) cekilBasla(d, v); }
    if (v.durum === "darbe") { v.sure -= dt; v.kare += dt * 12; if (v.sure <= 0) v.durum = "serbest"; }
    if (k.kacis && v.kacisB <= 0 && v.durum !== "darbe" && v.durum !== "kacis" && !(v.durum === "saldiri" && v.anim === "ulti")) {
      v.durum = "kacis"; v.sure = P.kacisSure; v.dokunulmaz = P.dokunulmaz; v.kacisB = P.kacisSure + P.kacisBekleme; v.gizli = false; v.yuk = 0; 
      const donuk = ["kayma", "sicrama", "dumanli"].includes(P.kacisTur), bos = !(k.x || k.y), geri = donuk || k.kilit, bak = k.nisan ? Math.atan2(k.nisan[1] - v.y, k.nisan[0] - v.x) : v.yaw; v.kacisYon = bos ? (donuk ? bak : v.yaw) + (geri ? Math.PI : 0) : Math.atan2(k.y, k.x);
      v.yaw = donuk ? v.bot && bossVar(d) ? bossYonu(d, v) : bak : v.kacisYon; if (P.kirici) v.kirici = P.kacisSure + P.kirici.sure; if (P.onden) v.onden = P.onden.sure; v.karsida = bossVar(d) && uzaklik(v, b) < 5 && Math.abs(aciFark(bossYonu(d, v), v.kacisYon)) < .6; v.anim = "kacis"; v.kare = 0; Y.kacis(d, v); olay(d, "kacti", { no: v.no, tur: P.kacisTur || "takla" });
    }
    if (v.durum === "kacis") { v.sure -= dt; const p = 1 - v.sure / P.kacisSure, h = P.kacisHiz * (1 - p * .55); v.kare = p * 7.4; vx = Math.cos(v.kacisYon) * h; vy = Math.sin(v.kacisYon) * h; if (v.sure <= 0) { v.durum = "serbest"; if (P.kacisTur === "sis" && bossVar(d) && uzaklik(v, b) < 5 && Math.abs(aciFark(bossYonu(d, v), v.kacisYon)) > 2 && v.karsida) olay(d, "icindenGecti", { no: v.no }); } }
    else if (v.durum === "cekil") {
      const Z = v.zip, u = Z ? uzaklik(v, Z) : 0, dur = Z?.boss ? .9 : .5, h = P.skill.zipkin.cekis; v.sure -= dt; v.kare += dt * 12;
      if (!Z || v.sure <= 0 || u <= dur + h * dt) { v.durum = "serbest"; v.zip = null; v.dusme = 0; } else { v.yaw = Math.atan2(Z.y - v.y, Z.x - v.x); vx = Math.cos(v.yaw) * h; vy = Math.sin(v.yaw) * h; }
    }
    else if (v.durum === "saldiri" && yukleniyor(v, P, k, dt)) {
      // silah kalkık bekler: nişangâha döner, yavaş yürür; kaçış iptal eder
      const g = Math.hypot(k.x, k.y) || 1, Y = A.yukleme, o = v.yuk; v.kare = P.yukKare[P.kombo.indexOf(v.anim)]; v.yuk += dt; if (o < Y.sure && v.yuk >= Y.sure) olay(d, "yukDoldu", { no: v.no });
      hedefle(d, v, "attack", k); vx = k.x / g * Y.hiz; vy = k.y / g * Y.hiz;
    }
    else if (v.durum === "saldiri") {
      if (v.yuk > 0 && !v.yuklu) { v.yuklu = true; if (yukOran(v) > 0) olay(d, "yukBirakildi", { no: v.no, oran: yukOran(v), kusursuz: v.yuk >= A.yukleme.sure && v.yuk <= A.yukleme.sure + A.yukleme.kusursuz }); }
      if (k.nisan) v.nisan = k.nisan; if (P.atarkenHiz && duzMu(v.anim)) { const g = Math.hypot(k.x, k.y); if (g > .1) { vx = k.x / g * P.atarkenHiz; vy = k.y / g * P.atarkenHiz; } if (!v.vurulan && k.nisan) v.yaw = donustur(v.yaw, Math.atan2(k.nisan[1] - v.y, k.nisan[0] - v.x), dt * 12); }
      // ağır silah: yavaş kalkar, hızlı iner, değdikten sonra kısa süre asılı kalır
      const duzHiz = duzMu(v.anim) ? A.oyuncu.duzTempo : 1, a = P[v.anim], f0 = v.kare, sonraki = a.kare[v.vurulan], onceki = a.kare[v.vurulan - 1], hiz = duzMu(v.anim) && P.tempo ? P.tempo : !P.agir || !duzMu(v.anim) ? 1 : onceki !== undefined && f0 - onceki < 1 ? .6 : sonraki === undefined ? 1 : sonraki - f0 > 1.5 ? P.agir : 1.25, f1 = f0 + dt * fps(v) * hiz * duzHiz * Y.tempo(v), dx = kok(v, f1) - kok(v, f0), n = kareSayi(v); v.kare = f1; if (!vx && !vy) { vx = Math.cos(v.yaw) * dx / dt; vy = Math.sin(v.yaw) * dx / dt; }
      if (a.atil) { const [s, e, yol] = a.atil, pay = (Math.min(f1, e) - Math.max(f0, s)) / (e - s); if (pay > 0) { vx += Math.cos(v.yaw) * yol * pay / dt; vy += Math.sin(v.yaw) * yol * pay / dt; } }
      if (a.gizli) gizlen(d, v, a, f0, f1);
      if (bossVar(d) && !b.gizli && a.atil && uzaklik(v, b) < ayar(b).yaricap + P.yaricap + .03 && Math.abs(aciFark(v.yaw, bossYonu(d, v))) < 1.2) vx = vy = 0; // hamle boss'a dayanınca durur, yanından kaymaz
      if (v.isabetN && !duzMu(v.anim) && bossVar(d) && !b.gizli && a.menzil) v.yaw = donustur(v.yaw, bossYonu(d, v), dt * 6); // ilk darbe değdiyse sonrakiler de boss'a iner
      if (v.takip && bossVar(d) && a.menzil && !v.gizli && f1 < a.kare[0]) { const u = uzaklik(v, b) - ayar(b).yaricap - (P.yanas ?? 1.2); v.yaw = donustur(v.yaw, bossYonu(d, v), dt * 7); if (u > 0 && u < 4) { vx += Math.cos(v.yaw) * 5; vy += Math.sin(v.yaw) * 5; } }
      while (v.vurulan < a.kare.length && f1 >= a.kare[v.vurulan]) { v.vurulan++; isabet(d, v, a, v.vurulan === a.kare.length); }
      silahDegdi(d, v, a, f0, f1);
      const kes = a.iptal ?? (P.kombo ? Infinity : 2); if (f1 >= n - .6 || (k.attack && duzMu(v.anim) && f1 > a.kare.at(-1) + kes)) { if (bossVar(d) && !duzMu(v.anim) && a.hasar && !a.yarik && !a.tip && !v.isabetN) olay(d, "iskaladi", { no: v.no }); Y.bitti(d, v); v.durum = "serbest"; v.gizli = false; }
    }
    if (v.durum === "serbest") {
      for (const ad of ["ulti", "skill", "attack"]) if (k[ad] && !(v.bekle[ad] > 0)) { saldir(d, v, ad, k); break; }
      // Gövde nişangâhın gösterdiği yere bakar, yana yürürken de. Geri giderken ve koşarken gittiği yöne döner.
      const g = Math.hypot(k.x, k.y), bak = k.nisan ? Math.atan2(k.nisan[1] - v.y, k.nisan[0] - v.x) : null, anim = (ad) => { if (v.anim !== ad) { v.anim = ad; v.kare = 0; } };
      if (v.durum === "serbest" && g > .1) { const h = (k.kos ? P.kosuHiz : P.hiz) * (v.hizT > 0 ? 1.22 : 1); const yon = Math.atan2(k.y, k.x), fark = bak === null || k.kos ? 0 : aciFark(bak, yon), geri = Math.abs(fark) > 1.75; v.yaw = donustur(v.yaw, bak === null || k.kos || geri ? yon : bak + kis(fark, -.9, .9), dt * P.donus); vx = k.x / g * h; vy = k.y / g * h; anim("run"); v.kare += dt * 13 * h / 5.6; }
      else if (v.durum === "serbest") { anim("idle"); v.kare += dt * 8; if (bak !== null) v.yaw = donustur(v.yaw, bak, dt * P.donus); }
    }
    if (v.itme[0] || v.itme[1]) { vx += v.itme[0]; vy += v.itme[1]; const s = Math.exp(-dt * 6); v.itme = Math.hypot(...v.itme) < .3 ? [0, 0] : [v.itme[0] * s, v.itme[1] * s]; }
    v.x += vx * dt; v.y += vy * dt;
    if (bossVar(d) && !b.gizli && !(v.durum === "kacis" && (P.kacisTur === "sis" || P.kacisTur === "isinlan")) && v.durum !== "cekil") { const m = ayar(d.boss).yaricap + P.yaricap; if (uzaklik(v, b) < m) { const q = Math.atan2(v.y - b.y, v.x - b.x); v.x = b.x + Math.cos(q) * m; v.y = b.y + Math.sin(q) * m; } }
    [v.x, v.y] = sinirla(v.x, v.y, P.yaricap, yer[d.arena].engel, d.kapi.acik, d.savas, yer[d.arena].alan);
    // yükseklik: rampadan yürüyerek çıkılır, kenardan atlanıp inilir
    { const Y = yer[d.arena].yuksek; if (Y.length && v.durum === "cekil" && v.zip) { const p = kis(1 - uzaklik(v, v.zip) / v.u0, 0, 1); v.z = Math.max(zemin(v.x, v.y, Y), v.z0 + (Math.max(v.zip.boss ? 0 : v.zip.z, 0) - v.z0) * p + Math.sin(Math.PI * p) * .7); v.dusme = 0; } else if (Y.length) { [v.x, v.y] = yuksekItme(v.x, v.y, v.z, P.yaricap, Y); const g = zemin(v.x, v.y, Y); if (v.z > g + .4) { v.dusme = (v.dusme || 0) + 22 * dt; v.z = Math.max(g, v.z - v.dusme * dt); } else { v.z = g; v.dusme = 0; } } }
  }

  // ---- bot: oyuncuyla aynı komutu üretir, aynı kurallarla oynar
  function botKomut(d, v, dt) {
    const k = { x: 0, y: 0 }, P = ayar(v), b = d.boss, kapi = d.kapi, R = () => rastgele(d), i = v.no ? v.no - 1 : 2, yakinci = !!P.attack.menzil, lider = d.kisiler[0]; v.bt -= dt; if (d.sonuc) return k; let hx, hy;
    if (!d.savas && v === lider) { hx = kapi.acik ? -11 : KAPI - 1.6; hy = 0; if (!kapi.acik && v.x > KAPI - 3.2 && v.bt <= 0) { k.attack = true; v.bt = .7 + R() * .4; return k; } }
    else if (!d.savas) {
      const gir = kapi.acik && lider.x > KAPI + 1; hx = lider.x + (gir ? -1.6 - i * .5 : kapi.acik ? -1.5 : -.2); hy = kapi.acik && v.x < KAPI + 2 && v.x > KAPI - 4 ? 0 : lider.y * .3 + [1.7, -1.7, 0, 2.4][i % 4];
      if (!kapi.acik && lider.x > KAPI - 5 && kapi.can < A.kapi.can && v.bt <= 0) { k.attack = true; v.bt = .9 + R(); }
    } else {
      const c = Math.atan2(v.y - b.y, v.x - b.x), u = uzaklik(v, b), tehlike = (ayar(b).hamle ? b.tehlike < .4 && u < (b.anim === "orak" ? 0 : 6.5) || d.orak.some((o) => uzaklik(o, v) < 3.2 && Math.abs(aciFark(o.yon, Math.atan2(v.y - o.y, v.x - o.x))) < .5) : b.durum === "saldiri" && b.kare > 2 && b.kare < 7.5 && u < 6.5) || d.bolge.some((q) => q.o < .5 && uzaklik(q, v) < q.r + .5);
      if (tehlike && v.tehlikeB !== b.saldiriNo) { v.tehlikeB = b.saldiriNo; if (R() < .62) v.kacBot = .12 + R() * .25; }
      if (v.kacBot > 0) { v.kacBot -= dt; if (v.kacBot <= 0) { const a = c + (R() < .5 ? .9 : -.9); k.x = Math.cos(a); k.y = Math.sin(a); k.kacis = true; return k; } }
      const menzil = yakinci ? P.botMenzil || 4.8 : 16; if (P.skill.tip) { const q = Y.bot(d, v, u, c); if (q) return { x: 0, y: 0, ...q }; } if (P.skill.zipkin) { if (v.zip) { if (v.zip.t < P.skill.zipkin.sure - .1 - v.zar * .2) { k.skill = true; return k; } } else if (u < 5.5 && v.bekle.skill <= 0 && v.durum === "serbest" && !(v.kacBot > 0)) { const { alan } = yer[d.arena], s = v.zar > .5 ? .5 : -.5, q = Math.hypot(v.x - alan.mx, v.y) > alan.r * .6 ? Math.atan2(-v.y, alan.mx - v.x) + s : c + s; k.nisan = [v.x + Math.cos(q) * 12, v.y + Math.sin(q) * 12, .3]; k.skill = true; return k; } }
      if (v.durum === "saldiri" && P.kombo && duzMu(v.anim)) { k.basili = (b.durum === "sersem" || b.durum === "yerde") && b.sure > 1.2 && u < menzil && v.yuk < A.yukleme.sure + .05 + v.zar * .2; k.nisan = [b.x, b.y, 2]; k.attack = u < menzil && v.anim !== P.kombo.at(-1); v.bt = .25 + R() * .5; return k; } // başladığı komboyu bitirir
      k.nisan = [b.x, b.y, 2];
      const r = yakinci ? ayar(b).yaricap + (P.durus || 1.5) : 8 + v.zar * 2, a = c + (v.zar > .5 ? .5 : -.5) * (yakinci ? .5 : .35) * Math.sin(d.zaman * .4 + i) + d.kisiler.reduce((t, q) => { if (q === v || q.durum === "yatik" || uzaklik(q, v) > 4) return t; const f = aciFark(Math.atan2(q.y - b.y, q.x - b.x), c); return Math.abs(f) < .8 ? t + (f < 0 || !f && v.no < q.no ? -1 : 1) * (.8 - Math.abs(f)) * .8 : t; }, 0); hx = b.x + Math.cos(a) * r; hy = b.y + Math.sin(a) * r;
      if (v.bt <= 0 && u < (yakinci ? menzil : 15)) { v.bt = .5 + R() * 1.1; const uygun = v.id !== "sifaci" || d.kisiler.some((q) => q.can < q.canMax * .6); k[P.skill.tip ? "attack" : uygun && v.bekle.ulti <= 0 ? "ulti" : uygun && v.bekle.skill <= 0 && !P.skill.zipkin ? "skill" : "attack"] = true; return k; }
    }
    const dx = hx - v.x, dy = hy - v.y, u = Math.hypot(dx, dy);
    if (u > .7) { k.x = dx / u; k.y = dy / u; k.kos = u > 6; for (const q of d.kisiler) if (q !== v) { const e = uzaklik(v, q); if (e < 1.1 && e > .01) { k.x += (v.x - q.x) / e * .6; k.y += (v.y - q.y) / e * .6; } } }
    return k;
  }

  // ---- boss
  function bossHedefSec(d, L) { L = Y.gorunen(d, L); const R = () => rastgele(d), insan = L.filter((k) => k.insan), t = L.find((k) => k.id === "tank"), sec = (D) => D[Math.floor(R() * D.length)]; d.boss.hedefT = 4 + R() * 4; const b = d.boss, en = L.reduce((e, k) => uzaklik(b, k) > uzaklik(b, e) ? k : e, L[0]); b.hedef = (R() < .3 ? en : t && R() < .35 ? t : insan.length && R() < .6 ? sec(insan) : sec(L)).no; }
  // Boss duvara yanaşmaz, siper sütunlarının yanından kayar
  function bossSinir(d, b) { const { alan, siper } = yer[d.arena]; for (const [x, y, r] of siper) { const m = r + .9, u = Math.hypot(b.x - x, b.y - y) || 1; if (u < m) { const q = Math.atan2(b.y - y, b.x - x) + .04; b.x = x + Math.cos(q) * m; b.y = y + Math.sin(q) * m; } } [b.x, b.y] = yuksekItme(b.x, b.y, 0, 1, yer[d.arena].yuksek, .25); const r = Math.hypot(b.x - alan.mx, b.y), m = alan.r - ayar(b).kenar; if (r > m) { b.x = alan.mx + (b.x - alan.mx) * m / r; b.y *= m / r; } }
  // ---- kaçma: tuşa tepki değil, saldırı aralarında görünür bir yer değiştirme. Ultiden kaçmaz; her kaçış yorar ve ardından durur
  function kacBasla(d, b, B, L) {
    const Z = zor(d).kac, K = A.kacma; if (!Z || b.gizli || b.durum !== "serbest" || b.baski < K.baski) return false; b.kacis = b.kacis.filter((t) => d.zaman - t < K.pencere); if (b.kacis.length >= Z.enCok || b.kacis.length && d.zaman - b.kacis.at(-1) < 5) return false;
    if (!L.some((k) => uzaklik(b, k) < K.yakin) || L.some((k) => k.durum === "saldiri" && k.anim === "ulti")) return false;
    const { alan, siper } = yer[d.arena]; let en = null; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + rastgele(d) * .4, x = b.x + Math.cos(a) * K.yol, y = b.y + Math.sin(a) * K.yol, u = alan.r - ayar(b).kenar - Math.hypot(x - alan.mx, y); if (u < 0 || siper.some(([p, q, r]) => Math.hypot(x - p, y - q) < r + 1.6) || yer[d.arena].yuksek.some((t) => Math.hypot(x - t.x, y - t.y) < t.r + 1.5)) continue; const puan = Math.min(...L.map((k) => Math.hypot(k.x - x, k.y - y))) + Math.min(2, u) * .5; if (!en || puan > en.puan) en = { puan, a }; }
    if (!en) return false; b.kacis.push(d.zaman); b.durum = "kay"; b.kay = { a: en.a, t: 0 }; b.anim = "walk"; b.kare = 0; b.hx = b.hy = 0; b.baski = 0; if (b.yorgun !== undefined) b.yorgun += K.yorgun; olay(d, "bossKacti", { x: b.x, y: b.y, a: en.a }); return true;
  }
  // Köşede kalmaz: kenara yaklaşınca saldırı arasında ortaya kayar. Kaçma sayısına yazılmaz, her zorlukta vardır
  const kenarda = (d, b) => { const { alan } = yer[d.arena]; return Math.hypot(b.x - alan.mx, b.y) / (alan.r - ayar(b).kenar); };
  function ortaBasla(d, b) { const O = A.orta, { alan } = yer[d.arena]; if (b.gizli || b.durum !== "serbest" || kenarda(d, b) < O.kay || d.zaman - b.ortaZ < O.ara) return false; b.ortaZ = d.zaman; b.durum = "kay"; b.kay = { a: Math.atan2(-b.y, alan.mx - b.x), t: 0, yol: Math.min(O.yol, Math.hypot(b.x - alan.mx, b.y)) }; b.anim = "walk"; b.kare = 0; b.hx = b.hy = 0; olay(d, "bossKacti", { x: b.x, y: b.y, a: b.kay.a, orta: true }); return true; }
  function kacAdim(d, b, B, dt) {
    const K = A.kacma, q = b.kay; q.t += dt; const p = kis(q.t / K.sure, 0, 1); if (p < 1) { const h = (q.yol || K.yol) / K.sure * 1.6 * (1 - p * .75); b.x += Math.cos(q.a) * h * dt; b.y += Math.sin(q.a) * h * dt; b.kare += dt * 14; }
    bossSinir(d, b); if (q.t >= K.sure + K.durak) { b.durum = "serbest"; b.kay = null; b.bekleT = Math.max(b.bekleT, .1); }
  }
  // ---- av: boss arada bir uzaktan vuranı gözüne kestirir. Ya koşarak üstüne gider, ya güve bulutu olup arkasında belirir; terastakine orak atar. Tankın itişi koşuyu bozar
  function avBasla(d, b, B, L) {
    const U = B.av, uygun = U ? L.filter((k) => !Y.dumanda(d, k)).filter((k) => k.z > 1 || !ayar(k).attack.menzil || uzaklik(b, k) > U.mesafe) : []; if (!uygun.length) { b.avT = 1; return false; }
    const son = L.reduce((e, k) => k.avZ > (e?.avZ ?? -98) ? k : e, null), puan = (k) => (uygun.length > 1 && k === son ? 0 : 1) * (k.tehdit + 250) * Math.min(1, (d.zaman - k.avZ) / U.unut) * (.6 + rastgele(d) * .8), [k] = uygun.map((k) => [k, puan(k)]).sort((p, q) => q[1] - p[1])[0]; // çok vuran önce gelir, az önce avlanan sonraya kalır
    b.avT = (U.ara[b.faz - 1] + rastgele(d) * U.ek) / Math.max(1, d.kisiler.length / 4) * zor(d).bekle; k.avZ = d.zaman; k.uzakT = 0; b.hedef = k.no; b.hedefT = 7; b.baski = 0; b.yorgun += U.yorgun; const tur = k.z > 1 ? "orak" : rastgele(d) < U.bulut ? "suzul" : "kos"; olay(d, "avBasladi", { no: k.no, tur });
    if (tur === "kos") { b.durum = "av"; b.av = { no: k.no, t: 0 }; b.hamle = "bicme"; b.anim = "walk"; b.kare = 0; b.hx = b.hy = 0; } else { b.hamle = tur; b.sira = tur === "orak" ? [] : ["dogus", "bicme2"]; hareketBasla(d, b, tur); } return true;
  }
  function avAdim(d, b, B, h, u, yon, dt) {
    const U = B.av, q = b.av; if (h.no !== q.no) { b.durum = "serbest"; b.av = null; return; } q.t += dt; b.yaw = donustur(b.yaw, yon, dt * 5); b.kare += dt * (q.t < U.hazirlik ? 4 : 15);
    if (q.t > U.hazirlik) { const hz = U.hiz * kis((q.t - U.hazirlik) / .4, .2, 1); b.x += Math.cos(b.yaw) * hz * dt; b.y += Math.sin(b.yaw) * hz * dt; bossSinir(d, b); }
    if (u < U.yakin || q.t > U.enCok) { b.av = null; b.sira = h.z > 1 ? [] : ["bicme2"]; b.hamle = h.z > 1 ? "orak" : "bicme"; hareketBasla(d, b, h.z > 1 ? "orak" : "bicme1"); }
  }
  // ---- hamleli boss (şimdilik Solgun Kraliçe). Sayıların hepsi ayar.js bosslar.<boss> içinde
  const yerdeKare = (b) => { const q = kis(1 - b.sure / (b.sureTam || b.sure || 1), 0, 1), bas = b.cokuk ? .16 : 0; return (bas + (1 - bas) * q) * (kareSayi(b) - 1); }; // cokuk: zaten alçaktaydı, yeniden doğrulmadan yığılır
  function hareketBasla(d, b, ad) { b.durum = "saldiri"; b.anim = ad; b.kare = 0; b.vurulan = 0; b.vurdu = 0; b.uyari = false; b.isinT = 0; b.gecen = 0; b.durak = 0; b.saldiriNo++; olay(d, "bossSaldirdi", { saldiri: ad }); }
  function hamleSec(d, b, B, u) {
    const uzakta = u > 5.5, H_ = Object.entries(B.hamle).map(([ad, h]) => [ad, (uzakta ? h.uzak : h.yakin)[b.faz - 1] * (ad === b.hamle ? .35 : 1)]), top = H_.reduce((t, [, p]) => t + p, 0); let r = rastgele(d) * top; for (const [ad, p] of H_) if ((r -= p) < 0) return ad; return "bicme";
  }
  // Boss'un bir oyuncuya vuruşu: hasar, savurma, siper. Kaçarak içinden geçen o vuruştan kurtulur
  function bossVurus(d, b, B, k, a, iti) {
    if (siperde(b, k, yer[d.arena].siper)) { olay(d, "siperTuttu", { no: k.no }); return; }
    const yedi = canAl(d, k, a.hasar, b, b.hamle); if (yedi && a.vur) b.durak = B.durak; if (yedi && a.itme) { const q = Math.atan2(k.y - b.y, k.x - b.x); k.itme = [Math.cos(q) * a.itme * iti, Math.sin(q) * a.itme * iti]; }
  }
  const kalabalik = (d) => Math.max(1, Math.round(d.kisiler.length / 4 + .1)); // beşinciden sonra: ışınlar, güveler ve uzağa saldırılar kişi sayısıyla çoğalır
  const agirDonus = (b, B, yon) => Math.min(B.donus, .15 + 3.5 * Math.abs(aciFark(b.yaw, yon))); // dönüşün sonunda yavaşlar
  const govdeler = (k) => [[k.x, k.y, .5 + k.z, .45], [k.x, k.y, 1.3 + k.z, .45]];
  // Boss'u yöneten oyuncu: hedefi nişangâha en yakın olandır; hamleyi tuş seçer, uyarı süresi, yorulma ve fazlar aynı kalır
  const BOSS_TUS = { attack: "bicme", kanat: "kanat", skill: "orak", kacis: "suzul", ulti: "ulti" };
  function bossHedefNisan(b, L, yon) { const puan = (k) => Math.abs(aciFark(yon, Math.atan2(k.y - b.y, k.x - b.x))) * 9 + uzaklik(b, k) * .35; b.hedef = L.reduce((e, k) => puan(k) < puan(e) ? k : e, L[0]).no; b.hedefT = 9; }
  function bossTus(b, K) { for (const t of ["ulti", "kacis", "skill", "kanat", "attack"]) if (K[t]) { const ad = BOSS_TUS[t]; if (ad === "ulti" ? b.ultiT <= 0 : !(b.bekle[ad] > 0)) return ad; } return null; }
  function hamleAdim(d, b, B, L, dt, K) {
    const R = () => rastgele(d), F = B.faz, Z = zor(d); let hz = F.hiz[b.faz - 1] * Z.hiz * (b.yavas > 0 ? .72 : 1); b.hedefT -= dt; b.ultiT -= dt; b.bekleT -= dt; b.avT -= dt; b.tehlike = 9; b.baski = Math.max(0, b.baski - B.baski.sonme * dt);
    const nisan = K?.nisan ? Math.atan2(K.nisan[1] - b.y, K.nisan[0] - b.x) : b.yaw; if (b.oyuncu) { for (const ad in b.bekle) b.bekle[ad] = Math.max(0, b.bekle[ad] - dt); if (b.durum === "serbest" || !L.some((k) => k.no === b.hedef)) bossHedefNisan(b, L, nisan); }
    else if (b.hedefT <= 0 && !b.gizli || !L.some((k) => k.no === b.hedef) || b.durum === "serbest" && Y.dumanda(d, d.kisiler[b.hedef]) && Y.gorunen(d, L).length < L.length) bossHedefSec(d, L); const h = Y.hedefYeri(d, d.kisiler[b.hedef]), u = uzaklik(b, h), yon = b.oyuncu ? nisan : Math.atan2(h.y - b.y, h.x - b.x);
    if (b.durum === "yerde") { b.sure -= dt; b.kare = yerdeKare(b); if (b.sure <= 0) { b.durum = "serbest"; b.bekleT = .7; } return; }
    if (b.durum === "bulut") { // pul bulutu hedefin arkasına süzülür
      const a = B.hareket.suzul, q = b.bulut; q.t += dt * hz; const p = kis(q.t / a.bulut, 0, 1), s = p * p * (3 - 2 * p), hx = h.x - Math.cos(q.yaw) * a.uzak, hy = h.y - Math.sin(q.yaw) * a.uzak, yan = Math.sin(p * Math.PI) * 2.2 * q.yan, dik = Math.atan2(hy - q.y, hx - q.x) + Math.PI / 2;
      b.x = q.x + (hx - q.x) * s + Math.cos(dik) * yan; b.y = q.y + (hy - q.y) * s + Math.sin(dik) * yan; bossSinir(d, b); b.yaw = Math.atan2(h.y - b.y, h.x - b.x);
      if (p >= 1) { b.gizli = false; b.bulut = null; olay(d, "buluttanCikti"); hareketBasla(d, b, b.sira.shift() || "dogus"); } return;
    }
    if (b.durum === "saldiri") {
      if (b.durak > 0) { b.durak -= dt; return; } // silah ete saplandı: boss bir an takılır
      const a = B.hareket[b.anim], An = hareket[b.id][b.anim]; if (sureAt(An, b.kare) < (a.vur?.[0] ?? a.dalga ?? a.firlat?.[0] ?? 0)) hz *= Z.uyari; const son_ = An.zaman ? An.zaman.at(-1) : 1e9, f0 = b.kare, t0 = sureAt(An, f0), t1 = t0 + dt * hz, f1 = kareAt(An, t1), dx = (kok(b, f1) - kok(b, f0)) * B.olcek, ilk = a.vur?.[0] ?? a.dalga ?? a.firlat?.[0]; b.kare = f1; b.gecen += dt * hz;
      if (t1 < (a.don ?? 99)) b.yaw = donustur(b.yaw, yon, dt * agirDonus(b, B, yon) * (a.don ? 1.25 : .7));
      let ileri = dx; if (a.atil) { const [s, e, yol] = a.atil, pay = Math.min(t1, e) - Math.max(t0, s); if (pay > 0) ileri += Math.min(yol, Math.max(0, u - B.yaricap - 1.1)) * pay / (e - s); } b.x += Math.cos(b.yaw) * ileri; b.y += Math.sin(b.yaw) * ileri;
      if (ilk !== undefined) { if (t1 < ilk + .05) b.tehlike = Math.max(0, (ilk - t1) / hz); if (!b.uyari && t1 >= ilk - .36 * hz) { b.uyari = true; olay(d, "bossUyardi", { saldiri: b.anim }); } }
      if (a.vur && t0 < a.vur[0] && t1 >= a.vur[0]) olay(d, "bossSavurdu", { saldiri: b.anim });
      if (a.vur) { const s = Math.max(t0, a.vur[0]), e = Math.min(t1, a.vur[1]); if (e > s) for (let t = s; t <= e; t += .006) for (const [p, q, r] of silahlar(b, kareAt(An, t))) { if (d.alan.length) for (const n of [p, q]) Y.yemVur(d, n[0], n[1], r + .5); if (b.durum !== "saldiri") return; /* ayna patlayıp boss'u devirdiyse savuruş biter */ for (const k of L) if (!(b.vurdu & 1 << k.no) && degiyor(p, q, govdeler(k), r)) { if (!b.vurdu) olay(d, "bossVurdu", { saldiri: b.anim }); b.vurdu |= 1 << k.no; bossVurus(d, b, B, k, a, 1); } } }
      if (a.dalga && t0 < a.dalga && t1 >= a.dalga) { olay(d, "dalgaPatladi", { x: b.x, y: b.y, r: a.yaricap, saldiri: b.anim }); Y.yemVur(d, b.x, b.y, a.yaricap); if (b.durum !== "saldiri") return; for (const k of L) { const m = uzaklik(b, k); if (m < a.yaricap && k.z < 1.2) bossVurus(d, b, B, k, a, 1 - .45 * m / a.yaricap); } }
      if (a.firlat) a.firlat.forEach((t, i) => { if (t0 < t && t1 >= t) orakAt(d, b, B, h, i, a.hasar); });
      if (a.kaybol && t1 >= a.kaybol) { b.durum = "bulut"; b.gizli = true; b.bulut = { t: 0, x: b.x, y: b.y, yaw: h.yaw, yan: R() < .5 ? -1 : 1 }; olay(d, "bulutOldu"); return; }
      if (a.isin) { b.isinT -= dt * hz; if (b.isinT <= 0 && b.gecen < a.sure - .5) { b.isinT += a.isin.ara[b.faz - 1]; for (let tekrar = kalabalik(d); tekrar > 0; tekrar--) { const A_ = L.filter((k) => d.zaman - k.isinZ > 1), k = (A_.length ? A_ : L)[Math.floor(R() * (A_.length || L.length))], m = (d.zaman - k.isinZ > 1 ? 0 : 2.2) + R() * 2.2, q = R() * Math.PI * 2; k.isinZ = d.zaman; d.bolge.push({ x: k.x + Math.cos(q) * m, y: k.y + Math.sin(q) * m, r: a.isin.yaricap, o: 0, sure: a.isin.sure, h: a.isin.hasar, hamle: "ulti" });  } } }
      if (a.yer && t0 < a.yer && t1 >= a.yer) olay(d, "yereCarpti", { x: b.x + Math.cos(b.yaw) * 2.6, y: b.y + Math.sin(b.yaw) * 2.6, saldiri: b.anim });
      if (a.sure ? b.gecen >= a.sure : t1 >= son_ - .02 || a.kes && t1 >= a.kes && (b.sira.length || b.yorgun >= B.yerde.esik[b.faz - 1])) {
        if (b.sira.length) { hareketBasla(d, b, b.sira.shift()); if (b.anim.startsWith("bicme") && b.hedefT < .5) b.hedefT = .5; }
        else if (b.yorgun >= B.yerde.esik[b.faz - 1]) { b.cokuk = !!a.kes || b.anim === "ultic"; b.yorgun = 0; b.durum = "yerde"; b.anim = "yerde"; b.kare = 0; b.sure = b.sureTam = B.yerde.sure + (b.hamle === "ulti" ? .6 : 0); olay(d, "yereIndi"); }
        else { b.durum = "serbest"; b.bekleT = (B.ara[0] + R() * B.ara[1]) * F.bekle[b.faz - 1] * b.sik * Z.bekle; }
      }
      bossSinir(d, b); return;
    }
    if (b.durum === "av") return avAdim(d, b, B, h, u, yon, dt);
    // serbest: hedefe süzülür, yakındayken çevresinde dolanır; hızı yumuşak değişir
    b.yaw = donustur(b.yaw, yon, dt * agirDonus(b, B, yon)); b.yonuT -= dt; if (b.yonuT <= 0) { b.yonuT = 1.4 + R() * 2; b.yonu = R() < .5 ? -1 : 1; }
    const yeniFaz = b.faz < 3 && b.can < b.canMax * F.esik[b.faz - 1]; let ad = null;
    if (yeniFaz) { b.faz++; ad = b.faz === 3 ? "ulti" : "kanat"; b.ultiT = Math.max(b.ultiT, b.faz === 3 ? 0 : 9); olay(d, "fazDegisti", { faz: b.faz }); }
    else if (b.oyuncu) { if (b.bekleT <= 0) ad = bossTus(b, K); if (ad && b.bekle[ad] !== undefined) b.bekle[ad] = A.bossOyuncu.bekle[ad]; }
    else if (b.bekleT <= 0 && Math.abs(aciFark(b.yaw, yon)) < .6) { if (b.ultiT <= 0) ad = "ulti"; else if (u < 5.5 || R() < dt * 1.8) ad = hamleSec(d, b, B, u); }
    else if (b.karsi && b.ultiT > 0) ad = b.karsi; // alışkanlığa karşı hamle
    else if (b.baski > B.baski.oran + B.baski.kisi * (d.kisiler.length - 1) && b.ultiT > 0 && d.zaman - b.baskiZ > B.baski.ara) b.baskiZ = d.zaman, ad = b.faz > 1 && R() < .4 ? "suzul" : "kanat"; // üstüne çok gelinince beklemez
    if (!b.oyuncu && !ad && (ortaBasla(d, b) || kacBasla(d, b, B, L))) return;
    if (!b.oyuncu && !yeniFaz && b.avT <= 0 && b.bekleT <= 0 && b.ultiT > 0 && !b.karsi && avBasla(d, b, B, L)) return;
    if (ad) { b.baski = 0; if (ad === b.karsi) b.karsi = ""; const m = B.hamle[ad]; if (m.bekleme) b.ultiT = m.bekleme[b.faz - 1] + R() * 4; b.hamle = ad; b.yorgun += m.yorgun; b.sira = [...m.sira[b.faz - 1]]; hareketBasla(d, b, b.sira.shift()); return; }
    const onceHx = b.hx, onceHy = b.hy, ileri = u > B.yakin + .4 ? B.hiz * (u > 14 ? 2.2 : u > 8 ? 1.6 : 1) : u < B.yakin - .9 ? -1.2 : 0, yan = u < 8 ? 1.15 * b.yonu : 0, c = Math.cos(yon), s = Math.sin(yon), y_ = 1 - Math.exp(-dt * 2.2); b.hx += ((c * ileri - s * yan) * hz - b.hx) * y_; b.hy += ((s * ileri + c * yan) * hz - b.hy) * y_;
    if (b.oyuncu) { const g = Math.hypot(K.x, K.y), hiz = g > .1 ? (K.kos ? A.bossOyuncu.kos : A.bossOyuncu.yuru) / Math.max(1, g) : 0, p = 1 - Math.exp(-dt * 6); b.hx = onceHx + (K.x * hiz - onceHx) * p; b.hy = onceHy + (K.y * hiz - onceHy) * p; }
    else { const O = A.orta, k = kenarda(d, b), { alan } = yer[d.arena]; if (k > O.sinir) { const q = Math.atan2(-b.y, alan.mx - b.x), g = (k - O.sinir) * O.cek * y_; b.hx += Math.cos(q) * g; b.hy += Math.sin(q) * g; } }
    b.x += b.hx * dt; b.y += b.hy * dt; const v = Math.hypot(b.hx, b.hy), an = b.hx * c + b.hy * s > (b.anim === "walk" ? 1 : 1.8) ? "walk" : "idle"; if (b.anim !== an) { b.anim = an; b.kare = b.kare % 8; } b.kare += dt * (6 + v * .7); bossSinir(d, b);
  }
  // Ay orağı: hedefin iki yanından kavis çizerek gelir, siper durdurur, her oyuncuya bir kez değer
  function orakAt(d, b, B, h, i, hasar) {
    const O = B.orak, x = b.x + Math.cos(b.yaw) * 1.4, y = b.y + Math.sin(b.yaw) * 1.4, u = Math.max(3, Math.hypot(h.x - x, h.y - y)), q = Math.atan2(h.y - y, h.x - x), a = [O.aci, -O.aci, 0][i], yol = a ? u * a / Math.sin(a) : u, hz = O.hiz * B.faz.hiz[b.faz - 1], m = { no: d.sayac++, x, y, z: h.z, yon: q + a, hiz: hz, don: a ? -2 * a / (yol / hz) : 0, omur: (yol + 7) / hz, bukme: yol / hz, h: hasar, vurdu: 0 };
    m.on = [x, y, m.yon]; d.orak.push(m); olay(d, "orakAtildi", { x, y });
  }
  function orakAdim(d, m, dt) {
    if (m.tur === "guve") { const k = d.kisiler[m.hedef]; if (k.durum !== "yatik" && m.omur > .5 && !Y.dumanda(d, k)) m.yon = donustur(m.yon, Math.atan2(k.y - m.y, k.x - m.x), m.don * dt); }
    m.bukme -= dt; if (m.bukme > 0) m.yon += m.don * dt; m.x += Math.cos(m.yon) * m.hiz * dt; m.y += Math.sin(m.yon) * m.hiz * dt; m.omur -= dt; const { siper, alan } = yer[d.arena];
    { const k = m.tur === "guve" ? d.kisiler[m.hedef] : null; if (k) m.z = (m.z || 0) + kis(k.z - (m.z || 0), -3 * dt, 3 * dt); }
    if (yerZ(d, m.x, m.y) > (m.z || 0) + .9 || siper.some(([x, y, r]) => Math.hypot(m.x - x, m.y - y) < r * .8) || Math.hypot(m.x - alan.mx, m.y) > alan.r) { olay(d, "orakKirildi", { x: m.x, y: m.y }); return false; } const yr = m.tur === "guve" ? ayar(d.boss).uzak.yaricap - .1 : ayar(d.boss).orak.yaricap;
    for (const k of d.kisiler) if (k.durum !== "yatik" && !(m.vurdu & 1 << k.no) && (m.hedef === undefined || m.hedef === k.no) && uzaklik(m, k) < yr + .4 && Math.abs(k.z - (m.z || 0)) < 1.3) { m.vurdu |= 1 << k.no; const yedi = canAl(d, k, m.h, { x: m.x - Math.cos(m.yon) * 3, y: m.y - Math.sin(m.yon) * 3 }, m.tur || "orak"); if (yedi && m.tur === "guve") { olay(d, "orakKirildi", { x: m.x, y: m.y }); return false; } }
    return m.omur > 0;
  }
  // Uzakta durmak güvenli değildir: boss kiminle dövüşürse dövüşsün uzaktakini ayrıca kovalar
  function uzakBaski(d, b, B, L, dt) {
    const U = B.uzak, i = (b.faz || 1) - 1; if (!U || b.durum === "sersem" || b.durum === "yerde" || b.gizli || b.durum === "saldiri" && b.anim.startsWith("ulti")) return; // boss'un büyük anlarında güve gelmez
    for (const k of L) {
      if (d.zaman - k.avZ < 4 || Y.dumanda(d, k)) continue; // boss zaten onun peşinde: güve eklenmez
      k.uzakT = uzaklik(b, k) > U.mesafe || k.z > 1 ? k.uzakT + dt : Math.max(0, k.uzakT - dt * 1.5); if (k.uzakT < (U.bekle[i] ?? U.bekle[0])) continue; const yer_ = U.sayi ? Math.min(U.sayi[i], U.enCok + Math.max(0, d.kisiler.length - 4) * 2 - guveler(d).length) : 0; if (U.sayi && yer_ <= 0) continue; k.uzakT = 0; // havada yer açılınca gelir
      if (!U.sayi) { d.bolge.push({ x: k.x, y: k.y, r: U.yaricap, o: 0, sure: U.sure, h: U.hasar }); continue; }
      const q = Math.atan2(k.y - b.y, k.x - b.x); for (let j = 0; j < yer_; j++) { const s = j % 2 ? -1 : 1, x = b.x + Math.cos(b.yaw + s * 1.57) * 1.5, y = b.y + Math.sin(b.yaw + s * 1.57) * 1.5, yon = q + s * (.5 + .35 * Math.floor(j / 2)); d.orak.push({ no: d.sayac++, tur: "guve", hedef: k.no, x, y, yon, hiz: U.hiz * (1 - .12 * j), don: U.donus, omur: U.omur, bukme: 0, h: U.hasar, vurdu: 0, on: [x, y, yon] }); } olay(d, "guveAtildi", { no: k.no });
    }
  }
  const guveler = (d) => d.orak.filter((m) => m.tur === "guve");
  function guveOldur(d, m, no) { d.orak = d.orak.filter((x) => x !== m); olay(d, "guveOldu", { no, x: m.x, y: m.y }); }
  function bossAdim(d, dt, K) {
    const b = d.boss, B = ayar(b), R = () => rastgele(d); b.korumaT = Math.max(0, b.korumaT - dt); b.denge = Math.max(0, b.denge - dt * .02); b.x += b.itme[0] * dt; b.y += b.itme[1] * dt; b.itme = b.itme.map((q) => q * Math.exp(-dt * 4)); bossSinir(d, b);
    if (b.yanma.sure > 0 && b.durum !== "oldu") { const y = b.yanma; y.sure -= dt; y.t -= dt; if (y.t <= 0) { y.t += .5; bossaVur(d, d.kisiler[y.no], y.hasar, { tur: "yanma" }); } }
    if (b.durum === "oldu") { b.kare = Math.min(b.anim === "yerde" ? 8 : 4, b.kare + dt * 10); return; }
    for (const k of d.kisiler) k.tehdit *= 1 - dt / 12; const L = yasayan(d); if (!d.savas || !L.length) { b.durum = "serbest"; b.gizli = false; b.sira = []; b.tehlike = 9; b.anim = "idle"; b.kare += dt * 7; return; }
    if (b.durum === "sersem") { b.sure -= dt; b.kare = b.anim === "yerde" ? yerdeKare(b) : Math.min(4, b.kare + dt * 9); if (b.sure <= 0) { b.durum = "serbest"; b.bekleT = .7; } return; }
    if (Y.bossTut(d, b, dt)) return;
    if (b.durum === "kay") return kacAdim(d, b, B, dt);
    uzakBaski(d, b, B, L, dt); if (B.hamle) return hamleAdim(d, b, B, L, dt, K || { x: 0, y: 0 });
    if (!b.ofke && b.can < b.canMax * B.ofkeEsik) { b.ofke = true; b.ultiT = 0; olay(d, "ofke"); } const ofke = b.ofke;
    b.hedefT -= dt; b.ultiT -= dt; b.bekleT -= dt; if (b.hedefT <= 0 || !L.some((k) => k.no === b.hedef)) bossHedefSec(d, L);
    const h = Y.hedefYeri(d, d.kisiler[b.hedef]), u = uzaklik(b, h), yon = Math.atan2(h.y - b.y, h.x - b.x);
    if (b.durum === "saldiri") {
      const a = B[b.anim], f0 = b.kare, ilk = a.kare[0], f1 = f0 + dt * fps(b) * (f0 < ilk ? .78 * zor(d).uyari : 1) * (ofke ? 1.12 : 1) * zor(d).hiz, dx = (kok(b, f1) - kok(b, f0)) * B.olcek; b.kare = f1; if (f1 < ilk - 2) b.yaw = donustur(b.yaw, yon, dt * B.donus); b.x += Math.cos(b.yaw) * dx; b.y += Math.sin(b.yaw) * dx;
      while (b.vurulan < a.kare.length && f1 >= a.kare[b.vurulan]) { b.vurulan++; olay(d, "bossVurdu", { saldiri: b.anim }); Y.yemVur(d, b.x + Math.cos(b.yaw) * 2.4, b.y + Math.sin(b.yaw) * 2.4, a.yaricap || 2.6); if (b.durum !== "saldiri") return; for (const k of d.kisiler) if (a.yaricap ? uzaklik(b, k) < a.yaricap : konide(b, b.yaw, k, a.menzil, a.aci, .4)) if (B.siperKes && a.menzil > B.siperKes && siperde(b, k, yer[d.arena].siper)) olay(d, "siperTuttu", { no: k.no }); else canAl(d, k, a.hasar * (ofke ? 1.15 : 1), b, b.anim); }
      if (a.yagmur) while (b.yagan < a.yagmur.length && f1 >= a.yagmur[b.yagan]) { b.yagan++; for (const k of yasayan(d)) d.bolge.push({ x: k.x + (R() - .5) * 1.2, y: k.y + (R() - .5) * 1.2, r: a.yagmurYaricap, o: 0, sure: .95, h: a.hasar * .7, hamle: "ulti" }); }
      if (f1 >= kareSayi(b) - .6) { b.durum = "serbest"; b.bekleT = ((ofke ? .45 : .9) + R() * .8) * zor(d).bekle; }
    } else {
      if (ortaBasla(d, b) || kacBasla(d, b, B, L)) return; b.yaw = donustur(b.yaw, yon, dt * B.donus); let ad = null;
      if (b.bekleT <= 0 && Math.abs(aciFark(b.yaw, yon)) < .5) { if (b.ultiT <= 0) { ad = "ulti"; b.ultiT = (ofke ? 13 : 20) + R() * 4; } else if (u < 4.6) ad = R() < .72 ? "attack" : "skill"; else if (u < 8.5 && R() < dt * 2.2) ad = "skill"; }
      if (ad) { b.durum = "saldiri"; b.anim = ad; b.kare = 0; b.vurulan = 0; b.yagan = 0; b.saldiriNo++; olay(d, "bossSaldirdi", { saldiri: ad }); return; }
      const anim = (ad) => { if (b.anim !== ad) { b.anim = ad; b.kare = 0; } };
      if (u > B.yakin) { const hz = B.hiz * (u > 8 ? 1.7 : 1) * (ofke ? 1.15 : 1); b.x += Math.cos(b.yaw) * hz * dt; b.y += Math.sin(b.yaw) * hz * dt; anim("walk"); b.kare += dt * 8 * hz / 2.4; } else { anim("idle"); b.kare += dt * 7; }
    }
    bossSinir(d, b);
  }

  // ---- mermi ve yere düşen saldırılar
  function mermiAdim(d, m, dt) {
    if (m.ek) return Y.mermiAdim(d, m, dt);
    const p = [m.x, m.y, m.z], q = p.map((x, i) => x + m.hiz[i] * dt), bit = (n = q) => { olay(d, "mermiCarpti", { no: m.kim, x: n[0], y: n[1], z: n[2] }); return false; }; m.omur += dt;
    if (!d.kapi.acik && q[0] > KAPI - .3) { kapiyaVur(d, m.h); return bit(); }
    for (const g of guveler(d)) { const n = degiyor(p, q, [guveKure(g, ayar(d.boss).uzak.yaricap)], A.nisan.okPay); if (n) { guveOldur(d, g, m.kim); return bit(n); } } // ok güveyi düşürür
    if (m.goz && bossVar(d)) { const n = degiyor(p, q, gozler(d), A.nisan.okPay); if (n) { bossaVur(d, d.kisiler[m.kim], m.h * m.goz, { buyuk: true, nokta: n, denge: m.denge, kusursuz: m.kusursuz, goz: true }); return bit(n); } }
    const n = bossVar(d) && degiyor(p, q, vucut(d), A.nisan.okPay); if (n) { bossaVur(d, d.kisiler[m.kim], m.h, { buyuk: m.buyuk, nokta: n, denge: m.denge || 1, kusursuz: !!m.kusursuz }); if (m.tur === "zipkin") saplan(d, m, ...n, true); return bit(n); }
    if (q[2] < yerZ(d, q[0], q[1]) + .05 || q[2] < 4 && yer[d.arena].siper.some(([x, y, r]) => Math.hypot(q[0] - x, q[1] - y) < r * .75)) { if (m.tur === "zipkin") { const s = Math.hypot(m.hiz[0], m.hiz[1]) || 1, t = [q[0] + m.hiz[0] / s * 1.2, q[1] + m.hiz[1] / s * 1.2], ust = yerZ(d, ...t); if (ust > .3 && ust < p[2] + 2.5) saplan(d, m, ...t, ust, false); else saplan(d, m, ...p, false); } return bit(); } // terasın yanına değerse kenarından içeri tutunur
    if (m.tur === "zipkin" && (m.omur * A.nisan.okHiz >= m.menzil || Math.hypot(q[0] - yer[d.arena].alan.mx, q[1]) > yer[d.arena].alan.r - .6)) { saplan(d, m, ...p, false); return bit(p); }
    [m.x, m.y, m.z] = q; return m.omur * A.nisan.okHiz < m.menzil;
  }
  function bolgeAdim(d, b, dt) { b.o += dt / b.sure; if (b.o < 1) return true; olay(d, "yerPatladi", { x: b.x, y: b.y, r: b.r }); for (const k of d.kisiler) if (uzaklik(k, b) < b.r) canAl(d, k, b.h, null, b.hamle || "isin"); return false; }

  // Yarık: yerde ileri yürüyen ateş; boss'a değince bir kez vurur
  function yarikAdim(d, y, dt) {
    y.yol += y.hiz * dt; const b = d.boss, dx = b.x - y.x, dy = b.y - y.y, c = Math.cos(y.yaw), s = Math.sin(y.yaw), ileri = dx * c + dy * s, yan = Math.abs(dy * c - dx * s);
    if (!y.vurdu && bossVar(d) && ileri > 0 && y.yol > ileri - ayar(d.boss).yaricap && yan < y.en + ayar(d.boss).yaricap) { y.vurdu = true; bossaVur(d, d.kisiler[y.kim], y.hasar, { buyuk: true, tur: "yarik", denge: y.denge || 1, ne: y.ne || "", nokta: y.tip ? [b.x - Math.cos(y.yaw) * .9, b.y - Math.sin(y.yaw) * .9, 2.2] : null }); if (!y.tip) yak(d, d.kisiler[y.kim], A.roller[d.kisiler[y.kim].id].ulti.yanma); }
    if (y.tip) for (const g of d.orak.slice()) { const gx = g.x - y.x, gy = g.y - y.y, il = gx * c + gy * s; if (il > y.yol - 4 && il < y.yol + .6 && Math.abs(gy * c - gx * s) < y.en + .7) { if (g.tur === "guve") guveOldur(d, g, y.kim); else { d.orak = d.orak.filter((x) => x !== g); olay(d, "orakKirildi", { x: g.x, y: g.y }); } } }
    return y.yol < y.boy;
  }
  // Kubbe tankla birlikte yürür; içindekiler az hasar alır
  function kubbeAdim(d, q, dt) { q.sure -= dt; const t = d.kisiler[q.no]; if (t.durum === "yatik") return false; for (const k of d.kisiler) if (uzaklik(k, t) < q.r) { k.kalkan = Math.max(k.kalkan, .1); k.kalkanNo = q.no; } return q.sure > 0; }

  // Bir adım: komutlar[no] oyuncunun komutu; bot olanlar kendi komutunu üretir
  function adim(d, komutlar = []) {
    const dt = ADIM, kapi = d.kapi; d.olay = []; hatirla(d); d.zaman += dt; if (d.sonuc) d.sonucT += dt;
    for (const v of d.kisiler) kisiAdim(d, v, v.bot ? botKomut(d, v, dt) : komutlar[v.no] || { x: 0, y: 0 }, dt);
    d.kubbe = d.kubbe.filter((q) => kubbeAdim(d, q, dt)); d.yarik = d.yarik.filter((y) => yarikAdim(d, y, dt)); Y.adim(d, dt); bossAdim(d, dt, komutlar.boss); d.orak = d.orak.filter((m) => orakAdim(d, m, dt)); if (kapi.acik) kapi.t += dt;
    if (kapi.acik && !d.savas && !d.sonuc && d.kisiler.some((k) => (k.insan || d.boss.oyuncu) && k.x > -12.6)) { d.savas = true; d.kisiler.forEach((k, i) => { if (k.x < KAPI + 2.6) { k.x = -13.4; k.y = [2, -2, 0, 3][i % 4] * (i > 3 ? -1.5 : 1); } }); olay(d, "savasBasladi"); }
    const biten = new Set(d.mermi.slice().filter((m) => !mermiAdim(d, m, dt))); d.mermi = d.mermi.filter((m) => !biten.has(m)); /* bu arada eklenenler (saçılan ruhlar) kalır */ d.bolge = d.bolge.filter((b) => bolgeAdim(d, b, dt)); return d.olay;
  }
  Y = yetenekKur(A, H, { ayar, olay, bossaVur, iyilestir, yasayan, bossVar, guveler, guveOldur, yerZ, vucut, yukOran, duzMu, kapiyaVur, arena: (d) => yer[d.arena] });
  return { ADIM, ikinci: (d, v) => Y.ikinci(d, v), karakterTanit, arenaTanit, ayar, kur, adim, bossVar, duzMu, vucut, gozler, silahlar, yukOran, guveler, zemin: yerZ, yuksek: (d) => yer[d.arena].yuksek, alan: (d) => yer[d.arena].alan };
})();
if (typeof module !== "undefined") module.exports = Dunya;
