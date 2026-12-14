// Menü, bitiş ve duraklatma ekranları: düğmeleri oyun.js'e bağlar, özet sayılarını yazar.
const Ekranlar = (() => {
  const $ = (i) => document.getElementById(i), kadro = (id) => KADRO.find((k) => k.id === id), sayi = (n) => Math.round(n).toLocaleString("tr-TR"), yuzde = (n) => "%" + Math.round(n * 100);
  const el = (tur, sinif, yazi) => { const e = document.createElement(tur); if (sinif) e.className = sinif; if (yazi !== undefined) e.textContent = yazi; return e; };
  const hata = (e) => { $("hata").hidden = false; $("hata").textContent = "Bir sorun çıktı: " + (e.message || e); };

  // ---- menü
  const bitmis = (k) => AYAR.hazir[k.tip === "rol" ? "roller" : "bosslar"].includes(k.id);
  const liste = (tip) => KADRO.filter((k) => k.tip === tip).sort((x, y) => bitmis(y) - bitmis(x)), odada = () => OdaEkran.oda(), sec = (k) => odada() ? Baglanti.yolla(k.tip === "rol" ? { t: "rol", rol: k.id } : { t: "boss", id: k.id }) : Oyun.kur({ [k.tip]: k.id }, "menu").catch(hata);
  const simge = (k) => Object.assign(document.createElement("img"), { src: k.tip === "rol" ? Simge.rol(k.id, k.renk) : Simge.boss(k.id, Sahne.gorunus(k.id)), alt: "", draggable: false });
  // Bir seçim: iki ok, seçilenin adı ve simge sırası (bitmişler büyük, taslaklar küçük)
  function secici(yer, tip, secili) {
    const B = $(yer), L = liste(tip), n = L.findIndex((k) => k.id === secili), K = L[n]; B.style.setProperty("--renk", K.renk); B.querySelector("strong").textContent = K.ad; B.querySelector(".taslakMi").hidden = bitmis(K);
    for (const o of B.querySelectorAll(".ok")) o.onclick = () => sec(L[(n + +o.dataset.yon + L.length) % L.length]);
    const S = B.querySelector(".simgeler"); if (!S.children.length) S.append(...L.map((k) => { const b = el("button", bitmis(k) ? "" : "taslak"); b.dataset.id = k.id; b.title = k.ad; b.setAttribute("aria-label", k.ad + (bitmis(k) ? "" : " (taslak)")); b.style.setProperty("--renk", k.renk); b.append(simge(k)); b.onclick = () => sec(k); return b; }));
    for (const b of S.children) b.setAttribute("aria-pressed", b.dataset.id === secili); return K;
  }
  function menu() {
    const O = odada(), yerim = O && OdaEkran.yerim(), s = O ? { rol: yerim?.rol || "savasci", boss: O.boss, zorluk: O.zorluk, bossOl: !!OdaEkran.ben()?.boss } : Oyun.secim(), bossOl = s.bossOl && !!AYAR.bosslar[s.boss]?.hamle, k = secici("mRol", "rol", s.rol), a = AYAR.roller[k.id], satir = (t, ad, m) => { const e = el("div"); e.append(el("kbd", "", t), el("b", "", ad), el("span", "", m)); return e; }, kacis = a.kacisAcik?.split(": ") || ["Takla", "Kaçarken o an hasar almazsın"];
    $("acik").replaceChildren(el("p", "", k.acik), satir("E", k.skill, a.skill.acik), satir("Q", k.ulti, a.ulti.acik), satir("Boşluk", kacis[0], kacis[1][0].toLocaleUpperCase("tr") + kacis[1].slice(1))); if (bossOl) $("acik").replaceChildren(el("p", "", "Boss'u sen yönetiyorsun. Yorulunca yere inersin, o sırada çok hasar alırsın."), ...AYAR.bossOyuncu.tuslar.map(([t, ad]) => satir(t, ad, ""))); $("mRol").classList.toggle("bossta", bossOl); $("bossAcik").textContent = secici("mBoss", "boss", s.boss).acik;
    $("mZor").firstElementChild.replaceChildren(...Object.entries(AYAR.zorluk).map(([id, z]) => { const b = el("button", id, z.ad); b.setAttribute("aria-pressed", id === s.zorluk); b.onclick = () => odada() ? Baglanti.yolla({ t: "zorluk", id }) : Oyun.kur({ zorluk: id }, "menu").catch(hata); return b; })); $("mZor").lastElementChild.textContent = AYAR.zorluk[s.zorluk].acik; const takim = O ? O.yerler.filter((y) => y.tur !== "bos").map((y) => y.rol) : [s.rol, ...Oyun.botRolleri()]; $("takimNot").textContent = bossOl || !takim.length ? "" : Hesap.takimNotu(AYAR, takim);
    $("mOda").hidden = !O; $("menu").classList.toggle("misafir", !!O && !OdaEkran.sahip()); $("geri").textContent = O ? "Odadan çık" : "Geri"; $("basla").disabled = !!O && !OdaEkran.yuklendi(); $("basla").textContent = !O || OdaEkran.sahip() ? $("basla").disabled ? "Yükleniyor" : "Başla" : $("basla").disabled ? "Yükleniyor" : OdaEkran.ben()?.hazir ? "Hazırsın" : "Hazırım";
  }

  // Kısa uyarı: odada bir şey olmadığında (biri hazır değil gibi)
  let uyarT; function uyar(m) { $("takimNot").textContent = m; $("takimNot").classList.add("uyari"); clearTimeout(uyarT); uyarT = setTimeout(() => { $("takimNot").classList.remove("uyari"); if (document.body.dataset.durum === "menu") menu(); }, 3500); }
  // Sahnedeki karakterin adına basınca o yerin rolü seçilir (0: sen)
  const yerKapat = () => document.getElementById("yerSec")?.remove();
  // Odada: kendi yerinde rolünü, oda sahibi boş yerlerde yapay zekayı seçer
  function odaYer(i, e) { const O = odada(), y = O.yerler[i], ben = y?.kisi === O.ben; if (!ben && (!OdaEkran.sahip() || y?.tur === "insan")) return; if (!y) return Baglanti.yolla({ t: "yer", i }); yerSec(i, e, { rol: y.tur === "bos" ? null : y.rol, ben, al: (rol) => Baglanti.yolla(ben ? { t: "rol", rol } : { t: "yer", i, rol }), sil: !ben && O.yerler.length > 1 ? () => Baglanti.yolla({ t: "yer", i, sil: true }) : null }); }
  function yerSec(i, e, oda = null) {
    const acik = $("yerSec")?.dataset.yer === String(i); yerKapat(); if (acik) return; const K = el("div"), q = e.getBoundingClientRect(), ben = oda ? oda.ben : !i, simdi = oda ? oda.rol : i ? Oyun.yerler()[i - 1] : Oyun.secim().rol, L = KADRO.filter((k) => k.tip === "rol").sort((a, b) => bitmis(b) - bitmis(a)); K.id = "yerSec"; K.dataset.yer = i;
    const yerAl = (id) => { yerKapat(); if (oda) return oda.al(id); if (!i) return Oyun.kur({ rol: id }, "menu").catch(hata); const y = Oyun.yerler(); y[i - 1] = id; Oyun.kur({ botlar: y }, "menu").catch(hata); };
    const T = el("p", "rolOzet"), tanit = (k) => T.replaceChildren(el("b", "", k.ad), ` ${k.acik} E: ${AYAR.roller[k.id].skill.acik}. Q: ${AYAR.roller[k.id].ulti.acik}.`);
    K.append(el("p", "", ben ? "Senin rolün" : oda ? "Yapay zekanın rolü" : "Takım arkadaşının rolü")); for (const k of L) { const b = el("button", "sec" + (bitmis(k) ? "" : " taslak"), k.ad); b.style.setProperty("--renk", k.renk); b.setAttribute("aria-pressed", k.id === simdi); b.onclick = () => yerAl(k.id); b.onpointerenter = b.onfocus = () => tanit(k); b.prepend(simge(k)); K.append(b); } if (!ben && oda?.sil) { const b = el("button", "sec bosalt", "Yeri kaldır"); b.onclick = () => { yerKapat(); oda.sil(); }; K.append(b); } if (!ben && simdi) { const b = el("button", "sec bosalt", "Yeri boşalt"); b.onclick = () => yerAl(null); K.append(b); }
    tanit(kadro(simdi || L[0].id)); K.append(T); document.body.append(K); const w = K.offsetWidth, h = K.offsetHeight; K.style.left = Math.min(innerWidth - w - 12, Math.max(12, q.left + q.width / 2 - w / 2)) + "px"; K.style.top = Math.min(innerHeight - h - 12, Math.max(12, q.bottom + 8)) + "px"; K.querySelector("[aria-pressed=true]")?.focus();
  }

  // ---- bitiş
  const hamleAdi = (boss, h) => AYAR.bosslar[boss]?.hamleAd?.[h] || { attack: "düz vuruş", skill: kadro(boss).skill, ulti: kadro(boss).ulti }[h] || "";
  // Role uygun sayılar: herkese hasar, tanka tuttuğu, şifacıya iyileştirdiği, suikastçıya sırttan vuruşu
  function sayilar(s) {
    const b = s.kisiler[s.no], P = AYAR.roller[b.id], L = [["Verdiğin hasar", sayi(b.hasar), s.kisiler.length > 1 ? `takımdaki payın ${yuzde(b.pay)}` : ""]];
    if (b.tutulan > 0 || P.onden) L.push(["Tuttuğun hasar", sayi(b.tutulan)]); if (b.iyilik > 0) L.push(["İyileştirme", sayi(b.iyilik)]); if (P.arkadan > 1) L.push(["Sırttan vuruş", b.sirttan]);
    if (P.yukKare) L.push(["Kusursuz vuruş", b.kusursuz]); L.push(["Düşürdüğün güve", b.guve], ["Düşme", b.dusme]); if (s.sonuc !== "zafer") L.push(["Süre", Ozet.saat(s.sure)]); return L;
  }
  function rekorYazisi(s, r) {
    const z = s.sonuc === "zafer", o = r.onceki, K = r.kayit; if (z) return r.yeni ? o.sure === null ? `İlk zafer, ${K.deneme}. denemede` : `Yeni rekor, eskisi ${Ozet.saat(o.sure)}` : `Rekorun ${Ozet.saat(K.sure)}`;
    if (r.yeni) return `En iyi denemen, önceki ${yuzde(o.kalan)}`; return K.zafer ? `Rekorun ${Ozet.saat(K.sure)}` : K.deneme > 1 ? `${K.deneme}. deneme, en iyin ${yuzde(K.kalan)}` : "İlk deneme";
  }
  function bitti(s, r) {
    const bossta = s.no < 0, z = s.sonuc === "zafer", agda = Oyun.agda(); r ||= { yeni: false, onceki: {}, kayit: null }; const B = kadro(s.boss), E = $("bitis"), h = hamleAdi(s.boss, s.sonVuran), kalan = Math.max(.01, s.kalan);
    E.dataset.sonuc = s.sonuc; E.classList.toggle("rekor", r.yeni); E.style.setProperty("--kalan", z ? 0 : s.kalan); E.style.setProperty("--eniyi", r.onceki.kalan || 0); E.style.setProperty("--boss", B.renk); E.style.setProperty("--ben", kadro(s.kisiler[s.no]?.id || s.boss).renk);
    $("bAd").textContent = bossta ? z ? "Yıkıldın" : "Kazandın" : z ? "Zafer" : s.kisiler.length > 1 ? "Yenildiniz" : "Yenildin"; $("bAlt").textContent = z ? `${B.ad} yıkıldı` : bossta ? "Takım yerde kaldı" : h ? `Son darbe: ${h}` : B.ad;
    $("bAna").textContent = z ? Ozet.saat(s.sure) : yuzde(kalan); $("bAnaAd").textContent = z ? "Süre" : bossta ? "Kalan canın" : "Boss'un kalan canı"; $("bFaz").textContent = z || !AYAR.bosslar[s.boss]?.faz ? `Zorluk: ${AYAR.zorluk[s.zorluk].ad}` : `${AYAR.zorluk[s.zorluk].ad}, ulaşılan faz: ${s.faz} / 3`; $("bRekor").textContent = r.kayit ? rekorYazisi(s, r) : ""; $("bTekrar").firstChild.textContent = agda ? "Odaya dön " : "Tekrar dene "; $("bMenu").firstChild.textContent = agda ? "Odadan çık " : "Menü ";
    $("bSayi").replaceChildren(...(bossta ? [["Süre", Ozet.saat(s.sure)], ["Düşürdüğün", s.kisiler.reduce((t, k) => t + k.dusme, 0)], ["Aldığın hasar", sayi(s.kisiler.reduce((t, k) => t + k.hasar, 0))]] : sayilar(s)).map(([ad, n, alt]) => { const d = el("div"); d.append(el("dt", "", ad), el("dd", "", n)); if (alt) d.append(el("small", "", alt)); return d; }));
    const en = Math.max(...s.kisiler.map((k) => k.pay)) || 1; $("bTakim").hidden = s.kisiler.length < 2; $("bTakim").replaceChildren(...s.kisiler.map((k, i) => { const l = el("li", i === s.no ? "ben" : ""), c = el("i"), b = el("b"); b.style.width = k.pay / en * 100 + "%"; b.style.background = kadro(k.id).renk; c.append(b); l.append(el("span", "", kadro(k.id).ad + (i === s.no ? " (sen)" : "")), c, el("em", "", yuzde(k.pay))); return l; }));
    Sahne.ac(s.sonuc, { adlar: s.adlar, rol: s.kisiler[s.no]?.id || s.kisiler[0].id, boss: s.boss, takim: s.kisiler.map((k) => k.id), ozet: s, eniyi: r.onceki.kalan });
    E.hidden = false; hazirZ = performance.now() + 450; E.focus({ preventScroll: true });
  }
  let hazirZ = 0; // savaştan kalan tıklama ya da tuş ekranı hemen kapatmasın
  const hazir = () => performance.now() > hazirZ, tekrar = () => { if (hazir()) return odada() ? $("dur").hidden && OdaEkran.odayaDon() : Oyun.tekrar().catch(hata); }, menuye = () => { if (hazir()) return odada() ? OdaEkran.cik() : Oyun.menuyeDon().catch(hata); };
  function duraklat(a, agda) { $("dur").hidden = !a; $("dAd").textContent = agda ? "Savaş sürüyor" : "Duraklatıldı"; $("dTekrar").hidden = !!agda; $("dMenu").firstChild.textContent = agda ? "Odadan çık " : "Menü "; if (a) $("dur").focus({ preventScroll: true }); else document.activeElement?.blur?.(); }

  const sesYaz = () => { for (const i of ["gSes", "dSes"]) $(i).textContent = Oyun.sesli() ? "Ses açık" : "Ses kapalı"; };
  const giriseDon = () => { yerKapat(); $("mTus").open = false; Sahne.girisAc(true); $("gTek").focus({ preventScroll: true }); };
  function baslat() {
    Sahne.girisAc(true, true); $("gTek").onclick = () => { Oyun.sesAc(); Sahne.girisAc(false); $("basla").focus({ preventScroll: true }); }; $("geri").onclick = () => odada() ? OdaEkran.cik() : giriseDon(); $("gSes").onclick = $("dSes").onclick = () => { Oyun.sesDegis(); sesYaz(); };
    Object.assign(Oyun.ekran, { bitti, duraklat, kuruldu(yeni) { if (yeni === "menu") { yerKapat(); if (odada()) Sahne.ac("menu", OdaEkran.sahneBilgi()); else { const s = Oyun.secim(), olur = !!AYAR.bosslar[s.boss]?.hamle, bo = olur && s.bossOl; Sahne.ac("menu", { rol: s.rol, boss: s.boss, yer: [s.rol, ...Oyun.yerler()], yerSec, etiket: bo ? [s.rol, ...Oyun.yerler()].map((r) => r ? [kadro(r).ad, "Yapay zeka"] : ["Boş yer", "Rol seç"]) : null, bossEtiket: olur ? [kadro(s.boss).ad, bo ? "Boss sensin, bırak" : "Yapay zeka, boss sen ol", bo] : null, bossSec: () => Oyun.kur({ bossOl: !bo }, "menu").catch(hata) }); } menu(); } else Sahne.kapat(); $("bitis").hidden = $("dur").hidden = true; document.activeElement?.blur?.(); } });
    $("durTuslar").append($("tuslar").cloneNode(true)); $("durTuslar").firstChild.removeAttribute("id");
    $("basla").onclick = () => { if (odada()) { Oyun.sesAc(); return Baglanti.yolla(OdaEkran.sahip() ? { t: "basla", iceride: false } : { t: "hazir", a: !OdaEkran.ben().hazir }); } Oyun.sesAc(); Oyun.kilitle(); Oyun.kur({}, "oyun").catch(hata); }; $("bTekrar").onclick = $("dTekrar").onclick = tekrar; $("bMenu").onclick = $("dMenu").onclick = menuye; $("dDevam").onclick = () => Oyun.duraklatAc(false);
    addEventListener("pointerdown", (e) => { if (!e.target.closest?.("#yerSec, .ekYer")) yerKapat(); }); Sahne.surukle();
    addEventListener("keydown", (e) => {
      if (e.code === "Escape" && document.body.dataset.durum === "menu" && !Sahne.giriste()) { if ($("yerSec")) yerKapat(); else if (!odada()) giriseDon(); }
      if (e.repeat) return; const dur = !$("dur").hidden; if (!dur && $("bitis").hidden || dur && !Oyun.duraklatildi()) return;
      if (["KeyM", "KeyR", "Escape"].includes(e.code)) e.stopImmediatePropagation(); // aynı tuş oyunu yeniden duraklatmasın
      if (e.code === "Space" && !dur && !hazir()) e.preventDefault(); if (e.code === "KeyM") menuye(); else if (e.code === "KeyR") tekrar(); else if (e.code === "Enter" && !(e.target instanceof HTMLButtonElement)) { e.preventDefault(); dur ? Oyun.duraklatAc(false) : tekrar(); } else if (e.code === "Escape" && dur) Oyun.duraklatAc(false);
    });
    return Oyun.baslat().then(() => { sesYaz(); OdaEkran.baslat(); }).catch(hata);
  }
  return { baslat, bitti, duraklat, menuYaz: menu, odaYer, yerKapat, uyar };
})();
