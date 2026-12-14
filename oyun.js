// Ekran tarafı: tuşları komuta çevirir, dunya.js'teki kuralları adım adım işletir, olayları görüntü ve sese çevirir.
const Oyun = (() => {
  const { kis, TAU, aciFark, uzaklik, kameraUzak, KAPI } = Hesap, R = Math.random, $ = (i) => document.getElementById(i); // buradaki R yalnız süs içindir, oyunu etkilemez
  let d, boss, oyuncu, arena, durum = "menu", zaman = 0, birikim = 0, ara = 1, perde = 0;
  let parca = [], sayi = [], isin = [], alev = [], golge = [], kesik = [], vurusIzi = [], tirpanIz = [], dalga = [], catlak = [], ayG = 0, gecisler = new Map(), iz = new Map(), beyaz = new Map(), kapiVur = 0, sars = 0, flas = 0, canFlas = 0, yavas = 0, karanlik = 1;
  let hazirlik = null, nisan = null; // hazirlik: basılı tutulan yetenek { ad, t }; nisan: nişangâhın gösterdiği yer { nokta, boss }
  const kam = { yaw: 0, egim: AYAR.kamera.egim, uzak: 5, kilit: false, x: 0, y: 0, z: 2, hazir: false }, tus = {}, bas = {}; let fareX = 0, fareY = 0, bakis = false, kenarX = 0, kenarY = 0; // bakis: fare kamerayı çevirir; kenar: imleç kilitlenemezse ekran kenarında dönmeye devam eder
  const kadro = (id) => KADRO.find((k) => k.id === id), bilgi = (v) => kadro(v.id);
  const yuklenen = {};
  const getir = (ad) => yuklenen[ad] ||= new Promise((r, h) => { const s = document.createElement("script"); s.src = `veri/${ad}.js`; s.onload = () => Motor.ac(ad).then(r, h); s.onerror = () => h(Error(ad + " yüklenemedi")); document.head.append(s); });
  // Oyun saniyede 60 adım ilerler, ekran daha sık çizer: iki adımın arasındaki yeri bulur
  function gor(v) { const [x, y, yaw, kare, anim] = v.on, t = ara, atladi = Math.hypot(v.x - x, v.y - y) > 2; if (atladi) return v; return { ...v, x: x + (v.x - x) * t, y: y + (v.y - y) * t, yaw: yaw + aciFark(yaw, v.yaw) * t, kare: anim === v.anim && Math.abs(v.kare - kare) < 2 ? kare + (v.kare - kare) * t : v.kare }; }
  const mermiYeri = (m) => [0, 1, 2].map((i) => m.on[i] + ([m.x, m.y, m.z][i] - m.on[i]) * ara);

  // ---- ses: kısa, üretilmiş sesler
  let ses; const sesAc = () => { try { ses ||= new AudioContext(); ses.resume(); } catch { } };
  function cal(tur, guc = 1) { if (!ses || ses.state !== "running") return; const t = ses.currentTime, g = ses.createGain(), f = ses.createBiquadFilter(), n = ses.createBufferSource(), L = { savur: .16, vur: .18, kapi: .7, patla: .9, kac: .2 }[tur], b = ses.createBuffer(1, ses.sampleRate * L, ses.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (R() * 2 - 1) * (1 - i / d.length) ** 2; n.buffer = b; f.type = tur === "savur" || tur === "kac" ? "bandpass" : "lowpass"; f.frequency.setValueAtTime({ savur: 1700, vur: 900, kapi: 420, patla: 260, kac: 700 }[tur], t); f.frequency.exponentialRampToValueAtTime(90, t + L); g.gain.value = .16 * guc * (tur === "patla" || tur === "kapi" ? 2.4 : 1); n.connect(f).connect(g).connect(ses.destination); n.start(); }
  function cinla(f0, f1, sure, guc = 1, tip = "sine") { if (!ses || ses.state !== "running") return; const t = ses.currentTime, o = ses.createOscillator(), g = ses.createGain(); o.type = tip; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + sure); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.09 * guc, t + .02); g.gain.exponentialRampToValueAtTime(.0001, t + sure); o.connect(g).connect(ses.destination); o.start(t); o.stop(t + sure + .02); }
  const gumle = (guc = 1) => { cinla(78, 28, .42, 3.2 * guc); cal("patla", .5 * guc); }, hisset = (x, y) => kis(1.25 - Math.hypot(oyuncu.x - x, oyuncu.y - y) * .07, .25, 1); // tok, kalın çarpma sesi; uzaktakini az hisset
  // ---- efekt yardımcıları
  function patlat(x, y, z, renk, n = 14, hiz = 4, boy = .07) { const c = Motor.hex(renk); for (let i = 0; i < n; i++) { const a = R() * TAU, e = R() * 1.6 - .5, h = hiz * (.3 + .7 * R()); parca.push({ x, y, z, vx: Math.cos(a) * Math.cos(e) * h, vy: Math.sin(a) * Math.cos(e) * h, vz: Math.sin(e) * h + 1.2, o: .35 + .5 * R(), m: .85, c: i % 3 ? c : [1, .97, .85], b: boy * (.6 + R()) }); } }
  const yazi = (m, x, y, z, renk, boy) => sayi.push({ m, x, y, z, renk, boy, o: 1, dx: (R() - .5) * .8 });
  let duyuruT; function duyur(m, alt = "", sure = 2200, renk = "") { const d = $("duyuru"); d.firstElementChild.textContent = m; d.lastElementChild.textContent = alt; d.style.setProperty("--renk", renk || "#E6E7EE"); d.classList.add("acik"); clearTimeout(duyuruT); duyuruT = setTimeout(() => d.classList.remove("acik"), sure); }

  // Yetenek efektleri: yerde yanan alev, duman, geride kalan gölge, havada asılı kalan kesik
  const alevYak = (x, y, boy = 1, omur = 1.1) => alev.push({ x, y, o: 1, boy, omur, f: R() * 9 });
  function duman(x, y, renk = "#ff5468") { for (let i = 0; i < 34; i++) { const a = R() * TAU, h = 1.5 + R() * 3.2; parca.push({ x, y, z: .1 + R() * 1.5, vx: Math.cos(a) * h, vy: Math.sin(a) * h, vz: 1.5 + R() * 2.5, o: .25 + .35 * R(), c: i % 5 ? [[.10, .07, .16], [.20, .15, .30], [.31, .24, .44]][i % 3] : Motor.hex(renk), b: .05 + R() * .08, kare: i % 5 ? 1 : 0 }); } }
  function kesikAt(renk) { const a = R() * TAU, e = (R() - .5) * 1.5, u = 2.3 + R(), z = 1.5 + R() * 1.4, dx = Math.cos(a) * Math.cos(e) * u, dy = Math.sin(a) * Math.cos(e) * u, dz = Math.sin(e) * u * .8; kesik.push({ a: [boss.x - dx, boss.y - dy, Math.max(.2, z - dz)], b: [boss.x + dx, boss.y + dy, z + dz], o: 1, c: Motor.hex(renk) }); return a; }
  const golgeBirak = (v, ek = {}) => golge.push({ id: v.id, x: v.x, y: v.y, yaw: v.yaw, anim: v.anim, kare: v.kare, o: 1, ...ek });

  const PUL = [[.79, .70, 1], [.46, .30, .78], [.93, .90, 1], [.24, .15, .42]], hamleli = () => !!Dunya.ayar(boss).hamle; // güve pulu renkleri
  function pulSac(x, y, n, hiz) { for (let i = 0; i < n; i++) { const a = R() * TAU, h = hiz * (.3 + R()); parca.push({ x: x + Math.cos(a) * .5, y: y + Math.sin(a) * .5, z: .3 + R() * 3.6, vx: Math.cos(a) * h, vy: Math.sin(a) * h, vz: .6 + R() * 3, o: .4 + R() * .7, m: 1.1, c: PUL[i % 4], b: .05 + R() * .10, kare: i % 3 ? 1 : 0 }); } }
  function tozHalka(x, y, n) { for (let i = 0; i < n; i++) { const a = R() * TAU, h = 3 + R() * 3.5; parca.push({ x: x + Math.cos(a) * .6, y: y + Math.sin(a) * .6, z: .08 + R() * .3, vx: Math.cos(a) * h, vy: Math.sin(a) * h, vz: .5 + R() * .8, o: .4 + R() * .5, m: .9, c: [.40, .37, .46], b: .12 + R() * .14, kare: 0 }); } }
  const tirpan = (b) => !b.gizli && VERI[b.id].h.A[b.anim]?.silah ? Dunya.silahlar(b, b.kare) : null, bossSn = (b) => Hesap.sureAt(VERI[b.id].h.A[b.anim] || { fps: 12 }, b.kare);
  // Kendi vuruşun değince: nişangâhta çarpı; yetenekse büyük patlama ve toplanan hasar
  let sarsil = { a: 0, g: 0 }, toplam = { h: 0, t: 0 }, isabetT;
  function isabetGoster(yet, h, nokta) {
    const e = $("isabet"); e.className = yet ? "yetenek" : ""; void e.offsetWidth; e.classList.add("acik"); clearTimeout(isabetT); isabetT = setTimeout(() => e.classList.remove("acik"), yet ? 420 : 200); if (!yet) return;
    toplam = { h: (toplam.t > 0 ? toplam.h : 0) + h, t: 1.1 }; const a = Math.atan2(oyuncu.y - boss.y, oyuncu.x - boss.x), p = nokta || [boss.x + Math.cos(a) * 1.1, boss.y + Math.sin(a) * 1.1, 2], c = bilgi(oyuncu).renk;
    vurusIzi.push({ p, o: 1.15, b: 1.35, c: Motor.hex(c), d: .78, on: 1.8, yavas: 1 }); patlat(...p, c, 34, 8, .11); patlat(...p, "#ffffff", 12, 6, .08); isin.push({ x: boss.x, y: boss.y, r: 1.7, o: .9, yer: Motor.hex(c) }); flas = Math.max(flas, .10); cal("patla", .6); cinla(520, 120, .18, 1.1, "triangle");
  }
  // düz vuruş silahının ucu (yüklerken ışık burada toplanır)
  const silahUcu = (v) => Dunya.silahlar(v, v.kare)[0][1], yukluyor = (v) => v.durum === "saldiri" && v.yuk > 0 && !v.yuklu ? Dunya.yukOran(v) : 0;

  // ---- dünyada olanları görüntüye ve sese çevir
  const OLAY = {
    kapiVuruldu() { kapiVur = 1; sars = Math.max(sars, .25); cal("kapi", .5); patlat(KAPI - .4, (R() - .5) * 3, 1 + R() * 2.6, bilgi(boss).renk, 12, 4); },
    kapiKirildi() { const renk = bilgi(boss).renk; sars = 1; flas = .55; cal("kapi", 1.4); cal("patla"); for (let i = 0; i < 90; i++) parca.push({ x: KAPI, y: (R() - .5) * 5, z: R() * 6, vx: 2 + R() * 9, vy: (R() - .5) * 7, vz: R() * 5, o: 1 + R() * 1.2, m: 2, c: i % 4 ? [.36, .26, .22] : Motor.hex(renk), b: .06 + R() * .16, kare: 1 }); duyur("Kapı kırıldı", "İçeri girince hasar açılır", 2600, renk); },
    savasBasladi() { const b = bilgi(boss); perde = .01; duyur(b.ad, b.acik, 3600, b.renk); cal("patla", .9); sars = .5; },
    saldirdi({ no, saldiri }) { const ben = no === oyuncu.no; cal("savur", ben ? 1 : .3); if (ben && !Dunya.duzMu(saldiri)) duyur(bilgi(oyuncu)[saldiri], Dunya.ayar(oyuncu)[saldiri].acik, 1400, bilgi(oyuncu).renk); },
    kayboldu({ no }) { const v = d.kisiler[no]; duman(v.x, v.y); golgeBirak(v); cal("kac", 1.4); },
    isinlandi({ no, x, y }) { const v = d.kisiler[no]; duman(v.x, v.y); for (let i = 1; i < 5; i++) golge.push({ id: v.id, x: x + (v.x - x) * i / 5, y: y + (v.y - y) * i / 5, yaw: Math.atan2(v.y - y, v.x - x), anim: "run", kare: 2 + i, o: .4 + i * .13 }); cal("savur"); },
    bossYandi() { yazi("Yanıyor", boss.x, boss.y, 4.6 * boy(boss), "#ffb52e", 20); },
    bossItildi({ no }) { const v = d.kisiler[no]; isin.push({ x: boss.x, y: boss.y, r: 3, o: .8, yer: [.5, .88, 1] }); patlat((boss.x + v.x) / 2, (boss.y + v.y) / 2, 1.2, "#7fe0ff", 34, 9, .1); yazi("Geri itildi", boss.x, boss.y, 4.6 * boy(boss), "#7fe0ff", 20); sars = Math.max(sars, .7); cal("patla", .8); },
    kubbeAcildi({ no }) { const v = d.kisiler[no]; isin.push({ x: v.x, y: v.y, r: 5, o: 1, yer: [1, .85, .35] }); cal("patla", .7); },
    yarikAcildi() { sars = 1; flas = Math.max(flas, .3); cal("patla", 1.2); },
    kacti({ no, tur }) {
      const v = d.kisiler[no]; cal("kac"); if (tur === "takla") return; const x = v.x, y = v.y;
      if (tur === "sis") { duman(x, y); golgeBirak(v); } else if (tur === "adim") { for (let i = 0; i < 3; i++) alevYak(x + (R() - .5) * .7, y + (R() - .5) * .7, .6, .4); patlat(x, y, .2, "#f2581d", 16, 5); golgeBirak(v); cal("patla", .25); } else { patlat(x, y, .15, "#ffd95a", 18, 5, .05); cal("kapi", .25); }
    },
    icindenGecti() { }, // kamerayı yalnız oyuncu çevirir
    yukDoldu({ no }) { const v = d.kisiler[no], u = silahUcu(v); if (v === oyuncu) { sars = Math.max(sars, .22); cal("vur", .9); } patlat(...u, "#ffffff", 16, 4); vurusIzi.push({ p: u, o: 1, b: .7, c: Motor.hex(bilgi(v).renk), d: 0 }); },
    yukBirakildi({ no, oran, kusursuz }) { const v = d.kisiler[no]; cal("savur", 1 + oran); if (oran >= 1) golgeBirak(v); if (kusursuz && v === oyuncu) { flas = Math.max(flas, .12); yazi("Kusursuz", v.x, v.y, 2.5, "#fff3c4", 20); } },
    kalkanTuttu({ no }) { const v = d.kisiler[no], c = Math.cos(v.yaw), s = Math.sin(v.yaw); yazi("Kalkan", v.x, v.y, 2.4, "#ffd95a", 18); patlat(v.x + c * .8, v.y + s * .8, 1.1, "#ffd95a", 22, 6); sars = Math.max(sars, .4); cal("kapi", .6); },
    mermiAtildi() { cal("kac", .6); },
    mermiCarpti({ no, x, y, z }) { patlat(x, y, z, bilgi(d.kisiler[no]).renk, 10, 4); },
    bossaVuruldu({ no, h, buyuk, ser, arkadan, tur, nokta, kirici }) {
      { const v = d.kisiler[no], yet = tur === "yarik" || tur === "kesik" || v.durum === "saldiri" && !Dunya.duzMu(v.anim) && tur !== "yanma"; if (tur !== "yanma") { const a = Math.atan2(boss.y - v.y, boss.x - v.x), g = (yet ? .34 : .16) * (buyuk ? 1.3 : 1); if (g > sarsil.g) sarsil = { a, g }; } if (v === oyuncu && tur !== "yanma") isabetGoster(yet, h, nokta); }
      if (kirici) { const v = d.kisiler[no]; yazi("Denge kırıcı", boss.x, boss.y, 4.4 * boy(boss), "#ff9a3c", 18); patlat(...(nokta || [boss.x, boss.y, 1.6]), bilgi(v).renk, 24, 7); }
      if (tur === "yanma") { yazi(Math.round(h), boss.x + (R() - .5), boss.y, 3.4 + R() * .6, "#ff9a3c", 13); beyaz.set(boss, .18); return; }
      if (tur === "kesik") { const v = d.kisiler[no], a = kesikAt(bilgi(v).renk), m = 2.1; golge.push({ id: v.id, x: boss.x + Math.cos(a) * m, y: boss.y + Math.sin(a) * m, yaw: a + Math.PI, anim: "attack3", kare: 4.6, o: .8 }); }
      const v = d.kisiler[no], ben = v === oyuncu, z = 1.6 + R() * 1.6, a = Math.atan2(v.y - boss.y, v.x - boss.x); const w = Dunya.ayar(v).vurus || { dur: .045, sars: .12 }, N = nokta || [boss.x + Math.cos(a) * .9, boss.y + Math.sin(a) * .9, z]; beyaz.set(boss, .5); if (nokta) vurusIzi.push({ p: N, o: 1, b: buyuk ? 1.15 : .7, c: Motor.hex(bilgi(v).renk), d: R() * 3 }); patlat(...N, bilgi(v).renk, buyuk ? 22 : 9, buyuk ? 7 : 4); yazi((arkadan ? "Sırttan " : "") + Math.round(h), boss.x, boss.y, z + 1.2, arkadan ? "#ff8a98" : ser ? "#ffd95a" : ben ? "#ffffff" : "#9EA2B3", buyuk ? 26 : ben ? 19 : 14); if (ben) { sars = Math.max(sars, buyuk ? Math.max(.35, w.sars * 2) : w.sars); yavas = w.dur * (buyuk ? 1.8 : 1); if (w.tok) cal("patla", buyuk ? .55 : .25); } cal("vur", ben ? 1 : .35); },
    sersem() { sars = .6; flas = .25; duyur("Dengesi bozuldu", "Şimdi yüklen", 1500, "#ffd95a"); },
    zafer() { sars = 1; flas = .7; cal("patla", 1.3); duyur("Zafer", `${bilgi(boss).ad} yıkıldı`, 6000, "#ffd95a"); },
    yenilgi() { duyur("Yenildiniz", "", 3500, "#ff5468"); },
    canGitti({ no }) { const v = d.kisiler[no]; beyaz.set(v, .6); patlat(v.x, v.y, 1.1, "#ff5468", 10, 4); if (v === oyuncu) { canFlas = 1; sars = Math.max(sars, .5); if (!hamleli()) yavas = .06; } cal("vur", .8); },
    dustu({ no }) { if (no === oyuncu.no) duyur("Düştün", "Birkaç saniye sonra kalkacaksın", 2500, "#ff5468"); },
    iyilesti({ no, h }) { const v = d.kisiler[no]; yazi("+" + Math.round(h), v.x, v.y, 2.2, "#8cf07a", 16); patlat(v.x, v.y, 1, "#8cf07a", 8, 2); },
    ofke() { duyur("Öfkelendi", bilgi(boss).ad, 1600, bilgi(boss).renk); sars = .7; },
    siperTuttu({ no }) { const v = d.kisiler[no]; yazi("Siper", v.x, v.y, 2.3, "#d8e4f2", 17); patlat(v.x, v.y, 1.5, "#868ba4", 14, 4, .09); },
    bossSavurdu({ saldiri }) { const g = hisset(boss.x, boss.y), a = boss.yaw + Math.PI; cal("savur", 1.5 * g); cinla(240, 55, .36, 1.5 * g, "triangle"); sars = Math.max(sars, (saldiri === "bicme3" ? .45 : .3) * g); for (let i = 0; i < 18; i++) { const q = a + (R() - .5) * 1.8, h = 2 + R() * 4; parca.push({ x: boss.x, y: boss.y, z: .1, vx: Math.cos(q) * h, vy: Math.sin(q) * h, vz: .6 + R(), o: .4 + R() * .4, m: .8, c: [.40, .37, .46], b: .10 + R() * .13, kare: 0 }); } },
    bossSaldirdi({ saldiri }) { if (saldiri === "ulti") duyur(bilgi(boss).ulti, bilgi(boss).ad, 1700, bilgi(boss).renk); cal("savur", 1.2); },
    bossVurdu({ saldiri }) { if (hamleli()) { if (saldiri) gumle(.9); sars = Math.max(sars, .9 * hisset(boss.x, boss.y)); return; } sars = Math.max(sars, kis(1.1 - uzaklik(boss, oyuncu) * .05, .3, .9)); cal("patla", .8); },
    // hasardan 0,3 sn önce: tırpan parlar, çınlar. Yerde işaret yoktur
    bossUyardi({ saldiri }) { if (saldiri === "kanat") cinla(140, 420, .34, 1.1, "triangle"); else if (saldiri === "orak") cinla(900, 1500, .22, .6); else cinla(1250, 1900, .3, .8); const S = tirpan(boss); if (S && saldiri !== "kanat" && saldiri !== "orak") vurusIzi.push({ p: S.at(-1)[1], o: 1.1, b: 1.5, c: [.79, .70, 1], d: .4 }); },
    yereCarpti({ x, y, saldiri }) { // silah yere saplanır: toz, taş, çatlak, sarsıntı
      const g = hisset(x, y), n = saldiri === "ultic" ? 70 : 36; sars = Math.max(sars, (saldiri === "ultic" ? 1.15 : .85) * g); gumle(1.1 * g); isin.push({ x, y, r: saldiri === "ultic" ? 4.5 : 2, o: .7, yer: [.62, .56, .74] });
      for (let i = 0; i < n; i++) { const a = R() * TAU, h = 2 + R() * 6; parca.push({ x, y, z: .1, vx: Math.cos(a) * h, vy: Math.sin(a) * h, vz: 2 + R() * 5, o: .5 + R() * .7, m: 1.2, c: i % 4 ? [.30, .27, .36] : [.52, .48, .60], b: .04 + R() * .10, kare: 1 }); } tozHalka(x, y, n / 2);
      for (let i = 0; i < 7; i++) { const a = i * TAU / 7 + R() * .6, u = 1.1 + R() * 1.5; catlak.push({ x, y, a, u, k: (R() - .5) * .9, o: 1 }); }
    },
    dalgaPatladi({ x, y, r }) { gumle(1.2 * hisset(x, y)); tozHalka(x, y, 40); for (let i = 0; i < 3; i++) dalga.push({ x, y, r, t: -i * .07 }); flas = Math.max(flas, .18); sars = Math.max(sars, .8); cal("patla", 1.1); cinla(300, 60, .5, 1.2, "triangle"); for (let i = 0; i < 90; i++) { const a = R() * TAU, h = 5 + R() * 9; parca.push({ x, y, z: .4 + R() * 3, vx: Math.cos(a) * h, vy: Math.sin(a) * h, vz: R() * 3, o: .4 + R() * .6, m: 1, c: PUL[i % 4], b: .05 + R() * .09, kare: i % 3 ? 1 : 0 }); } },
    bulutOldu() { cal("kac", 1.6); cinla(700, 180, .5, .7); pulSac(boss.x, boss.y, 90, 4); },
    buluttanCikti() { cal("savur", 1.2); cinla(220, 760, .3, .8); pulSac(boss.x, boss.y, 70, 5); },
    orakAtildi({ x, y }) { cal("savur", 1); patlat(x, y, 1.3, "#c9b2ff", 8, 4); },
    guveAtildi({ no }) { cinla(1500, 700, .28, no === oyuncu.no ? .9 : .4); pulSac(boss.x, boss.y, 16, 3); if (no === oyuncu.no) duyur("Güveler seni gördü", "Vur düşür, kaç ya da siper al", 1100, "#c9b2ff"); },
    guveOldu({ no, x, y }) { patlat(x, y, 1.25, "#c9b2ff", 26, 6, .09); patlat(x, y, 1.25, "#ff5468", 8, 4); vurusIzi.push({ p: [x, y, 1.25], o: 1, b: .8, c: PUL[0], d: .4, on: 1 }); cal("vur", .7); cinla(1800, 420, .2, .7); if (no === oyuncu.no) { isabetGoster(false); yazi("Güve düştü", x, y, 2.2, "#c9b2ff", 17); } },
    orakKirildi({ x, y }) { patlat(x, y, 1, "#c9b2ff", 22, 6); cal("vur", .6); },
    iskaladi({ no }) { if (no === oyuncu.no) { const v = d.kisiler[no]; yazi("Iska", v.x, v.y, 2.5, "#9EA2B3", 20); } },
    yereIndi() { duyur("Yere indi", "Açık verdi, yüklen", 1500, "#8EC5B2"); gumle(hisset(boss.x, boss.y)); tozHalka(boss.x, boss.y, 30); sars = Math.max(sars, .6 * hisset(boss.x, boss.y)); pulSac(boss.x, boss.y, 40, 3); },
    fazDegisti({ faz }) { duyur(faz === 2 ? "Kanatlar uyandı" : "Ölü Ay doğuyor", bilgi(boss).ad, 2200, "#ff8a98"); flas = .4; sars = 1; cal("patla", 1.3); cinla(90, 520, .9, 1.4, "sawtooth"); pulSac(boss.x, boss.y, 120, 8); },
    yerPatladi({ x, y, r }) { isin.push({ x, y, r, o: 1 }); patlat(x, y, .3, bilgi(boss).renk, 16, 6); sars = Math.max(sars, .25); cal("patla", .35); },
  };

  // ---- adım: tuşlar komut olur, dünya bir adım ilerler
  function oyuncuKomut() { if (durum !== "oyun") return { x: 0, y: 0 }; nisan = nisanBul(); const c = Math.cos(kam.yaw), s = Math.sin(kam.yaw), i = (tus.KeyW || 0) - (tus.KeyS || 0), y = (tus.KeyA || 0) - (tus.KeyD || 0), g = Math.hypot(i, y) || 1; return { x: (c * i - s * y) / g, y: (s * i + c * y) / g, kos: !!tus.ShiftLeft, attack: bas.attack > 0, skill: bas.skill > 0, ulti: bas.ulti > 0, kacis: bas.kacis > 0, basili: !!(tus.fareSol || tus.KeyJ), nisan: nisan.nokta, kilit: kam.kilit }; }
  function nisanBul() { // ekranın ortasındaki nişangâh nereyi gösteriyor
    const ileri = [Math.cos(kam.yaw), Math.sin(kam.yaw)], uzakNokta = { nokta: [oyuncu.x + ileri[0] * 20, oyuncu.y + ileri[1] * 20, 1.35], boss: false }; if (!kam.goz) return uzakNokta;
    const n = Hesap.nisanNoktasi(kam.goz, kam.bakis, Dunya.bossVar(d) ? [...Dunya.vucut(d), ...Dunya.guveler(d).map((g) => Hesap.guveKure(g, .8))] : [], AYAR.nisan.uzak), on = (n.nokta[0] - oyuncu.x) * ileri[0] + (n.nokta[1] - oyuncu.y) * ileri[1]; return on > 1.2 ? n : uzakNokta; // oyuncunun arkasında kalan nokta nişan olmaz
  }
  // Yetenek tuşu: kısa basış hemen atar, basılı tutunca gideceği yer görünür, bırakınca atılır
  const kendine = (a) => a.kubbe || (a.sifa && !a.hasar);
  function yetenekBas(ad) { if (oyuncu.bekle[ad] > 0) { const e = $("y_" + ad); e.classList.remove("bos"); void e.offsetWidth; e.classList.add("bos"); return; } if (kendine(Dunya.ayar(oyuncu)[ad])) bas[ad] = .25; else hazirlik = { ad, t: 0 }; }
  function yetenekBirak(ad) { if (hazirlik?.ad === ad) { bas[ad] = .25; hazirlik = null; } }
  function onizle() {
    if (!hazirlik || hazirlik.t < .13 || durum !== "oyun" || oyuncu.durum === "yatik") return; const a = Dunya.ayar(oyuncu)[hazirlik.ad], p = gor(oyuncu), b = gor(boss), B = Dunya.ayar(boss), renk = Motor.hex(bilgi(oyuncu).renk), gri = [.5, .52, .6], T = nisan?.nokta || [p.x + 9, p.y, 0], q = Math.atan2(T[1] - p.y, T[0] - p.x), var_ = Dunya.bossVar(d), u = var_ ? uzaklik(p, b) : 99, z = .07;
    const serit = (x, y, yon, boy, en, c) => { const i = [Math.cos(yon), Math.sin(yon)], s = [-i[1], i[0]], P = (g, w) => [x + i[0] * g + s[0] * w, y + i[1] * g + s[1] * w, z]; for (const w of [-en, en]) Motor.dortgen(P(0, w - .04), P(boy, w - .04), P(boy, w + .04), P(0, w + .04), c); for (let g = (zaman * 5) % 1.1; g < boy - .3; g += 1.1) for (const w of [-1, 1]) Motor.dortgen(P(g, w * en * .72), P(g + .22, w * en * .72), P(g + .62, 0), P(g + .40, 0), c, .4); const g = boy; Motor.dortgen(P(g, -en), P(g + .6, 0), P(g + .6, 0), P(g, en), c, .7); };
    const halka = (x, y, r, c) => { Motor.halka(x, y, z, r - .07, r, c, 0, TAU, 48, .7); for (let i = 0; i < 8; i++) { const a0 = zaman * .9 + i * TAU / 8; Motor.halka(x, y, z, r - .28, r - .16, c, a0, a0 + .3, 5, .5); } };
    if (a.isinlan) { const tam = u < a.isinlan && Math.abs(aciFark(q, Math.atan2(b.y - p.y, b.x - p.x))) < .5; if (tam) { const m = B.yaricap + .95, x = b.x - Math.cos(b.yaw) * m, y = b.y - Math.sin(b.yaw) * m; halka(x, y, .75, renk); Motor.cizgi([x, y, 0], [x, y, 2.2], .09, renk, true); serit(p.x, p.y, Math.atan2(b.y - p.y, b.x - p.x), Math.max(.8, u - B.yaricap - .6), .28, renk); } else serit(p.x, p.y, q, 4, .45, gri); }
    else if (a.yakala) { halka(p.x, p.y, a.yakala, u < a.yakala ? renk : gri); if (u < a.yakala) halka(b.x, b.y, B.yaricap + .9, renk); }
    else if (a.yarik) serit(p.x, p.y, q, a.yarik.boy, a.yarik.en, renk);
    else if (a.atil) serit(p.x, p.y, q, a.atil[2] + 1.6, .7, renk);
    else if (a.alan) { halka(p.x, p.y, a.alan, u < a.alan ? renk : gri); if (u < a.alan) halka(b.x, b.y, B.yaricap + 1, renk); }
    else if (a.uzak) serit(p.x, p.y, q, 14, .3, renk);
    else serit(p.x, p.y, q, a.menzil || 4, 1.2, renk);
  }
  function dunyaAdim() {
    const komutlar = []; komutlar[oyuncu.no] = oyuncuKomut(); for (const o of Dunya.adim(d, komutlar)) OLAY[o.ad](o);
    for (const t of ["attack", "skill", "ulti", "kacis"]) if (bas[t]) bas[t] = Math.max(0, bas[t] - Dunya.ADIM); // tuş kısa süre hatırlanır
    if (oyuncu.durum === "kacis" || (oyuncu.durum === "saldiri" && oyuncu.kare < .5)) bas[Dunya.duzMu(oyuncu.anim) ? "attack" : oyuncu.anim] = 0;
  }
  let izT = 0; function susAdim(dt) { // oyunu etkilemeyen görüntü: parçacık, sayı, iz, sarsıntı
    if (hazirlik) { hazirlik.t += dt; if (oyuncu.durum === "yatik") hazirlik = null; } zaman += dt; if (d.savas) perde = Math.min(1, perde + dt * 2); kapiVur = Math.max(0, kapiVur - dt * 5); for (const [v, b] of beyaz) beyaz.set(v, Math.max(0, b - dt * (v === boss ? 6 : 4)));
    for (const m of d.mermi) { const L = iz.get(m.no) || []; L.unshift(mermiYeri(m)); if (L.length > 9) L.pop(); iz.set(m.no, L); } for (const no of iz.keys()) if (!d.mermi.some((m) => m.no === no)) iz.delete(no);
    if (boss.durum === "oldu" && erime() < 1 && R() < .6) patlat(boss.x + (R() - .5) * 2, boss.y + (R() - .5) * 2, R() * 4, bilgi(boss).renk, 2, 2);
    for (const v of d.kisiler) if (v.durum === "saldiri") { const a = Dunya.ayar(v)[v.anim], s = a.atil; if (s && v.kare > s[0] - .3 && v.kare < s[1] + .6) { if (v.id === "savasci") alevYak(v.x + (R() - .5) * .5, v.y + (R() - .5) * .5, .7, .7); else if (R() < .7) patlat(v.x, v.y, .3 + R() * 1.4, "#7fe0ff", 2, 1.5); } }
    catlak = catlak.filter((c) => (c.o -= dt * .45) > 0); dalga = dalga.filter((w) => (w.t += dt * 2.2) < 1);
    if (hamleli()) {
      const H = Dunya.ayar(boss).hareket[boss.anim], s = bossSn(boss); ayG += ((/^ulti/.test(boss.anim) && boss.durum === "saldiri" ? 1 : 0) - ayG) * (1 - Math.exp(-dt * 2.6));
      if (boss.gizli) { const n = Math.ceil(dt * 260); for (let i = 0; i < n; i++) { const a = R() * TAU, r = R() * 1.1; parca.push({ x: boss.x + Math.cos(a) * r, y: boss.y + Math.sin(a) * r, z: .3 + R() * 2.8, vx: (R() - .5) * 2, vy: (R() - .5) * 2, vz: R() * 1.6, o: .25 + R() * .5, m: .75, c: PUL[i % 4], b: .06 + R() * .13, kare: i % 4 ? 1 : 0 }); } }
      else if (boss.durum === "saldiri" && (H?.dalga || H?.kaybol) && s < (H.dalga || H.kaybol)) { if (R() < dt * 90) { const a = R() * TAU, r = 2.4 + R() * 2.2, o = .35; parca.push({ x: boss.x + Math.cos(a) * r, y: boss.y + Math.sin(a) * r, z: .5 + R() * 3, vx: -Math.cos(a) * r * .8 / o, vy: -Math.sin(a) * r * .8 / o, vz: 1.2, o, m: .5, c: PUL[i3()], b: .05 + R() * .07 }); } }
      else if (boss.faz > 1 && boss.durum !== "oldu" && R() < dt * 16 * boss.faz) { const a = R() * TAU, r = .5 + R() * 1.4; parca.push({ x: boss.x + Math.cos(a) * r, y: boss.y + Math.sin(a) * r, z: .3 + R() * 3, vx: 0, vy: 0, vz: 1 + R() * 1.6, o: .5 + R() * .5, m: .9, c: boss.faz > 2 ? [1, .33, .41] : PUL[i3()], b: .04 + R() * .05 }); }
      const S = H?.vur && boss.durum === "saldiri" && s > H.vur[0] - .06 && s < H.vur[1] + .05 ? tirpan(boss) : null; tirpanIz = tirpanIz.filter((q) => (q.o -= dt * 5.5) > 0); if (S) tirpanIz.push({ P: [S[1][0], S[1][1], S[2][1]], o: 1, no: boss.saldiriNo });
    }
    for (const v of d.kisiler) {
      const q = yukluyor(v); if (q > 0) { const u = silahUcu(v), c = Motor.hex(bilgi(v).renk); if (R() < dt * (30 + 60 * q)) { const a = R() * TAU, e = R() * 2 - 1, r = .7 + R() * .5, o = .28, p = [Math.cos(a) * r, Math.sin(a) * r, e * r]; parca.push({ x: u[0] + p[0], y: u[1] + p[1], z: Math.max(.1, u[2] + p[2]), vx: -p[0] / o, vy: -p[1] / o, vz: -p[2] / o + 1.2, o, c: R() < .4 ? [1, .97, .85] : c, b: .04 + .05 * q }); } if (v === oyuncu && q >= 1) sars = Math.max(sars, .12); }
      if (v.kirici > 0 && v.durum !== "kacis" && R() < dt * 45) { const [p, u] = Dunya.silahlar({ ...v, anim: Dunya.duzMu(v.anim) ? v.anim : "attack" }, Dunya.duzMu(v.anim) ? v.kare : 0)[0], t = R(); parca.push({ x: p[0] + (u[0] - p[0]) * t, y: p[1] + (u[1] - p[1]) * t, z: p[2] + (u[2] - p[2]) * t, vx: 0, vy: 0, vz: 1.5 + R(), o: .3 + R() * .3, c: [[1, .95, .7], [1, .71, .18], [.95, .35, .11]][i3()], b: .06 + R() * .05 }); }
      if (v.durum === "kacis") { const T = Dunya.ayar(v).kacisTur; if (T === "sis") { izT = (izT || 0) + dt; if (izT > .035) { izT = 0; golgeBirak(v, { o: .75 }); } if (R() < dt * 120) parca.push({ x: v.x + (R() - .5) * .6, y: v.y + (R() - .5) * .6, z: .1 + R() * 1.1, vx: 0, vy: 0, vz: .8 + R(), o: .3 + R() * .3, c: [[.10, .07, .16], [.20, .15, .30], [.31, .24, .44]][i3()], b: .09 + R() * .1, kare: 1 }); } else if (T === "adim" && R() < dt * 36) alevYak(v.x + (R() - .5) * .4, v.y + (R() - .5) * .4, .4, .35); else if (T === "kayma") for (let i = 0; i < 2; i++) patlat(v.x + (R() - .5) * .5, v.y + (R() - .5) * .5, .06, i ? "#ffd95a" : "#868ba4", 1, 3, .05); }
    }
    for (const y of d.yarik) { const n = Math.ceil(y.hiz * dt / .3); for (let i = 0; i < n; i++) { const u = y.yol - i * .3, k = (R() - .5) * y.en * 1.2; alevYak(y.x + Math.cos(y.yaw) * u - Math.sin(y.yaw) * k, y.y + Math.sin(y.yaw) * u + Math.cos(y.yaw) * k, 1.2 + R() * .9, 1.5); } sars = Math.max(sars, .35); }
    if (boss.yanma.sure > 0 && R() < dt * 40) { const a = R() * TAU, q = .3 + R() * .8; parca.push({ x: boss.x + Math.cos(a) * q, y: boss.y + Math.sin(a) * q, z: .4 + R() * 2.8, vx: 0, vy: 0, vz: 3.2 + R() * 2, o: .4 + R() * .4, c: [[1, .95, .7], [1, .71, .18], [.95, .35, .11]][i3()], b: .08 + R() * .09 }); }
    alev = alev.filter((a) => (a.o -= dt / a.omur) > 0); golge = golge.filter((g) => (g.o -= dt * 1.9) > 0); kesik = kesik.filter((k) => (k.o -= dt * 2.6) > 0); vurusIzi = vurusIzi.filter((k) => (k.o -= dt * (k.yavas ? 3.4 : 6)) > 0); sarsil.g *= Math.exp(-dt * 13); toplam.t = Math.max(0, toplam.t - dt);
    isin = isin.filter((b) => (b.o -= dt * 2.6) > 0); parca = parca.filter((p) => { p.o -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vz -= 9 * dt; if (p.z < .04) { p.z = .04; p.vz *= -.35; p.vx *= .7; p.vy *= .7; } return p.o > 0; }); sayi = sayi.filter((p) => { p.o -= dt * 1.25; p.z += dt * 1.1; return p.o > 0; });
    sars = Math.max(0, sars - dt * 2.4); flas *= Math.exp(-dt * 6); canFlas = Math.max(0, canFlas - dt * 1.6);
  }
  const boy = (v) => v.tip === "boss" ? Dunya.ayar(v).olcek : 1, i3 = () => Math.floor(R() * 3), erime = () => boss.durum === "oldu" ? kis((d.sonucT - .8) / 2.4, 0, 1) : 0, kapiAci = () => d.kapi.acik ? 1.85 * (1 - Math.exp(-d.kapi.t * 5)) * (1 + .06 * Math.sin(d.kapi.t * 14) * Math.exp(-d.kapi.t * 3)) : 0;

  // ---- kamera: omuz arkası, boss'a kilitlenebilir
  function kameraAdim(dt) {
    const K = AYAR.kamera, p = gor(oyuncu), b = gor(boss); if (durum === "menu") { const a = .55 * Math.sin(zaman * .4), y = innerWidth > 900 ? .75 : .5; kamBak([p.x + Math.cos(a) * 3.9, p.y + Math.sin(a) * 2.2 - y * .4, 1.5], [p.x, p.y - y, 1.0], 44); return; }
    if (bakis && (kenarX || kenarY)) { fareX += kenarX * K.kenarHiz * dt / K.fare; fareY += kenarY * .35 * K.kenarHiz * dt / K.fare; } kam.fareT = fareX || fareY ? .9 : Math.max(0, (kam.fareT || 0) - dt); // fare oynarken kamerayı yalnız fare çevirir
    kam.yaw -= fareX * K.fare + ((tus.ArrowRight || 0) - (tus.ArrowLeft || 0)) * dt * 2.4; kam.egim = kis(kam.egim + fareY * K.fare + ((tus.ArrowUp || 0) - (tus.ArrowDown || 0)) * dt * 1.3, -.25, 1.1); fareX = fareY = 0; let uzak = K.uzak; const bossta = Dunya.bossVar(d), kilit = bossta && kam.kilit; if (bossta) uzak = Dunya.ayar(boss).kameraUzak || K.kilitUzak;
    if (kilit && !kam.fareT) { const d = uzaklik(p, b), yon = Math.atan2(b.y - p.y + Math.cos(kam.yaw) * K.omuz, b.x - p.x - Math.sin(kam.yaw) * K.omuz); kam.yaw += aciFark(kam.yaw, yon) * (1 - Math.exp(-dt * (kam.sakin > 0 ? 3.2 : d < 2.5 ? 3 : 7))); kam.egim += (.20 - kam.egim) * (1 - Math.exp(-dt * 4)); }
    kam.sakin = Math.max(0, (kam.sakin || 0) - dt); const y = 1 - Math.exp(-dt * (kam.sakin > 0 ? 5 : 16)); // ışınlanınca kamera yetişir, sıçramaz
    if (!kam.hazir) { kam.x = p.x; kam.y = p.y; kam.hazir = true; } kam.x += (p.x - kam.x) * y; kam.y += (p.y - kam.y) * y; const ce = Math.cos(kam.egim), f = [Math.cos(kam.yaw) * ce, Math.sin(kam.yaw) * ce, -Math.sin(kam.egim)], sg = [Math.sin(kam.yaw) * K.omuz, -Math.cos(kam.yaw) * K.omuz], hx = kam.x + sg[0], hy = kam.y + sg[1], g = Math.hypot(f[0], f[1]); const en = kameraUzak(kam.x, kam.y, -f[0] / g, -f[1] / g, uzak * g, arena.engel, d.savas, arena.alan) / g; kam.uzak += (en - kam.uzak) * (1 - Math.exp(-dt * (en < kam.uzak ? 18 : 4)));
    const gz = [hx - f[0] * kam.uzak, hy - f[1] * kam.uzak, Math.max(.35, K.yukseklik - f[2] * kam.uzak)], q = sars * sars * .22; gz[0] += Math.sin(zaman * 61) * q; gz[2] += Math.cos(zaman * 53) * q; const kalk = kam.kalk = (kam.kalk || 0) + ((bossta ? .24 : 0) - (kam.kalk || 0)) * Math.min(1, dt * 3); kamBak(gz, [hx + f[0] * 6 + 0, hy + f[1] * 6, K.yukseklik + f[2] * 6 + kalk * 6], K.aci);
  }
  const kamBak = (g, h, aci) => { kam.goz = g; kam.bakis = Motor.norm([h[0] - g[0], h[1] - g[1], h[2] - g[2]]); Motor.kamera(g, Motor.norm([h[0] - g[0], h[1] - g[1], h[2] - g[2]]), aci); };
  function matris(v) { const sr = v.tip === "boss" ? sarsil.g : 0; let M = Motor.yerMat(v.x + Math.cos(sarsil.a) * sr, v.y + Math.sin(sarsil.a) * sr, 0, v.yaw, boy(v)); const don = (a, h) => { const c = Math.cos(a), s = Math.sin(a); return Motor.carp(Motor.carp(M, new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, h, 1])), new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, -h * s, 0, -h * c, 1])); }; if (v.durum === "kacis" && !Dunya.ayar(v).kacisTur) M = don(TAU * kis((1 - v.sure / Dunya.ayar(v).kacisSure) * 1.12 - .04, 0, 1), .55); if (v.durum === "yatik") { const q = kis((AYAR.oyuncu.kalkma - v.sure) * 4, 0, 1) * kis(v.sure * 2.5, 0, 1); M = don(-1.45 * q, .22); } return M; }  function efektler() {
    onizle(); for (const v0 of d.kisiler) { const q = yukluyor(v0); if (q > 0) { const v = gor(v0), u = silahUcu(v), c = Motor.hex(bilgi(v).renk), dolu = q >= 1, n = dolu ? 1 + .18 * Math.sin(zaman * 34) : 1; Motor.disk(u, (.07 + .17 * q) * n, c, .2, .55); Motor.disk(u, (.03 + .08 * q) * n, [1, .98, .9], .25, .9); if (dolu) Motor.yildiz(u, .55 * n, [1, .98, .9], 4, .10, zaman * 3, .3); } }
    const br = Motor.hex(bilgi(boss).renk), goz = [1, .98, .9], b0 = gor(boss), kapi = d.kapi;
    for (const m of d.mermi) { const c = Motor.hex(bilgi(d.kisiler[m.kim]).renk), [mx, my, mz] = mermiYeri(m); (iz.get(m.no) || []).forEach((q, i) => Motor.disk(q, .15 * (1 - i / 10) * (m.buyuk ? 1.3 : 1), c, -.02 * i, .9)); Motor.disk([mx, my, mz], .12, goz, .1, 1); Motor.yildiz([mx, my, mz], .42, c, 4, .12, zaman * 5, .05); }
    for (const p of parca) Motor.disk([p.x, p.y, p.z], p.b * kis(p.o * 3, 0, 1), p.c, 0, p.kare ? 0 : .8, 1, 0);
    if (hamleli()) for (const b of d.bolge) { const o = b.o; Motor.halka(b.x, b.y, .04, 0, b.r * (.25 + .75 * o), [.03, .01, .07], 0, TAU, 28, .25 + .45 * o); Motor.halka(b.x, b.y, .05, b.r * (.22 + .75 * o), b.r * (.25 + .75 * o), [.62, .52, .86], 0, TAU, 28, .15 + .35 * o); Motor.cizgi([b.x, b.y, 0], [b.x, b.y, 14], .04 + .16 * o * o, [.79, .70, 1], false); } // gökten inenin büyüyen gölgesi
    else for (const b of d.bolge) { Motor.halka(b.x, b.y, .05, b.r * .95, b.r, [1, .25, .3]); Motor.halka(b.x, b.y, .045, 0, b.r * b.o * .95, [.75, .10, .18], 0, TAU, 28, .25); }
    for (const a of alev) { const t = zaman * 9 + a.f, h = a.boy * Math.sin(Math.PI * Math.min(1, a.o * 1.15)) ** .7; for (let i = 0; i < 4; i++) { const z = i / 4, s = Math.sin(t + i * 1.4) * .07 * i; Motor.disk([a.x + s, a.y + s * .6, .08 + h * z], (.26 - .055 * i) * (.5 + a.o * .6), [[.95, .35, .11], [1, .55, .14], [1, .75, .25], [1, .95, .7]][i], .03 * i, .75); } }
    for (const y of d.yarik) { const u = [Math.cos(y.yaw), Math.sin(y.yaw)], p = [y.x + u[0] * y.yol, y.y + u[1] * y.yol]; Motor.cizgi([p[0], p[1], 0], [p[0], p[1], 3.4], 1.1, [1, .55, .14], true, 0); Motor.cizgi([p[0], p[1], 0], [p[0], p[1], 2.6], .5, [1, .95, .7], true, .1); }
    for (const k of kesik) { const w = .30 * k.o ** 1.5; Motor.cizgi(k.a, k.b, w, k.c, false, .5); Motor.cizgi(k.a, k.b, w * .4, [1, 1, 1], false, .55); }
    for (const k of vurusIzi) { Motor.yildiz(k.p, k.b * k.o, [1, .98, .9], 4, .14, k.d, k.on || .6); Motor.yildiz(k.p, k.b * .65 * k.o, k.c, 4, .2, k.d + .8, (k.on || .6) - .05); }
    for (const q of d.kubbe) { const t = gor(d.kisiler[q.no]), son = Math.min(1, q.sure * 2) * (q.sure < 1.5 && Math.sin(zaman * 22) > 0 ? .45 : 1), c = [1, .82, .33]; for (let i = 0; i < 7; i++) { const e = i / 6.6 * Math.PI / 2, r = q.r * Math.cos(e); Motor.halka(t.x, t.y, .05 + q.r * .72 * Math.sin(e), r - (i ? .03 : .13), r, c, 0, TAU, 48, (i ? .30 : .8) * son); } for (let i = 0; i < 14; i++) { const a = i / 14 * TAU + zaman * .25; if (Math.cos(a - kam.yaw) < .15) continue; let o = null; for (let j = 0; j <= 7; j++) { const e = j / 7 * Math.PI / 2, n = [t.x + Math.cos(a) * q.r * Math.cos(e), t.y + Math.sin(a) * q.r * Math.cos(e), .05 + q.r * .72 * Math.sin(e)]; if (o) Motor.cizgi(o, n, .035 * son, c, false); o = n; } } }
    for (const b of isin) { const w = b.r * (hamleli() ? .34 : 1.1) * b.o; if (!b.yer) { Motor.cizgi([b.x, b.y, 0], [b.x, b.y, 14], w, br, false, -.1); Motor.cizgi([b.x, b.y, 0], [b.x, b.y, 14], w * .45, goz, false, .1); } Motor.halka(b.x, b.y, .06, b.r * (1.5 - b.o * .6), b.r * (1.6 - b.o * .5), b.yer || br); }
    if (hamleli()) kraliceCiz(b0); else if (boss.durum === "saldiri") { const a = Dunya.ayar(boss)[boss.anim], q = b0.kare / a.kare[0]; if (q < 1) { const al = a.yaricap ? Math.PI : a.aci * Math.PI / 180, r = a.yaricap || a.menzil, c = [.95, .22, .25]; Motor.halka(b0.x, b0.y, .05, r - .10, r, c, b0.yaw - al, b0.yaw + al, 40, .4); Motor.halka(b0.x, b0.y, .05, r * q - .06, r * q, c, b0.yaw - al, b0.yaw + al, 40, .25); if (al < 3) for (const s of [-1, 1]) { const t = b0.yaw + al * s; Motor.cizgi([b0.x + Math.cos(t) * 1.2, b0.y + Math.sin(t) * 1.2, .05], [b0.x + Math.cos(t) * r, b0.y + Math.sin(t) * r, .05], .09, c, false); } if (q > .55 && q < .85) Motor.yildiz([b0.x, b0.y, 4.4 * boy(boss)], 1.1 * Math.sin((q - .55) / .3 * Math.PI), [1, .85, .6], 4, .08, 0, 2); } }
    for (const k of d.kisiler.map(gor)) if (k.kalkan > 0) for (let i = 0; i < 3; i++) Motor.halka(k.x, k.y, .3 + i * .7, .82 - .2 * Math.abs(i - 1), .86 - .2 * Math.abs(i - 1), [1, .85, .35], zaman * 2 + i, zaman * 2 + i + 4.4, 26);
    if (kam.kilit && Dunya.bossVar(d) && durum === "oyun") { Motor.yildiz([b0.x, b0.y, 2.4 * boy(boss)], .13, [1, 1, 1], 4, .5, zaman, 2.2); }
    if (perde > 0 && !d.sonuc) for (let i = 0; i < 26; i++) { const y = -2.6 + 5.2 * i / 25, h = (3.6 + 1.6 * Math.sin(zaman * 2.3 + i * 1.7)) * perde; Motor.cizgi([KAPI + .6, y, 0], [KAPI + .6, y, h], .05, br); }
    const tc = Motor.hex(arena.toz); for (let i = 0; i < 90; i++) { const a = i * 2.4, r = 1.5 + 13 * ((i * .618) % 1), z = ((i * .37 + zaman * (.05 + .04 * (i % 3))) % 1) * 7; Motor.disk([oyuncu.x * .5 + Math.cos(a + zaman * .05) * r, oyuncu.y * .5 + Math.sin(a + zaman * .05) * r, z], .022 + .02 * (i % 3 === 0), tc, 0, .9, 1, 0); }
  }  // ---- ekran yazıları
  let kat; function arayuz() {
    const { savas, kapi } = d;
    $("bossBar").hidden = !savas || durum !== "oyun"; if (savas) { $("bossAd").textContent = bilgi(boss).ad; $("bossBar").classList.toggle("fazli", hamleli()); $("bossCan").style.transform = `scaleX(${boss.can / boss.canMax})`; $("bossDenge").style.transform = `scaleX(${kis(boss.durum === "sersem" ? 1 : boss.denge, 0, 1)})`; }
    $("nisan").hidden = durum !== "oyun" || !!d.sonuc; $("nisan").classList.toggle("boss", !!nisan?.boss); $("nisan").style.setProperty("--renk", bilgi(oyuncu).renk); $("vazgec").hidden = !hazirlik || hazirlik.t < .13;
    { const q = durum === "oyun" ? yukluyor(oyuncu) : 0, Y = AYAR.yukleme; $("yuk").hidden = q <= 0; $("yuk").style.setProperty("--q", q); $("yuk").classList.toggle("dolu", q >= 1); $("yuk").classList.toggle("tam", q >= 1 && oyuncu.yuk <= Y.sure + Y.kusursuz); }
    $("alt").hidden = durum !== "oyun"; $("takim").replaceChildren(...d.kisiler.map((k) => { const d = document.createElement("div"); d.className = "uye" + (k === oyuncu ? " ben" : "") + (k.durum === "yatik" ? " yatik" : ""); d.innerHTML = `<span></span><i><b></b></i>`; d.firstChild.textContent = bilgi(k).ad; const b = d.querySelector("b"); b.style.transform = `scaleX(${k.can / k.canMax})`; b.style.background = bilgi(k).renk; return d; }));
    for (const a of ["skill", "ulti"]) { const e = $("y_" + a), b = oyuncu.bekle[a], t = Dunya.ayar(oyuncu)[a].bekleme; e.style.setProperty("--dolu", 1 - b / t); e.classList.toggle("hazir", b <= 0); e.querySelector("em").textContent = b > 0 ? Math.ceil(b) : ""; }
    $("toplam").hidden = toplam.t <= 0 || durum !== "oyun"; if (toplam.t > 0) { $("toplam").textContent = Math.round(toplam.h); $("toplam").style.opacity = Math.min(1, toplam.t * 3); $("toplam").style.color = bilgi(oyuncu).renk; }
    { const P = Dunya.ayar(oyuncu), e = $("y_kacis"), b = oyuncu.kacisB; e.style.setProperty("--dolu", 1 - b / (P.kacisSure + P.kacisBekleme)); e.classList.toggle("hazir", b <= 0); }
    const K = Dunya.ayar(oyuncu).kombo, vurus = oyuncu.durum === "saldiri" && K ? K.indexOf(oyuncu.anim) + 1 : oyuncu.komboT > 0 ? oyuncu.komboNo : 0; $("kombo").hidden = !K; [...$("kombo").children].forEach((e, i) => e.classList.toggle("dolu", i < vurus));
    const ip = !kapi.acik && oyuncu.x > -24 ? "Kapıya vur ve kır" : kapi.acik && !savas ? "Arenaya gir" : "", dur = durum === "oyun" && !bakis ? "Devam etmek için ekrana tıkla" : ""; $("ipucu").textContent = durum === "oyun" ? dur || ip : ""; kat ||= $("sayilar"); while (kat.children.length < sayi.length) kat.append(document.createElement("span")); while (kat.children.length > sayi.length) kat.lastChild.remove(); sayi.forEach((s, i) => { const q = Motor.ekrana([s.x + s.dx, s.y, s.z]), e = kat.children[i]; if (!q) { e.style.opacity = 0; return; } e.textContent = s.m; e.style.cssText = `left:${q[0] * 100}%;top:${q[1] * 100}%;color:${s.renk};font-size:${s.boy}px;opacity:${Math.min(1, s.o * 2)}`; });
  }
  function kraliceCiz(b) {
    const H = Dunya.ayar(boss).hareket[boss.anim], s = bossSn(b), sal = boss.durum === "saldiri", P = [.79, .70, 1], ak = [.96, .94, 1];
    // tırpanın izi: silahın gerçekten geçtiği yer
    for (let i = 1; i < tirpanIz.length; i++) { const p = tirpanIz[i - 1], q = tirpanIz[i]; if (p.no !== q.no) continue; const k = q.o; for (let j = 0; j < 2; j++) Motor.dortgen(p.P[j], p.P[j + 1], q.P[j + 1], q.P[j], j ? P : [.46, .30, .78], (j ? .62 : .38) * k * k); Motor.cizgi(p.P[2], q.P[2], .11 * k, ak, false, .05); Motor.cizgi(p.P[1], q.P[1], .05 * k, ak, false, .05); }
    if (sal && H?.vur && s > H.vur[0] - .34 && s < H.vur[1]) { const S = tirpan(b), k = kis((s - H.vur[0] + .34) / .3, 0, 1); if (S) for (const i of [1, 2]) { Motor.cizgi(S[i][0], S[i][1], .10 + .22 * k, P, false, .1); Motor.cizgi(S[i][0], S[i][1], .04 + .08 * k, ak, false, .14); } }
    if (sal && H?.dalga && boss.anim === "kanat" && s < H.dalga) { const k = kis(s / H.dalga, 0, 1); Motor.disk([b.x + Math.cos(b.yaw) * .9, b.y + Math.sin(b.yaw) * .9, 2], .1 + .3 * k * k, P, .4, .35 * k); Motor.disk([b.x + Math.cos(b.yaw) * .9, b.y + Math.sin(b.yaw) * .9, 2], .05 + .16 * k * k, ak, .5, .7 * k); Motor.yildiz([b.x + Math.cos(b.yaw) * .9, b.y + Math.sin(b.yaw) * .9, 2], .3 + 1.5 * k * k, ak, 4, .07, s * 2, .6); }
    for (const c of catlak) { let p = [c.x, c.y, .05], a = c.a; for (let i = 0; i < 4; i++) { const u = c.u / 4, q = [p[0] + Math.cos(a) * u, p[1] + Math.sin(a) * u, .05], w = .09 * (1 - i / 5); Motor.cizgi(p, q, w, [.05, .03, .09], false); if (c.o > .55) Motor.cizgi(p, q, w * .45, P, false, .02); p = q; a += c.k * (i % 2 ? -1 : 1); } }
    for (const w of dalga) if (w.t > 0) { const e = 1 - (1 - w.t) ** 3, r = w.r * e, o = 1 - w.t; Motor.halka(w.x, w.y, .08, Math.max(0, r - .9 * o), r, P, 0, TAU, 56, .8 * o); for (const [z, k] of [[.7, .97], [1.5, .88], [2.4, .72]]) Motor.halka(w.x, w.y, z, Math.max(0, r * k - .18 * o), r * k, ak, 0, TAU, 48, .45 * o); }
    for (const m of d.orak) if (m.tur === "guve") { // kanat çırparak kovalayan güve
      const x = m.on[0] + (m.x - m.on[0]) * ara, y = m.on[1] + (m.y - m.on[1]) * ara, z = 1.25 + .18 * Math.sin(zaman * 9 + m.no), k = .25 + .75 * Math.abs(Math.sin(zaman * 13 + m.no)), i = [Math.cos(m.yon), Math.sin(m.yon)], s = [-i[1], i[0]], n = (g, w, u) => [x + (i[0] * g + s[0] * w) * 2.1, y + (i[1] * g + s[1] * w) * 2.1, z + u * 2.1];
      for (const w of [-1, 1]) { Motor.dortgen(n(.22, 0, 0), n(.34, w * .5 * k, .34), n(-.04, w * .56 * k, .20), n(-.14, 0, 0), P, .9); Motor.dortgen(n(-.04, 0, 0), n(-.08, w * .42 * k, .10), n(-.36, w * .34 * k, -.04), n(-.22, 0, 0), [.46, .30, .78], .9); Motor.disk(n(.12, w * .3 * k, .2), .09, [1, .33, .41], .05, .9); } Motor.cizgi(n(.3, 0, 0), n(-.3, 0, 0), .09, ak, true, .04); for (let j = 1; j < 5; j++) Motor.disk([x - i[0] * j * .3, y - i[1] * j * .3, z - .04 * j], .09 - j * .016, P, 0, .5);
    } else { // dönerek gelen ay orağı
      const x = m.on[0] + (m.x - m.on[0]) * ara, y = m.on[1] + (m.y - m.on[1]) * ara, f = zaman * 15 + m.no, yon = m.yon, r = .82, n = (a, k) => { const u = Math.cos(a) * k, v = Math.sin(a) * k; return [x + u, y + v, 1.05 + (u * Math.sin(yon) - v * Math.cos(yon)) * .75]; }; let o1, o2, o3;
      for (let i = 0; i <= 12; i++) { const q = i / 12, a = f + (q - .5) * 3.7, e = Math.sin(q * Math.PI) ** .7 * .42, p1 = n(a, r), p2 = n(a, r - e), p3 = n(a, r - e * .45); if (o1) { Motor.dortgen(o1, p1, p2, o2, P, .75); Motor.dortgen(o1, p1, p3, o3, ak, .95); } o1 = p1; o2 = p2; o3 = p3; }
      for (let i = 1; i < 5; i++) Motor.halka(x - Math.cos(yon) * i * .34, y - Math.sin(yon) * i * .34, 1.05, r - .10, r - .02, P, yon + Math.PI * .5, yon + Math.PI * 1.5, 12, .34 - i * .07);
    }
    if (ayG > .02) { const c = kam.bakis, p = [b.x + c[0] * 9, b.y + c[1] * 9, 7.6 + 1.2 * ayG], r = 4.6 * ayG; Motor.disk(p, r * 1.22, [.35, .24, .55], 0, .28 * ayG); Motor.disk(p, r * 1.05, ak, .05, .9); Motor.disk(p, r, [.09, .05, .14], .1, .97); for (const [u, v, k] of [[-.35, .25, .2], [.3, -.2, .26], [.1, .5, .12], [-.2, -.45, .15], [.55, .25, .1]]) { const s = [Math.sin(kam.yaw), -Math.cos(kam.yaw)]; Motor.disk([p[0] + s[0] * u * r, p[1] + s[1] * u * r, p[2] + v * r], r * k, [.16, .10, .24], .15, .9); } }
  }
  // Boss'un bulut olurken dağılması ve buluttan toplanması
  const dagilma = () => { if (!hamleli()) return 0; if (boss.gizli) return 1; if (boss.durum !== "saldiri") return 0; const s = bossSn(gor(boss)); return boss.anim === "suzul" ? kis((s - .3) / .34, 0, 1) : boss.anim === "dogus" ? kis(1 - s / .24, 0, 1) : 0; };
  // Hareket değişince eski pozdan yenisine kısa, yumuşak geçiş
  function gecis(g, v) {
    let s = gecisler.get(g); if (!s) gecisler.set(g, s = { anim: v.anim, kare: v.kare, z: zaman, t: 9 }); const sure = g === boss ? .16 : .08;
    if (s.anim !== v.anim || v.kare < s.kare - 4) { s.eski = { anim: s.anim, kare: s.kare }; s.t = 0; } else s.t += Math.max(0, zaman - s.z); s.anim = v.anim; s.kare = v.kare; s.z = zaman; const q = s.t / sure; return q < 1 && s.eski ? { ...s.eski, t: q * q * (3 - 2 * q) } : null;
  }
  // Boss kamerayla oyuncunun arasına girerse seyrekleşir, oyuncu hep görünür
  let sefG = 0; function seffaflik(t) {
    let h = 0; if (kam.goz && durum === "oyun" && !boss.gizli) { const p = gor(oyuncu), b = gor(boss), [gx, gy] = kam.goz, dx = p.x - gx, dy = p.y - gy, u = Math.hypot(dx, dy) || 1, i = ((b.x - gx) * dx + (b.y - gy) * dy) / u, yan = Math.abs((b.x - gx) * dy - (b.y - gy) * dx) / u; if (i > -1.5 && i < u - .4) h = .68 * kis((2.6 - yan) / .9, 0, 1); } return sefG += (h - sefG) * (1 - Math.exp(-t * 9));
  }
  // Göz kırpma: 1-4 arası hazır kapanma adımı (önce üst kanat, sonra alt kanat gözleri); bazen iki kez üst üste. 0: açık
  let sefZ = 0, kirpT = 2, kirpZ = 0; function kirpma() {
    const gecen = zaman - kirpZ; kirpZ = zaman; kirpT -= gecen > 0 && gecen < 1 ? gecen : 0; if (kirpT < -.32) kirpT = R() < .3 ? .1 : .7 + R() * 1.3; const q = -kirpT;
    return q <= 0 ? 0 : q < .06 ? 1 : q < .15 ? 2 : q < .24 ? 3 : q < .32 ? 4 : 0;
  }
  function ciz() {
    const goz = kirpma(), sef = seffaflik(Math.min(.05, Math.max(0, zaman - sefZ))); sefZ = zaman; const kisiL = [...(durum === "menu" ? [oyuncu] : d.kisiler.filter((v) => !v.gizli)), boss].map((g) => { const v = gor(g), al = v.tip === "rol" && Dunya.ayar(v)[v.anim]?.alan; return { veri: Motor.kisiYukle(v.id), anim: v.anim, kare: v.kare + (yukluyor(g) > 0 ? Math.sin(zaman * 47) * .05 * (1 + yukluyor(g)) : 0), M: matris(v), beyaz: beyaz.get(g) || 0, kenar: g === oyuncu ? AYAR.hava.kenar : AYAR.hava.kenar * (g === boss ? .45 : .7), gecis: gecis(g, v), seffaf: g === boss && sef > .03 ? sef : 0, erime: g === boss ? Math.max(erime(), dagilma()) : 0, renk: bilgi(v).renk, uzak: al ? [Dunya.bossVar(d) ? uzaklik(v, gor(boss)) : 4, 1.6] : null, efekt: !(v.tip === "rol" && v.anim === "attack" && Dunya.ayar(v).attack.uzak) && v.durum === "saldiri" }; });
    { const b = kisiL.at(-1), an = b.anim + "_g" + goz; if (VERI[boss.id].h.A[an]) kisiL.push({ ...b, anim: an, ayni: true, efekt: false }); } // kanat gözleri ayrı parça: hangi hareket olursa olsun kırpar
    for (const g of golge.slice(-8)) kisiL.push({ veri: Motor.kisiYukle(g.id), anim: g.anim, kare: g.kare, M: Motor.yerMat(g.x, g.y, 0, g.yaw), beyaz: 0, erime: 1 - g.o * .75, renk: kadro(g.id).renk, uzak: null, efekt: false });
    // hareketli ışıklar: boss'un parıltısı ve yetenekler çevreyi gerçekten aydınlatır (en güçlü 3'ü)
    const isiklar = [], isik = (x, y, z, renk, guc) => isiklar.push([x, y, z, ...(typeof renk === "string" ? Motor.hex(renk) : renk), guc]), bg = gor(boss), hz = hamleli() ? Math.max(0, 1 - boss.tehlike / .4) : boss.durum === "saldiri" ? 1 - Math.min(1, Math.abs(boss.kare - 6) / 6) : 0;
    if (durum === "oyun" && boss.durum !== "oldu") isik(bg.x + Math.cos(bg.yaw) * 2.6, bg.y + Math.sin(bg.yaw) * 2.6, .9, bilgi(boss).renk, 34 + 130 * hz); if (boss.yanma.sure > 0 && boss.durum !== "oldu") isik(bg.x + Math.cos(bg.yaw) * 1.5, bg.y + Math.sin(bg.yaw) * 1.5, 1.6, "#ff8a2c", 150);
    for (const m of d.orak) isik(m.x, m.y, 1.2, "#c9b2ff", m.tur ? 50 : 110); if (ayG > .05) isik(bg.x, bg.y, 6, "#b9a2ff", 420 * ayG); for (const w of dalga) if (w.t > 0) isik(w.x, w.y, 2, "#c9b2ff", 300 * (1 - w.t));
    for (const y of d.yarik) isik(y.x + Math.cos(y.yaw) * y.yol, y.y + Math.sin(y.yaw) * y.yol, 1.6, "#ff8a2c", 420); for (const q of d.kubbe) isik(d.kisiler[q.no].x, d.kisiler[q.no].y, 3, "#ffd95a", 190); for (const b of isin) isik(b.x, b.y, 1.5, b.yer || bilgi(boss).renk, 260 * b.o);
    for (const v of d.kisiler) if (yukluyor(v) > 0) isik(...silahUcu(v), bilgi(v).renk, 40 + 130 * yukluyor(v)); else if (v.durum === "saldiri" && !v.gizli) { const a = Dunya.ayar(v)[v.anim], q = v.kare - a.kare.at(-1), son = v.anim === "attack3" || !Dunya.duzMu(v.anim), g = q > -2 && q < 4 ? 1 - Math.abs(q - .5) / 3.6 : 0; if (g > 0) isik(v.x + Math.cos(v.yaw) * 1.6, v.y + Math.sin(v.yaw) * 1.6, 1.5, bilgi(v).renk, (son ? 260 : 90) * g); }
    Motor.ciz({ isiklar, kisiL, kapi: { aci: kapiAci(), vur: kapiVur, isik: d.kapi.acik ? [] : [[KAPI - 1.6, 0, 3, ...Motor.hex(bilgi(boss).renk), 45]] }, zaman, ek: efektler, can: Math.max(canFlas * .8, oyuncu.can < oyuncu.canMax * .3 && !d.sonuc ? .35 : 0), flas, karanlik: Math.max(karanlik, .22 * ayG) });
  }
  let once = 0; function kare(z) { const t = Math.min(.05, (z - once) / 1000 || 0); once = z; adimla(t); requestAnimationFrame(kare); }
  function adimla(t) {
    if (!oyuncu) return; karanlik = Math.max(0, karanlik - t * 1.6); let dt = t; if (yavas > 0) { yavas -= t; dt = t * .12; }
    birikim += dt; while (birikim >= Dunya.ADIM) { birikim -= Dunya.ADIM; dunyaAdim(); } ara = birikim / Dunya.ADIM;
    susAdim(dt); kameraAdim(t); ciz(); arayuz(); if (d.sonuc && d.sonucT > (d.sonuc === "zafer" ? 6 : 3.5)) menuyeDon();
  }
  function menuyeDon() { document.exitPointerLock?.(); kur(secim, "menu"); }
  // ---- kurulum
  let secim = { rol: "savasci", boss: "kulkral", bot: AYAR.bot.sayi, tohum: 0 }, kurNo = 0;
  async function kur(s, yeni) {
    secim = { ...secim, ...s }; const no = ++kurNo, ar = kadro(secim.boss).arena, dolgu = ["tank", "sifaci", "nisanci", "buyucu", "savasci"].filter((r) => r !== secim.rol).slice(0, secim.bot), roller = [secim.rol, ...dolgu];
    $("yukleniyor").hidden = false; await Promise.all([...new Set([...roller, secim.boss, "arena_" + ar])].map(getir)); if (no !== kurNo) return; if (!arena || arena.id !== ar) arena = Motor.arenaYukle(ar);
    for (const id of [...roller, secim.boss]) { Motor.kisiYukle(id); Dunya.karakterTanit(id, VERI[id].h); } Dunya.arenaTanit(ar, arena);
    d = Dunya.kur({ roller, boss: secim.boss, arena: ar, tohum: secim.tohum || Math.floor(R() * 2 ** 32) }); oyuncu = d.kisiler[0]; boss = d.boss;
    birikim = 0; ara = 1; perde = 0; parca = []; sayi = []; isin = []; alev = []; golge = []; kesik = []; vurusIzi = []; tirpanIz = []; toplam = { h: 0, t: 0 }; sarsil = { a: 0, g: 0 }; dalga = []; catlak = []; ayG = 0; gecisler = new Map(); iz = new Map(); beyaz = new Map(); kapiVur = 0; kam.yaw = 0; kam.egim = AYAR.kamera.egim; kam.hazir = false; kam.kilit = false; kam.goz = null; hazirlik = null; for (const k in bas) bas[k] = 0; tus.fareSol = 0; nisan = null; karanlik = 1; durum = yeni; document.body.dataset.durum = yeni; bakisAc(yeni === "oyun"); $("yukleniyor").hidden = true; for (const a of ["skill", "ulti"]) { $("y_" + a).querySelector("small").textContent = kadro(secim.rol)[a]; $("y_" + a).querySelector("span").textContent = Dunya.ayar(oyuncu)[a].acik; } duyuruT && $("duyuru").classList.remove("acik"); if (yeni === "oyun") duyur(arena.ad, "", 2600);
  }
  function bakisAc(a) { bakis = a; kenarX = kenarY = 0; document.body.dataset.bakis = a ? 1 : 0; }
  function tuslar() {
    const E = { KeyE: "skill", KeyQ: "ulti", Space: "kacis", KeyJ: "attack", KeyK: "skill", KeyL: "ulti" }; addEventListener("keydown", (e) => { if (durum !== "oyun") return; if (e.code === "Tab" || e.code === "Space" || e.code.startsWith("Arrow")) e.preventDefault(); if (e.repeat) return; tus[e.code] = 1; const E_ = E[e.code]; if (E_ === "skill" || E_ === "ulti") yetenekBas(E_); else if (E_) bas[E_] = .25; if (e.code === "Tab" || e.code === "KeyF") kam.kilit = !kam.kilit; if (e.code === "KeyM") menuyeDon(); if (e.code === "Escape") bakisAc(false); }); addEventListener("keyup", (e) => { tus[e.code] = 0; if (E[e.code]) yetenekBirak(E[e.code]); }); addEventListener("blur", () => { bakisAc(false); hazirlik = null; for (const k in tus) tus[k] = 0; });
    const c = $("ekran"); const kilitli = () => document.pointerLockElement === c; let eski = null;
    const kilitle = () => { try { c.requestPointerLock?.()?.catch?.(() => { }); } catch { } };
    c.addEventListener("mousedown", (e) => { if (durum !== "oyun") return; sesAc(); if (!kilitli()) kilitle(); if (!bakis) { bakisAc(true); eski = [e.clientX, e.clientY]; return; } if (e.button === 0) { bas.attack = .25; tus.fareSol = 1; } if (e.button === 2 && hazirlik) { hazirlik = null; cal("kac", .5); } if (e.button === 1) { e.preventDefault(); kam.kilit = !kam.kilit; } }); addEventListener("mouseup", (e) => { if (e.button === 0) tus.fareSol = 0; }); document.addEventListener("pointerlockchange", () => { eski = null; bakisAc(durum === "oyun" && kilitli()); }); c.addEventListener("contextmenu", (e) => e.preventDefault()); addEventListener("mousemove", (e) => {
      if (!bakis) { eski = null; return; } if (kilitli()) { fareX += e.movementX; fareY += e.movementY; return; }
      // imleç kilitlenemiyorsa (bazı pencerelerde izin yok): tuşa basmadan, imlecin yer değiştirmesiyle döner
      const G = AYAR.kamera.serbest, k = (x, n) => { const q = x / n * 2 - 1, p = (Math.abs(q) - .92) / .08; return p > 0 ? Math.sign(q) * Math.min(1, p) : 0; };
      if (eski) { fareX += (e.clientX - eski[0]) * G; fareY += (e.clientY - eski[1]) * G; } eski = [e.clientX, e.clientY]; kenarX = k(e.clientX, innerWidth); kenarY = k(e.clientY, innerHeight);
    });
    document.documentElement.addEventListener("mouseleave", () => { eski = null; kenarX = kenarY = 0; }); // imleç pencereden çıkınca bakış durur
  }  function baslat() { Motor.baslat($("ekran")); tuslar(); const q = new URLSearchParams(location.search); for (const a of ["rol", "boss"]) if (q.get(a)) secim[a] = q.get(a); for (const a of ["bot", "tohum"]) if (q.get(a)) secim[a] = +q.get(a); return kur({}, q.get("basla") ? "oyun" : "menu").then(() => requestAnimationFrame(kare)); }
  return { baslat, kur, sesAc, secim: () => secim, dene: { adimla, tus, bas, kam, set oto(a) { oyuncu.bot = a; }, al: () => ({ bakis, kenarX, d, oyuncu, boss, durum, zaman, arena }) } };
})();
