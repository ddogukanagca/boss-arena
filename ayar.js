// Bütün sayılar burada: oyunu değiştirmek için önce buraya bak.
const AYAR = {
  goruntu: { satir: 432 },                       // küçüldükçe pikseller büyür (270 çok iri, 540 ince)
  kamera: { uzak: 4.5, kilitUzak: 5.2, yukseklik: 1.7, omuz: .55, egim: .22, fare: .0024, serbest: 1.5, kenarHiz: 2.6, aci: 58 },
  oyuncu: { can: 100, hiz: 5.2, kosuHiz: 7.4, donus: 14, kacisHiz: 9.5, kacisSure: .55, dokunulmaz: .40, kacisBekleme: .25, yaricap: .45, kalkma: 7 },
  // Yükleme: düz vuruş tuşu basılı kalırsa silah hazırlık karesinde (yukKare) bekler. esik: bundan kısa basış sayılmaz; sure: tam dolma; kusursuz: dolunca bu kadar süre içinde bırakmanın ödülü
  yukleme: { esik: .15, sure: .8, enCok: 2.4, hasar: 2.2, denge: 2.8, kusursuz: .15, odul: 1.15, hiz: 1.8, pay: .15 },
  roller: {
    // kacisTur: boşluk tuşu. adim: sonraki düz vuruş dengeyi 'kirici' kat kırar; kayma: önden gelen hasar 'onden' katına iner; sis: boss'un içinden geçer; yazmıyorsa takla
    // tempo: düz vuruşun baştan sona değişmeyen hızı (küçük = yavaş); vurus.tok: isabette tok ses
    // pay: parlayan izin silahtan ne kadar taştığı (o da vurur); agir: düz vuruşta hazırlık hızı (küçük = ağır); vurus: isabette takılma ve sarsıntı; yanas: boss'a ne kadar sokulur
    // hasar: vuruş başına; kare: isabet anları; menzil: yakın, uzak: mermi, alan: çevresi; iptal: isabetten kaç kare sonra sonraki vuruşa geçilir
    // atil: [başlangıç karesi, bitiş karesi, kaç birim ileri]; denge: boss'un dengesini kaç kat kırar; acik: ekranda yazan açıklama
    savasci: { kacisTur: "adim", kacisHiz: 10.5, kacisSure: .42, kacisBekleme: .55, dokunulmaz: .36, kirici: { sure: 1.6, kat: 3 }, kacisAcik: "Zırhlı adım: ardından gelen düz vuruş dengeyi 3 kat kırar", yukKare: [2.4, 1.2, 2], agir: .8, vurus: { dur: .08, sars: .24, tok: true }, yanas: .95, kombo: ["attack", "attack2", "attack3"],
      attack: { hasar: 46, kare: [4.5], menzil: 3.3, iptal: 2, pay: .25 }, attack2: { hasar: 48, kare: [3.5], menzil: 3.3, iptal: 2, pay: .25 }, attack3: { hasar: 36, sonHasar: 82, kare: [5, 17], pencere: [[3.5, 10], [15.5, 18.5]], menzil: 3.6, denge: 1.6, pay: .35, iptal: 5.5 },
      skill: { acik: "Öne atıl, boss'u 4 sn yak", hasar: 36, kare: [5, 9], menzil: 3.6, bekleme: 6, atil: [3.4, 5, 4], pay: .3, yanma: { sure: 4, hasar: 8 } },
      ulti: { acik: "Yeri yar, ateş ileri yürüsün", hasar: 110, kare: [10.5], menzil: 4.4, pay: 1.2, bekleme: 22, yarik: { hasar: 175, boy: 13, en: 1.1, hiz: 20 }, yanma: { sure: 4, hasar: 8 } } },
    tank: { kacisTur: "kayma", kacisHiz: 8.2, kacisSure: .6, kacisBekleme: .45, dokunulmaz: .34, onden: { sure: 1.1, kat: .3 }, kacisAcik: "Kalkanla kayma: kısa süre önden çok az hasar alır", yukKare: [3.8, 2.5, 4.8], can: 170, hiz: 4.5, tempo: .78, vurus: { dur: 0, sars: .3, tok: true }, yanas: .45, kombo: ["attack", "attack2", "attack3"],
      attack: { hasar: 34, kare: [7], pencere: [[5, 9]], menzil: 2.9, iptal: 3.2, pay: .25 }, attack2: { hasar: 29, kare: [5.4], pencere: [[3.6, 7.4]], menzil: 2.9, iptal: 2.9, denge: 2, pay: .45 }, attack3: { hasar: 64, kare: [10.2], pencere: [[8.2, 12.2]], menzil: 3.2, denge: 2, pay: .5 },
      skill: { acik: "Kalkanla hücum, boss'u geri it", hasar: 50, kare: [6], menzil: 3.4, bekleme: 6, atil: [4, 5.6, 5], pay: .85, denge: 4, it: 9 },
      ulti: { acik: "Çevrende kubbe: 6 sn az hasar", hasar: 60, kare: [6.5], alan: 4.5, bekleme: 24, kubbe: { sure: 6, r: 5 } } },
    suikastci: { kacisTur: "sis", kacisHiz: 19, kacisSure: .34, kacisBekleme: 1.1, dokunulmaz: .38, kacisAcik: "Sis atılımı: boss'un içinden geçip arkasına çıkar", yukKare: [1.2, .8, 2], can: 80, hiz: 6, arkadan: 1.25, yanas: .6, kombo: ["attack", "attack2", "attack3"], // arkadan: sırttan vurunca hasar katı
      attack: { hasar: 17, kare: [2.6], menzil: 2.7, iptal: 1.2, pay: .3 }, attack2: { hasar: 17, kare: [2.4], menzil: 2.7, iptal: 1.2, pay: .3 }, attack3: { hasar: 22, kare: [4.4, 5], menzil: 3, pay: .55 },
      skill: { acik: "Boss'un arkasına ışınlan, sapla", hasar: 85, kare: [6.2], menzil: 3.6, pay: .4, bekleme: 6, gizli: [2.4, 4.1], isinlan: 11 },
      ulti: { acik: "Kaybol, her yandan 8 kesik at", hasar: 18, sonHasar: 90, kare: [4, 5, 6, 7, 8, 9, 10, 11, 13.2], menzil: 4, pay: .9, bekleme: 22, gizli: [3, 12.2], yakala: 9 } },
    nisanci: { can: 85, attack: { hasar: 30, kare: [5.4], uzak: 26 }, skill: { acik: "Dört oku birden at", hasar: 24, kare: [6.2, 6.5, 6.8, 7.1], uzak: 26, bekleme: 6 }, ulti: { acik: "Boss'un üstüne ok yağdır", hasar: 48, kare: [11, 12, 13, 14, 15], alan: 16, bekleme: 22 } },
    buyucu: { can: 75, attack: { hasar: 32, kare: [5], uzak: 22 }, skill: { acik: "Boss'un altından buz çıkar", hasar: 42, kare: [6.5, 7.6], alan: 14, bekleme: 7 }, ulti: { acik: "Tek büyük patlama", hasar: 230, kare: [11.6], alan: 16, bekleme: 24 } },
    sifaci: { can: 85, attack: { hasar: 24, kare: [5], uzak: 22 }, skill: { acik: "Yakındaki takımı iyileştir", sifa: 35, kare: [6], bekleme: 9 }, ulti: { acik: "Takımı iyileştir, düşeni kaldır", sifa: 80, kaldir: true, kare: [10.5], bekleme: 28 } },
    cagirici: { can: 85, attack: { hasar: 27, kare: [5], uzak: 22 }, skill: { acik: "Ruhlar boss'a üç kez vurur", hasar: 34, kare: [7, 9, 11], alan: 14, bekleme: 8 }, ulti: { acik: "Büyük ruhu çağır, üç vuruş", hasar: 72, kare: [11.5, 13, 14.5], alan: 15, bekleme: 24 } },
    kesis: { hiz: 5.8, attack: { hasar: 18, kare: [2.9, 5.5], menzil: 2.7 }, skill: { acik: "Dört hızlı darbe", hasar: 26, kare: [4.5, 6, 7.4, 9], menzil: 3.3, bekleme: 6 }, ulti: { acik: "Altı darbelik seri", hasar: 30, kare: [7, 8, 9, 10, 11, 13.5], menzil: 3.8, bekleme: 22 } },
    simyaci: { can: 90, attack: { hasar: 29, kare: [5], uzak: 18 }, skill: { acik: "Önünü üç kez alevle yak", hasar: 30, kare: [6, 8, 10], menzil: 4.6, bekleme: 7 }, ulti: { acik: "Boss'un altında üç patlama", hasar: 70, kare: [10, 12, 14], alan: 15, bekleme: 24 } },
    ozan: { can: 90, attack: { hasar: 24, kare: [5], uzak: 20 }, skill: { acik: "Yakına vur, takımı iyileştir", hasar: 30, sifa: 14, kare: [6, 9], menzil: 5, bekleme: 8 }, ulti: { acik: "İki büyük dalga ve iyileştirme", hasar: 60, sifa: 25, kare: [10, 13], uzak: 24, bekleme: 24 } },
  },
  // uzak: öteki boss'lar uzakta duran oyuncunun altına patlama bırakır (mesafe, kaç saniyede bir)
  boss: { uzak: { mesafe: 7, bekle: [3.2], yaricap: 1.7, sure: .95, hasar: 20 }, can: 7000, denge: 1150, hiz: 2.7, donus: 2.6, yaricap: 1.35, yakin: 3.6, kenar: 4.4, ofkeEsik: .5,
    attack: { hasar: 24, kare: [7.2], menzil: 5.4, aci: 58 }, skill: { hasar: 28, kare: [8, 10], menzil: 8.5, aci: 30 }, ulti: { hasar: 34, kare: [7], yaricap: 4.8, yagmur: [9, 11, 13, 15, 17], yagmurYaricap: 1.7 } },
  // Boss'a özel: olcek boyunu ve menzillerini büyütür (1 = 4,4 birim), kameraUzak: kilitliyken kamera mesafesi, siperKes: kaç birimden uzun saldırıyı siper durdurur
  bosslar: { kralice: { can: 10500, olcek: 1.18, yaricap: 1, yakin: 3.2, kameraUzak: 6.6, hiz: 3.1, donus: 3.2,
    // faz: bu can oranlarının altında sonraki faza geçer; dizilerde sıra faz 1, 2, 3 içindir
    faz: { esik: [.66, .33], hiz: [1, 1.07, 1.14], alinan: [1, 1.08, 1.15], bekle: [1, .8, .6] }, durak: .09, // durak: vuruşu değince boss kaç saniye takılır
    // takim: oyuncu sayısına göre (1, 2, 3, 4 kişi). can ve denge: kat, sik: hamleler arası bekleme katı
    takim: { can: [.55, .78, 1, 1.5], denge: [1, 1.5, 2, 2.6], sik: [1, .85, .7, .55] },
    // sersem: sure; art: her sersemlemeden sonra denge bu katla zorlaşır; koruma: ayılınca bu kadar saniye denge dolmaz
    sersem: { sure: 2.8, art: 1.35, koruma: 5 },
    // baski: son saniyelerde canının bu oranı kadar hasar yerse beklemeden karşılık verir
    baski: { oran: .045, sonme: .02 },
    // Hareketler (saniye). vur: tırpanın kestiği aralık; dalga: çevreye patlama anı; firlat: orakların çıkışı; don: o ana kadar hedefe döner; atil: [baş, son, en çok kaç birim]; kes: zincirde sonrakine geçiş; itme: savurma
    // uzak: bu mesafeden uzakta 'bekle' saniye (faz faz) kalana, boss ne yapıyor olursa olsun kanat gözlerinden güveler gönderir
    uzak: { mesafe: 6.5, bekle: [2.2, 1.8, 1.5], sayi: [3, 3, 4], hiz: 4.6, donus: 1.7, omur: 6, hasar: 15, yaricap: .6 },
    hareket: {
      bicme1: { vur: [.95, 1.17], hasar: 24, don: .90, atil: [.89, 1.10, 3.4], kes: 1.48 },
      bicme2: { vur: [.56, .76], hasar: 22, don: .52, atil: [.53, .72, 2.4], kes: 1.06 },
      bicme3: { vur: [.72, 1.22], hasar: 30, don: .64, atil: [.70, 1.1, 2.6], itme: 8, kes: 1.9 },
      kanat: { dalga: 1.26, yaricap: 5, hasar: 25, itme: 16 },
      orak: { firlat: [1.08, 1.16, 1.24], hasar: 18, don: 1 },
      suzul: { kaybol: .70, bulut: .6, uzak: 2.7 },
      dogus: { vur: [.62, .82], yer: .79, hasar: 34, don: .52, atil: [.58, .76, 1.4], kes: 1.44 },
      ulti: {}, ultib: { sure: 3.2, isin: { ara: [.42, .36, .3], yaricap: 1.7, sure: 1, hasar: 22 } }, ultic: { dalga: .81, yer: .81, yaricap: 6, hasar: 34, itme: 13 },
    },
    orak: { hiz: 10.5, yaricap: .7, aci: .85 },
    // Hamleler: sira her faz için art arda gelen hareketler; pay: seçilme ağırlığı [yakında], [uzakta]; yorgun: yere inmeye ne kadar yaklaştırır
    hamle: {
      bicme: { sira: [["bicme1", "bicme2"], ["bicme1", "bicme2", "bicme3"], ["bicme1", "bicme2", "bicme3"]], yakin: [6, 5, 4], uzak: [1.5, 1, 1], yorgun: 1.5 },
      kanat: { sira: [["kanat"], ["kanat"], ["kanat", "orak"]], yakin: [2.5, 2.5, 2.5], uzak: [0, 0, 0], yorgun: 1 },
      orak: { sira: [["orak"], ["orak", "orak"], ["orak", "suzul", "dogus"]], yakin: [1, 1, 1], uzak: [5, 4, 4], yorgun: 1 },
      suzul: { sira: [["suzul", "dogus"], ["suzul", "dogus", "bicme2"], ["suzul", "dogus", "suzul", "dogus"]], yakin: [0, 2, 2.5], uzak: [0, 5, 5], yorgun: 1.5 },
      ulti: { sira: [["ulti", "ultib", "ultic"], ["ulti", "ultib", "ultic"], ["ulti", "ultib", "ultic"]], yakin: [0, 0, 0], uzak: [0, 0, 0], yorgun: 9, bekleme: [26, 22, 18] },
    },
    // yere iner, açık verir: esik kadar yorulunca (faz faz); hasar ve denge: o sırada alınan kat
    yerde: { esik: [2, 3, 4], sure: 2.6, hasar: 1.3, denge: 1.2 } } },
  // Nişan. yardim: düz vuruş nişangâha kaç derece yakınsa boss'a döner; okPay: okun boss'a değme payı; okHiz: birim/sn
  nisan: { yardim: 3, okPay: .15, okHiz: 26, uzak: 26 },
  // Karanlık hava: hepsi çarpan. ortam: gölgedeki ışık, gunes: ay/güneş, gok ve sis: arka plan, yerSis: yerde gezen sis (0-1)
  hava: { ortam: .48, gunes: .85, gok: .5, sis: .42, yerSis: .3, kenar: .5, doygun: 1.1 }, // doygun: renk canlılığı; bir arena bunları kendi verisindeki hava ile değiştirebilir
  kapi: { can: 120 },
  bot: { sayi: 3 },
};
if (typeof module !== "undefined") module.exports = AYAR;
