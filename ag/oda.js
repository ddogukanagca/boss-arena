// Bir oda: kim nerede oturuyor, kim hazır, savaş kaçıncı adımda. Ağı bilmez; gönderilecekleri `yolla(kisi, mesaj)` ile verir, saati dışarıdan alır.
const fs = require("fs"), path = require("path"), zlib = require("zlib"), A = require("../ayar.js"), H = require("../hesap.js"), D = require("../dunya.js"), O = require("../ozet.js"), P = require("./paket.js");
const B = JSON.parse(fs.readFileSync(path.join(__dirname, "basliklar.json"), "utf8")); for (const [id, h] of Object.entries(B)) if (h.A) D.karakterTanit(id, h);
const ROLLER = Object.keys(A.roller), BOSSLAR = Object.keys(B).filter((id) => B[id].tip === "boss"), GERI = 60, YOK = 1.5; // GERI: kopan oyuncunun yeri kaç saniye saklanır; YOK: bu kadar saniye ses çıkmazsa yerine bot oynar
const temizAd = (s) => String(s ?? "").replace(/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}<>&"']/gu, "").replace(/\s+/g, " ").trim().slice(0, 14) || "Oyuncu";

function ac(kod, yolla) {
  const o = { kod, sahip: null, kisiler: [], yerler: [], boss: "kralice", zorluk: "normal", durum: "oda", savas: null, bos: 0 }; let sayac = 0; // yerler: { tur: "insan" | "bot" | "bos", rol, kisi }
  for (const rol of ["savasci", "tank", "sifaci", "nisanci"]) o.yerler.push({ tur: "bos", rol, kisi: null });
  const kisi = (no) => o.kisiler.find((k) => k.no === no), herkese = (m) => { for (const k of o.kisiler) if (k.bagli) yolla(k, m); }, hata = (k, m) => yolla(k, { t: "hata", m });
  const bossu = () => o.kisiler.find((k) => k.boss) || null;
  function gorunum() { return { t: "oda", kod, sahip: o.sahip, boss: o.boss, zorluk: o.zorluk, durum: o.durum, yerler: o.yerler.map((y) => ({ tur: y.tur, rol: y.rol, kisi: y.kisi })), kisiler: o.kisiler.map((k) => ({ no: k.no, ad: k.ad, hazir: k.hazir, bagli: k.bagli, boss: k.boss })) }; }
  const duyur = () => { const g = gorunum(); for (const k of o.kisiler) if (k.bagli) yolla(k, { ...g, ben: k.no }); };
  function otur(k) { let y = o.yerler.find((y) => y.tur === "bos") || o.yerler.find((y) => y.tur === "bot"); if (!y && o.yerler.length < A.ag.enCok) o.yerler.push(y = { rol: "savasci" }); if (!y) return false; y.tur = "insan"; y.kisi = k.no; return true; }
  const kalk = (k) => { const y = o.yerler.find((y) => y.kisi === k.no); if (y) { y.tur = "bos"; y.kisi = null; } };

  function gir(ad, jeton, yeniJeton) { // dönen: kişi ya da { hata }
    const eski = jeton && o.kisiler.find((k) => k.jeton === jeton); if (eski) { eski.bagli = true; eski.son = null; eski.gec = P.BOS; eski.kuyruk.clear(); eski.pay = null; if (o.savas) { const v = oyuncusu(eski); if (v) v.bot = false; } return eski; }
    if (o.durum === "savas") return { hata: "Savaş başlamış. Bitince yeniden dene." }; if (o.kisiler.length >= A.ag.enCok) return { hata: "Oda dolu." };
    const k = { no: ++sayac, ad: temizAd(ad), jeton: yeniJeton, bagli: true, hazir: false, boss: false, kuyruk: new Map(), gec: P.BOS, son: null, sonK: P.BOS, pay: null, koptu: 0 }; if (!otur(k)) return { hata: "Oda dolu." }; o.kisiler.push(k); o.sahip ??= k.no; return k;
  }
  function cikar(k) { if (o.savas) { const v = oyuncusu(k); if (v) v.bot = true; else if (o.savas.bossNo === k.no) o.savas.d.boss.oyuncu = false; } kalk(k); o.kisiler = o.kisiler.filter((x) => x !== k); if (o.sahip === k.no) o.sahip = (o.kisiler.find((x) => x.bagli) || o.kisiler[0])?.no ?? null; duyur(); }
  function koptu(k, zaman) { k.bagli = false; k.koptu = zaman; k.hazir = false; if (o.savas) { const v = oyuncusu(k); if (v) v.bot = true; else if (o.savas.bossNo === k.no) o.savas.d.boss.oyuncu = false; } if (o.sahip === k.no) { const y = o.kisiler.find((x) => x.bagli); if (y) o.sahip = y.no; } duyur(); }

  // ---- savaş
  const oyuncusu = (k) => o.savas?.d.kisiler[o.savas.kim.indexOf(k.no)] || null;
  function basla(iceride, zaman) {
    const insan = o.yerler.filter((y) => y.tur === "insan"), bot = o.yerler.filter((y) => y.tur === "bot"), L = [...insan, ...bot], bk = bossu(); if (!L.length) return "Boss'un karşısında en az bir kişi ya da bot olmalı.";
    const roller = L.map((y) => y.rol), ar = B[o.boss].arena, kat = H.haritaKat(A, B["arena_" + ar], roller.length), anahtar = ar + "@" + kat; D.arenaTanit(anahtar, H.arenaBuyut(B["arena_" + ar], kat));
    const kur = { roller, insan: insan.length, boss: o.boss, zorluk: o.zorluk, tohum: Math.floor(Math.random() * 2 ** 32), iceride: iceride || !!bk, bossOyuncu: !!bk };
    o.savas = { d: D.kur({ ...kur, arena: anahtar }), adim: 0, bossNo: bk?.no ?? null, kim: insan.map((y) => y.kisi), ozet: O.bos(roller.length), olay: [], kur, adlar: insan.map((y) => kisi(y.kisi).ad), bitti: 0, komut: [] }; o.durum = "savas";
    for (const k of o.kisiler) { k.kuyruk.clear(); k.gec = k.sonK = P.BOS; k.son = null; k.pay = null; k.iletilen = null; k.sesZ = zaman || .01; const v = oyuncusu(k); if (v) v.bot = !k.bagli; } for (const k of o.kisiler) if (k.bagli) yolla(k, baslaMesaji(k)); duyur(); return null;
  }
  const baslaMesaji = (k) => ({ t: "basla", ...o.savas.kur, ar: B[o.boss].arena, no: k.no === o.savas.bossNo ? -1 : o.savas.kim.indexOf(k.no), adlar: [...o.savas.kim.map((n) => kisi(n)?.ad || "Oyuncu"), ...o.yerler.filter((y) => y.tur === "bot").map(() => "")], bossAd: kisi(o.savas.bossNo)?.ad || "" });
  // Oyuncunun bu adımdaki komutu: zamanında geldiyse o; gelmediyse son bildiği sürer, uzun susarsa durur
  function komut(k) { const S = o.savas, n = S.adim; let c = k.kuyruk.get(n); if (c) { k.kuyruk.delete(n); k.son = n; } else c = k.son !== null && n - k.son > 20 ? P.BOS : P.surdur(k.sonK); c = P.ekle(c, k.gec); k.gec = P.BOS; k.sonK = c; return c; }
  function komutGeldi(k, adim, L, zaman) {
    const S = o.savas; if (!S || !Number.isInteger(adim) || !Array.isArray(L) || L.length > 12) return; k.sesZ = zaman;
    L.forEach((c, i) => { const n = adim + i, q = P.komutOku(c); if (n <= S.adim) k.gec = P.ekle(k.gec, q); else if (n - S.adim < 90) k.kuyruk.set(n, q); if (n > S.adim && Array.isArray(c) && P.degisti(k.iletilen, c)) { const y = P.komutYaz(q), i = k.no === S.bossNo ? -1 : S.kim.indexOf(k.no); k.iletilen = y; for (const x of o.kisiler) if (x !== k && x.bagli) yolla(x, { t: "h", i, a: n, k: y }); } }); // tuş değişince ötekilere hemen haber: saniyede 15'lik durumu beklemezler
    const pay = adim + L.length - 1 - S.adim; k.pay = k.pay === null ? pay : Math.min(k.pay, pay);
    const v = oyuncusu(k); if (v?.bot) v.bot = false; if (k.no === S.bossNo) S.d.boss.oyuncu = true;
  }
  function adim(zaman) { // saniyede 60 kez
    const S = o.savas; if (!S) return; S.adim++; const K = []; for (const k of o.kisiler) { const i = S.kim.indexOf(k.no); if (i >= 0) { K[i] = komut(k); if (k.bagli && k.sesZ && zaman - k.sesZ > YOK) S.d.kisiler[i].bot = true; } else if (k.no === S.bossNo) { K.boss = komut(k); if (k.sesZ && zaman - k.sesZ > YOK) S.d.boss.oyuncu = false; } } S.komut = K;
    for (const e of D.adim(S.d, K)) { O.say(S.ozet, e, S.d); S.olay.push({ a: S.adim, ...e }); }
    if (S.adim % A.ag.anlik === 0) anlik(); if (S.d.sonuc && !S.bitti) S.bitti = S.adim; if (S.bitti && S.adim - S.bitti > A.bitis[S.d.sonuc] * 60) bitir();
  }
  function anlik(yalniz) {
    const S = o.savas, komut = S.d.kisiler.map((v, i) => v.bot || !S.komut[i] ? 0 : P.komutYaz(S.komut[i])), m = zlib.deflateRawSync(P.durumYaz(S.d, { a: S.adim, k: komut, kb: S.d.boss.oyuncu && S.komut.boss ? P.komutYaz(S.komut.boss) : 0, p: o.kisiler.map((k) => [k.no, k.pay]), o: S.olay }));
    S.olay = []; for (const k of o.kisiler) { k.pay = null; if (k.bagli && (!yalniz || k === yalniz)) yolla(k, m); }
  }
  function bitir() { const S = o.savas, oz = O.sonuc(S.ozet, S.d, 0); o.durum = "bitti"; for (const k of o.kisiler) { k.hazir = false; if (k.bagli) { const no = S.kim.indexOf(k.no); yolla(k, { t: "bitti", ozet: { ...oz, no, sonVuran: S.ozet.kisiler[no]?.sonHamle || S.ozet.sonVuran, adlar: S.adlar } }); } } o.savas = null; duyur(); }

  // ---- gelen mesajlar
  function mesaj(k, m, zaman) {
    const sahip = k.no === o.sahip, yer = o.yerler.find((y) => y.kisi === k.no), serbest = o.durum !== "savas";
    if (m.t === "k") return komutGeldi(k, m.a, m.k, zaman);
    if (m.t === "devam" && o.savas) { k.sesZ = zaman; yolla(k, { ...baslaMesaji(k), devam: true }); return anlik(); }
    if (!serbest) return; if (o.durum === "bitti" && m.t !== "ad") o.durum = "oda";
    if (m.t === "rol" && yer && ROLLER.includes(m.rol)) yer.rol = m.rol;
    else if (m.t === "hazir") k.hazir = !!m.a;
    else if (m.t === "bossOl") { if (m.a) { const b = bossu(); if (b && b !== k) return hata(k, "Boss'u başka biri yönetiyor."); if (!A.bosslar[o.boss]?.hamle) return hata(k, "Bu boss henüz oyuncuyla oynanmıyor."); k.boss = true; kalk(k); } else if (k.boss && otur(k)) k.boss = false; }
    else if (m.t === "yer" && sahip && Number.isInteger(m.i) && m.i >= 0) { // sahip: boş yere bot koyar, botu değiştirir, yer ekler ya da kaldırır
      const y = o.yerler[m.i]; if (!y && m.i === o.yerler.length && m.i < A.ag.enCok) o.yerler.push({ tur: ROLLER.includes(m.rol) ? "bot" : "bos", rol: ROLLER.includes(m.rol) ? m.rol : "savasci", kisi: null }); else if (y && y.tur !== "insan") { if (m.sil && o.yerler.length > 1) o.yerler.splice(m.i, 1); else if (ROLLER.includes(m.rol)) { y.tur = "bot"; y.rol = m.rol; } else y.tur = "bos"; } }
    else if (m.t === "boss" && sahip && BOSSLAR.includes(m.id)) { o.boss = m.id; if (!A.bosslar[m.id]?.hamle) { const b = bossu(); if (b && otur(b)) b.boss = false; } }
    else if (m.t === "zorluk" && sahip && Object.hasOwn(A.zorluk, m.id)) o.zorluk = m.id;
    else if (m.t === "at" && sahip) { const x = kisi(m.no); if (x && x !== k) { yolla(x, { t: "atildi" }); cikar(x); } }
    else if (m.t === "basla" && sahip) { const bekle = o.kisiler.filter((x) => x !== k && x.bagli && !x.hazir); if (bekle.length) return hata(k, `${bekle.map((x) => x.ad).join(", ")} hazır değil.`); const h = basla(!!m.iceride, zaman); if (h) hata(k, h); return; }
    duyur();
  }
  // Kopanların süresi dolunca yeri boşalır. Dönen false ise oda kapanabilir
  function bak(zaman) { for (const k of [...o.kisiler]) if (!k.bagli && zaman - k.koptu > GERI) cikar(k); if (o.kisiler.some((k) => k.bagli)) o.bos = 0; else o.bos ||= zaman; return o.kisiler.length > 0 || zaman - o.bos < 5; }
  return Object.assign(o, { gir, cikarKisi: cikar, koptu: (k, z) => koptu(k, z), mesaj, adim, bak, duyur, gorunum, oyuncusu });
}
module.exports = { ac, temizAd };
