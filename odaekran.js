// Birlikte oynama ekranı: ad ve kod girişi, oda (menünün aynı sahnesinde), savaş sırasında bağlantı yazısı. Sunucuyla baglanti.js konuşur.
const OdaEkran = (() => {
  const $ = (i) => document.getElementById(i), AD = "boss-arena-ad"; let oda = null, kurulan = "", hazirYuk = false, bitiste = false;
  const ben = () => oda?.kisiler.find((k) => k.no === oda.ben), sahip = () => !!oda && oda.sahip === oda.ben, kisi = (no) => oda.kisiler.find((k) => k.no === no), yerim = () => oda.yerler.find((y) => y.kisi === oda.ben);
  const mesaj = (m, hata) => { $("oMesaj").textContent = m || ""; $("oMesaj").classList.toggle("hatali", !!hata); }, adAl = () => { const a = $("oAd").value.trim() || "Oyuncu"; try { localStorage.setItem(AD, a); } catch { } return a; };
  const kilitle = (a) => { for (const i of ["oKur", "oGir", "oKod", "oAd"]) $(i).disabled = a; };
  function ac(kod = "") { if (!Baglanti.var_()) return; $("birlikte").hidden = false; document.body.classList.add("birlikte"); try { $("oAd").value ||= localStorage.getItem(AD) || ""; } catch { } if (kod) $("oKod").value = kod; mesaj(""); kilitle(false); ($("oAd").value ? kod ? $("oGir") : $("oKod") : $("oAd")).focus(); }
  function kapat() { if (Baglanti.bilgi().hal !== "bos" && !oda) Baglanti.cik(); $("birlikte").hidden = true; document.body.classList.remove("birlikte"); $("gBirlikte").focus(); }

  // Menü sahnesinin etiketleri: kim, hangi rol, hazır mı
  const rolAd = (r) => KADRO.find((k) => k.id === r).ad;
  function sahneBilgi() {
    const bk = oda.kisiler.find((k) => k.boss), ekle = sahip() && oda.yerler.length < AYAR.ag.enCok, Y = oda.yerler.map((y) => y.tur === "bos" ? null : y.rol), bossAdi = KADRO.find((k) => k.id === oda.boss).ad;
    const etiket = oda.yerler.map((y) => { if (y.tur === "bos") return ["Boş yer", sahip() ? "Yapay zeka koy" : "Oyuncu bekleniyor"]; if (y.tur === "bot") return [rolAd(y.rol), "Yapay zeka"]; const k = kisi(y.kisi); return [k.ad, rolAd(y.rol) + (!k.bagli ? ", bağlantısı koptu" : k.no === oda.sahip ? ", oda sahibi" : k.hazir ? ", hazır" : ", hazırlanıyor"), k.bagli && (k.hazir || k.no === oda.sahip) ? "#8EC5B2" : ""]; });
    if (ekle) { Y.push(null); etiket.push(["Yer ekle", `${oda.yerler.length} / ${AYAR.ag.enCok}`]); }
    return { rol: Y[0], boss: oda.boss, yer: Y, etiket, yerSec: Ekranlar.odaYer, bossEtiket: [bk ? bk.ad : bossAdi, bk ? bk === ben() ? "Boss sensin, bırak" : "Boss'u yönetiyor" : AYAR.bosslar[oda.boss]?.hamle ? "Yapay zeka, boss sen ol" : "Yapay zeka", bk === ben() && !!bk], bossSec: () => Baglanti.yolla({ t: "bossOl", a: !ben().boss }) };
  }
  // Oda değişince: yeni karakterler iner, sahne ve soldaki menü yenilenir
  async function ciz() {
    if (!oda || oda.durum === "savas" || bitiste) return; const roller = oda.yerler.filter((y) => y.tur !== "bos").map((y) => y.rol), imza = [oda.boss, ...roller].join(), M = { roller: roller.length ? roller : ["savasci"], boss: oda.boss, zorluk: oda.zorluk };
    if (imza !== kurulan || Oyun.durum() !== "menu" || Oyun.agda()) { hazirYuk = false; kurulan = imza; Ekranlar.menuYaz(); try { await Oyun.odaKur(M); } catch (e) { kurulan = ""; mesaj("Karakterler indirilemedi."); return; } if (imza !== kurulan) return; hazirYuk = true; Ekranlar.menuYaz(); } else { if (hazirYuk) Sahne.ac("menu", sahneBilgi()); Ekranlar.menuYaz(); } // hâlâ iniyorsa sahneyi inince açılan kurar
  }
  function kapandi(m) { const vardi = !!oda; oda = null; kurulan = ""; bitiste = false; document.body.classList.remove("odada"); kilitle(false); $("agDurum").hidden = true; if (vardi) Oyun.menuyeDon().then(() => { Sahne.girisAc(true, true); if (m) { ac(); mesaj(m, true); } }); else mesaj(m, true); }
  function cik() { Baglanti.cik(); }
  // Savaş sırasında bağlantı durumu: iyi iken yalnız küçük gecikme sayısı
  function durumYaz() { const E = $("agDurum"), b = Baglanti.bilgi(); if (!Oyun.agda() || Oyun.durum() !== "oyun") { E.hidden = !(oda && b.hal === "yeniden"); if (!E.hidden) E.textContent = "Bağlantı koptu, yeniden bağlanılıyor"; return; } E.hidden = false; const kotu = b.hal !== "acik" || b.sessiz > 1200; E.classList.toggle("kotu", kotu); E.textContent = b.hal !== "acik" ? "Bağlantı koptu, yeniden bağlanılıyor" : kotu ? "Sunucudan ses gelmiyor, bekleniyor" : `Gecikme ${b.rtt} ms`; }
  async function kopyala(m, dugme) { try { await navigator.clipboard.writeText(m); } catch { const a = document.createElement("textarea"); a.value = m; document.body.append(a); a.select(); document.execCommand("copy"); a.remove(); } const e = dugme.textContent; dugme.textContent = "Kopyalandı"; setTimeout(() => { dugme.textContent = e; }, 1400); }

  function baslat() {
    if (!Baglanti.var_()) { $("gBirlikte").disabled = true; const s = document.createElement("small"); s.textContent = "hazırlanıyor"; $("gBirlikte").append(s); return; }
    Object.assign(Baglanti.dinle, {
      oda(m) { const ilk = !oda; oda = m; if (ilk) { $("birlikte").hidden = true; document.body.classList.remove("birlikte"); document.body.classList.add("odada"); Sahne.girisAc(false); $("odaKod").textContent = m.kod; } ciz(); },
      basla(m) { bitiste = false; Ekranlar.yerKapat(); Oyun.sesAc(); Oyun.kurAg(m).catch(() => { }); }, bitti(o) { bitiste = true; kurulan = ""; Oyun.agBitir(o); },
      hata(m) { Ekranlar.uyar(m); }, koptu: kapandi, durum(h) { if (!oda) mesaj({ baglaniyor: "Bağlanıyor", uyaniyor: "Sunucu uyanıyor, bu bir dakika sürebilir", acik: "Odaya giriliyor" }[h]); kilitle(h !== "bos"); },
    });
    $("gBirlikte").onclick = () => { Oyun.sesAc(); ac(); }; $("oVazgec").onclick = kapat; $("oKur").onclick = () => { Oyun.sesAc(); Baglanti.kur(adAl()); };
    $("birlikte").onsubmit = (e) => { e.preventDefault(); const k = $("oKod").value.trim().toUpperCase(); if (k.length !== 5) { mesaj("Oda kodu 5 harf ya da rakamdır.", true); $("oKod").focus(); return; } Oyun.sesAc(); Baglanti.gir(k, adAl()); }; $("oKod").oninput = () => { $("oKod").value = $("oKod").value.toUpperCase().replace(/[^A-Z0-9]/g, ""); };
    $("odaKopya").onclick = () => kopyala(oda.kod, $("odaKopya")); $("odaLink").onclick = () => kopyala(location.origin + location.pathname + "?oda=" + oda.kod, $("odaLink")); setInterval(durumYaz, 400);
    const q = new URLSearchParams(location.search).get("oda"); if (Baglanti.geriDon()) { document.body.classList.add("birlikte"); $("birlikte").hidden = false; mesaj("Odana geri dönülüyor"); } else if (q) ac(q.toUpperCase().slice(0, 5));
  }
  return { baslat, oda: () => oda, ben, sahip, yerim, yuklendi: () => hazirYuk, sahneBilgi, cik, odayaDon() { bitiste = false; kurulan = ""; return ciz(); } };
})();
