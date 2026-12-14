// Bütün sayılar burada: oyunu değiştirmek için önce buraya bak.
const AYAR = {
  goruntu: { satir: 432 },                       // küçüldükçe pikseller büyür (270 çok iri, 540 ince)
  kamera: { uzak: 4.5, kilitUzak: 5.2, yukseklik: 1.7, omuz: .55, egim: .22, fare: .0024, serbest: 1.5, kenarHiz: 2.6, aci: 58 },
  oyuncu: { can: 100, hiz: 5.2, kosuHiz: 7.4, donus: 14, kacisHiz: 9.5, kacisSure: .55, dokunulmaz: .40, kacisBekleme: .25, yaricap: .45, kalkma: [8, 14, 22], duzTempo: .92 }, // kalkma: 1., 2., 3. ve sonraki düşüşlerde kaç saniye yerde kalınır; duzTempo: bütün düz vuruşların hızı
  // Vurulunca: kilit: kıpırdayamadığın süre; sure: bu kadar saniye yeni hasar almazsın (yediğinden belirgin ağır bir vuruş yine geçer: agir kat); tur: aynı türden (güve, ışın, orak) gelenlere karşı daha uzun koruma
  koruma: { kilit: .28, sure: .4, agir: 1.25, tur: { guve: .7, ulti: 1, orak: .5 } },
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
    suikastci: { kacisTur: "sis", kacisHiz: 19, kacisSure: .34, kacisBekleme: 1.1, dokunulmaz: .38, kacisAcik: "Sis atılımı: boss'un içinden geçip arkasına çıkar", yukKare: [1.2, .8, 2], can: 80, hiz: 6, alisPay: .5, arkadan: 1.25, yanas: .6, kombo: ["attack", "attack2", "attack3"], // arkadan: sırttan vurunca hasar katı; alisPay: hızlı vurduğu için boss'un alışma sayısına yarım yazılır
      attack: { hasar: 17, kare: [2.6], menzil: 2.7, iptal: 1.2, pay: .3 }, attack2: { hasar: 17, kare: [2.4], menzil: 2.7, iptal: 1.2, pay: .3 }, attack3: { hasar: 22, kare: [4.4, 5], menzil: 3, pay: .55 },
      skill: { acik: "Boss'un arkasına ışınlan, sapla", hasar: 85, kare: [6.2], menzil: 3.6, pay: .4, bekleme: 6, gizli: [2.4, 4.1], isinlan: 11 },
      ulti: { acik: "Kaybol, her yandan 8 kesik at", hasar: 18, sonHasar: 90, kare: [4, 5, 6, 7, 8, 9, 10, 11, 13.2], menzil: 4, pay: .9, bekleme: 22, gizli: [3, 12.2], yakala: 9 } },
    // ok: kaç ok birden; gergin: yüklenmiş tek ok { hasar, hiz: kat, goz: kanat gözüne gelirse kat }; atarkenHiz: düz vuruşta yürüme hızı; zipkin: { sure: saplı kaldığı saniye, hiz: uçuşu, cekis: çekilme hızı }
    nisanci: { kacisTur: "sicrama", kacisHiz: 12.5, kacisSure: .46, kacisBekleme: .8, dokunulmaz: .36, kacisAcik: "Geri sıçrama: yüzü nişanda kalır, geriye atlar", yukKare: [4, 3.6, 5.2], atarkenHiz: 2.4, can: 85, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 84, hiz: 1.35, goz: 1.6 },
      attack: { hasar: 25, kare: [5], uzak: 26, ok: 1, iptal: 1.8 }, attack2: { hasar: 14, kare: [4.6], uzak: 26, ok: 2, iptal: 1.8 }, attack3: { hasar: 14, kare: [6.3], uzak: 26, ok: 3, iptal: 3 },
      skill: { acik: "Zıpkın sapla, yeniden basınca oraya çekil", hasar: 40, kare: [6], uzak: 17, bekleme: 7, iptal: 2, zipkin: { sure: 2.5, hiz: 36, cekis: 25 } },
      ulti: { acik: "Arenayı boydan boya geçen ejder", hasar: 0, kare: [10.2], bekleme: 22, yarik: { tip: "ejder", hasar: 230, boy: 46, en: 1.15, hiz: 19, denge: 2 } } },
    // Aşağıdaki altı rolün yetenekleri yetenek.js'te. tip: hangisi çalışacak; gergin: yükleme tam dolunca { hasar, ... }
    buyucu: { kacisTur: "isinlan", kacisHiz: 23, kacisSure: .24, kacisBekleme: 1, dokunulmaz: .34, kacisAcik: "Kısa ışınlanma: boss'un içinden de geçer", yukKare: [4, 3.4, 4.6], atarkenHiz: 2, can: 78, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 112 },
      attack: { tip: "kure", hasar: 25, kare: [5], iptal: 2.2 }, attack2: { tip: "kure", hasar: 25, kare: [4.4], iptal: 2 }, attack3: { tip: "kure", hasar: 46, kare: [6], iptal: 4 },
      skill: { tip: "ayna", acik: "Kopyanı bırakıp kay, boss ona vurursa patlar", hasar: 90, kare: [2], bekleme: 9, iptal: 1, sure: 5 },
      ulti: { tip: "delik", acik: "Güveleri ve orakları yutan kara delik, sonra patlar", hasar: 16, sonHasar: 170, kare: [10.4], menzil: 15, bekleme: 24, sure: 2.8 } },
    sifaci: { kacisTur: "suzul", kacisHiz: 11, kacisSure: .58, kacisBekleme: .6, dokunulmaz: .38, kacisAcik: "Süzülme: uzun ve yumuşak kaçış", yukKare: [3.8, 3.4, 4.6], atarkenHiz: 2.6, can: 90, sifaOk: 9, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 58, sifa: 20 },
      attack: { tip: "isik", hasar: 15, kare: [4.8], iptal: 1.8 }, attack2: { tip: "isik", hasar: 15, kare: [4.4], iptal: 1.8 }, attack3: { tip: "isik", hasar: 26, kare: [6], iptal: 3.4 },
      skill: { tip: "bag", acik: "Baktığın arkadaşına ışık bağla, sürekli can ver", can: 5, kare: [5.6], bekleme: 9, sure: 4.2 }, ulti: { acik: "Herkesi iyileştir, düşeni kaldır", sifa: 40, kaldir: true, kare: [10.5], bekleme: 28 } },
    cagirici: { vurus: { dur: .06, sars: .18, tok: true }, kacisTur: "golge", kacisHiz: 10.5, kacisSure: .46, kacisBekleme: .9, dokunulmaz: .36, kacisAcik: "Gölge bırakma: boss kısa süre gölgene saldırır", yukKare: [4, 3.6, 5], can: 92, durus: 4, botMenzil: 6.6, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 66, ruh: 18 },
      attack: { tip: "kirbac", hasar: 25, kare: [5], menzil: 5.6, iptal: 2.4 }, attack2: { tip: "kirbac", hasar: 27, kare: [4.6], menzil: 5.6, iptal: 2.4 }, attack3: { tip: "kirbac", hasar: 50, kare: [7], menzil: 6, denge: 1.8, iptal: 4 },
      skill: { tip: "ruh", acik: "Ruh gönder, boss'u ısırır; yeniden bas, onunla yer değiştir", hasar: 36, vur: 13, kare: [5.6], menzil: 13, bekleme: 9, sure: 7 }, ulti: { tip: "el", acik: "Yerden çıkan el boss'u 2 saniye tutar", hasar: 135, kare: [10.4], menzil: 15, bekleme: 24, sure: 2 } },
    kesis: { kacisTur: "yan", kacisHiz: 16.5, kacisSure: .27, kacisBekleme: .34, dokunulmaz: .25, kacisAcik: "Yan adım: kısa ama çok çabuk tazelenir", yukKare: [2, 1.8, 3.4], can: 105, hiz: 5.8, yanas: .5, kombo: ["attack", "attack2", "attack3"], akis: { enCok: 8, hiz: .065, hasar: .04, sure: 2 }, nefes: { hasar: 80, bekleme: 5 }, vurus: { dur: .05, sars: .16, tok: true },
      attack: { hasar: 17, kare: [3], menzil: 2.7, iptal: 1.4 }, attack2: { hasar: 17, kare: [2.8], menzil: 2.7, iptal: 1.4 }, attack3: { hasar: 30, kare: [5], menzil: 2.9, denge: 2.2, iptal: 3 },
      skill: { tip: "karsila", acik: "Doğru anda bas: vuruşu durdurup karşı vur", hasar: 95, kare: [.6], bekleme: 6, sure: .4, iade: 2 }, karsilik: { tip: "karsilik", hasar: 95, kare: [3] }, ulti: { tip: "avuc", acik: "Gökten nişan yerine dev avuç iner", hasar: 235, kare: [9.4], menzil: 15, bekleme: 22 } },
    simyaci: { kacisTur: "dumanli", kacisHiz: 12, kacisSure: .46, kacisBekleme: .9, dokunulmaz: .36, kacisAcik: "Dumanlı kaçış: geri atlar, yerinde kısa duman kalır", yukKare: [3.8, 3.4, 4.4], atarkenHiz: 2, can: 92, asit: 4, tutusma: 15, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 84, zehir: 8 },
      attack: { tip: "sise", hasar: 15, kare: [4.8], iptal: 2 }, attack2: { tip: "sise", hasar: 14, kare: [4.4], iptal: 2 }, attack3: { tip: "sise", hasar: 28, kare: [6], iptal: 3.6 },
      skill: { tip: "duman", acik: "Duman: içindekileri boss hedef alamaz", kare: [5.4], bekleme: 12, sure: 3.2, yaricap: 3.4 }, ulti: { tip: "kazan", acik: "Nişan yerinde ileri yürüyen üç patlama", hasar: 66, kare: [9], menzil: 14, bekleme: 22 } },
    ozan: { kacisTur: "kay", kacisHiz: 11, kacisSure: .44, kacisBekleme: .8, dokunulmaz: .34, kacisAcik: "Coşkulu kayış: yakındaki takım 3 saniye hızlanır", yukKare: [3.8, 3.4, 4.4], atarkenHiz: 2.8, can: 92, ritim: { an: .36, pay: .12, kat: .28 }, kombo: ["attack", "attack2", "attack3"], gergin: { hasar: 82 },
      attack: { tip: "nota", hasar: 20, kare: [4.8], iptal: 1.6 }, attack2: { tip: "nota", hasar: 20, kare: [4.4], iptal: 1.6 }, attack3: { tip: "nota", hasar: 28, kare: [5.6], iptal: 2.4 },
      skill: { tip: "ahenk", acik: "Üç halka: boss'a vurur, yakındaki takımı iyileştirir", hasar: 26, sifa: 8, kare: [5.8], yaricap: 6.2, bekleme: 8 }, ulti: { tip: "ninni", acik: "Boss'u uyutur, 2,5 saniye yere iner", hasar: 70, kare: [10.8], bekleme: 26, sure: 2.5 } },
  },
  // uzak: öteki boss'lar uzakta duran oyuncunun altına patlama bırakır (mesafe, kaç saniyede bir)
  boss: { uzak: { mesafe: 7, bekle: [3.2], yaricap: 1.7, sure: .95, hasar: 20 }, can: 7000, denge: 1150, hiz: 2.7, donus: 2.6, yaricap: 1.35, yakin: 3.6, kenar: 4.4, ofkeEsik: .5,
    attack: { hasar: 24, kare: [7.2], menzil: 5.4, aci: 58 }, skill: { hasar: 28, kare: [8, 10], menzil: 8.5, aci: 30 }, ulti: { hasar: 34, kare: [7], yaricap: 4.8, yagmur: [9, 11, 13, 15, 17], yagmurYaricap: 1.7 } },
  // Boss'a özel: olcek boyunu ve menzillerini büyütür (1 = 4,4 birim), kameraUzak: kilitliyken kamera mesafesi, siperKes: kaç birimden uzun saldırıyı siper durdurur
  bosslar: { kralice: { can: 10500, olcek: 1.18, yaricap: 1, yakin: 3.2, kameraUzak: 6.6, hiz: 3.1, donus: 3.2,
    // faz: bu can oranlarının altında sonraki faza geçer; dizilerde sıra faz 1, 2, 3 içindir
    faz: { esik: [.66, .33], hiz: [1, 1.03, 1.07], alinan: [1, 1.08, 1.15], bekle: [1, .88, .76] }, ara: [1.05, .65], durak: .09, // ara: iki hamle arası bekleme [en az, rastgele ek] saniye; durak: vuruşu değince boss kaç saniye takılır
    // takim: oyuncu sayısına göre (1, 2, 3 ... 8 kişi). can, denge ve hasar: kat, sik: hamleler arası bekleme katı
    takim: { can: [.31, .76, 1.4, 2.25, 3, 3.7, 4.4, 5.1], denge: [1, 1.5, 2, 2.6, 3.1, 3.6, 4.1, 4.6], sik: [1.35, 1.1, .7, .3, .25, .2, .2, .2], hasar: [.59, .94, .93, .93, 1.1, 1.2, 1.3, 1.4] },
    // sersem: sure; art: her sersemlemeden sonra denge bu katla zorlaşır; koruma: ayılınca bu kadar saniye denge dolmaz
    sersem: { sure: 2.8, art: 1.35, koruma: 5 },
    // baski: son saniyelerde canının bu oranı kadar hasar yerse beklemeden karşılık verir
    baski: { oran: .045, sonme: .02, kisi: .012, ara: 8 }, // kisi: her ek oyuncu için oran bu kadar büyür; ara: iki karşılık arası en az saniye
    // Hareketler (saniye). vur: tırpanın kestiği aralık; dalga: çevreye patlama anı; firlat: orakların çıkışı; don: o ana kadar hedefe döner; atil: [baş, son, en çok kaç birim]; kes: zincirde sonrakine geçiş; itme: savurma
    // enCok: havada aynı anda en çok bu kadar güve olur; yer açılınca yenisi gelir
    // uzak: bu mesafeden uzakta 'bekle' saniye (faz faz) kalana, boss ne yapıyor olursa olsun kanat gözlerinden güveler gönderir
    uzak: { mesafe: 6.5, bekle: [2.8, 2.4, 2.1], sayi: [3, 3, 4], enCok: 7, hiz: 4.6, donus: 1.7, omur: 6, hasar: 26, yaricap: .6 },
    // av: arada bir uzaktan vurana saldırır. ara: kaç saniyede bir (faz faz) + ek rastgele; bulut: güve bulutuyla gelme payı (kalanı koşarak); hazirlik: koşudan önceki bekleyiş; hiz: koşusu; enCok: en uzun kovalama; yakin: bu kadar yaklaşınca vurur; unut: aynı kişiyi yeniden seçmesi bu sürede normale döner
    av: { ara: [4.5, 4, 3.5], ek: 2.5, mesafe: 6.5, bulut: .45, hazirlik: .5, hiz: 10.5, enCok: 2.6, yakin: 4.2, unut: 25, yorgun: .5 },
    hareket: {
      bicme1: { vur: [.95, 1.17], hasar: 43, don: .90, atil: [.89, 1.10, 3.4], kes: 1.48 },
      bicme2: { vur: [.56, .76], hasar: 39, don: .52, atil: [.53, .72, 2.4], kes: 1.06 },
      bicme3: { vur: [.72, 1.22], hasar: 49, don: .64, atil: [.70, 1.1, 2.6], itme: 8, kes: 1.9 },
      kanat: { dalga: 1.26, yaricap: 5, hasar: 41, itme: 16 },
      orak: { firlat: [1.08, 1.16, 1.24], hasar: 32, don: 1 },
      suzul: { kaybol: .70, bulut: .6, uzak: 2.7 },
      dogus: { vur: [.62, .82], yer: .79, hasar: 49, don: .52, atil: [.58, .76, 1.4], kes: 1.44 },
      ulti: {}, ultib: { sure: 3.2, isin: { ara: [.48, .42, .36], yaricap: 1.7, sure: 1.1, hasar: 25 } }, ultic: { dalga: .81, yer: .81, yaricap: 6, hasar: 45, itme: 13 },
    },
    orak: { hiz: 9.2, yaricap: .7, aci: .85 },
    // Hamleler: sira her faz için art arda gelen hareketler; pay: seçilme ağırlığı [yakında], [uzakta]; yorgun: yere inmeye ne kadar yaklaştırır
    hamleKisa: { bicme: "Tırpan", kanat: "Kanat", orak: "Orak", suzul: "Pusu", ulti: "Ay ışını", guve: "Güve" }, // vurulunca bir an görünen tek kelime
    hamleAd: { bicme: "Tırpan biçmesi", kanat: "Kanat şoku", orak: "Ay orakları", suzul: "Güve bulutu", ulti: "Ölü Ay", guve: "Güveler" }, // özet ekranında yazan adlar
    hamle: {
      bicme: { sira: [["bicme1", "bicme2"], ["bicme1", "bicme2", "bicme3"], ["bicme1", "bicme2", "bicme3"]], yakin: [6, 5, 4], uzak: [1.5, 1, 1], yorgun: 1.5 },
      kanat: { sira: [["kanat"], ["kanat"], ["kanat", "orak"]], yakin: [2.5, 2.5, 2.5], uzak: [0, 0, 0], yorgun: 1 },
      orak: { sira: [["orak"], ["orak", "orak"], ["orak", "suzul", "dogus"]], yakin: [1, 1, 1], uzak: [5, 4, 4], yorgun: 1 },
      suzul: { sira: [["suzul", "dogus"], ["suzul", "dogus", "bicme2"], ["suzul", "dogus", "suzul", "dogus"]], yakin: [0, 2, 2.5], uzak: [0, 5, 5], yorgun: 1.5 },
      ulti: { sira: [["ulti", "ultib", "ultic"], ["ulti", "ultib", "ultic"], ["ulti", "ultib", "ultic"]], yakin: [0, 0, 0], uzak: [0, 0, 0], yorgun: 9, bekleme: [26, 22, 18] },
    },
    // yere iner, açık verir: esik kadar yorulunca (faz faz); hasar ve denge: o sırada alınan kat
    yerde: { esik: [2, 3, 4], sure: 2.6, hasar: 1.3, denge: 1.2 } } },
  // Menü ve bitiş ekranlarında boss'un görünüşü. Yeni boss eklenince buraya bir satır yaz; yazılmazsa renginden üretilir.
  // gok: arkadaki büyük daire (ay, kor, dal, saat, girdap, gul); renk ve krater: yüzü ve lekeleri; parca: uçuşanlar (guve, kor, yaprak, cark, kabarcik, cam); yuzer: yerden yükseklik; boy: boyunu büyütür ya da küçültür
  gorunus: {
    kralice: { gok: "ay", renk: "#dcd3f5", krater: "#b8ace0", parca: "guve", yuzer: 1.5 },
    kulkral: { gok: "kor", renk: "#ffc777", krater: "#f08a3c", parca: "kor", boy: 1.15 },
    boynuzlu: { gok: "dal", renk: "#d3ecb4", krater: "#a9cf8c", parca: "yaprak", boy: 1.1 },
    sarkac: { gok: "saat", renk: "#c2ecf7", krater: "#5fa3bd", parca: "cark", yuzer: .7, boy: 1.15 },
    yilan: { gok: "girdap", renk: "#b5f0dc", krater: "#74cdb8", parca: "kabarcik", boy: 1.2 },
    seraf: { gok: "gul", renk: "#f4e6f2", krater: "#4a2f5c", parca: "cam", yuzer: 1.2, boy: 1.1 },
  },
  // Boss'u oyuncunun yönetmesi. can: canının katı; yuru, kos: hızı; bekle: hamlelerin bekleme süresi (ulti kendi süresini kullanır); ilk: savaş başındaki beklemeler
  bossOyuncu: { can: .9, kamera: { uzak: 9.5, yukseklik: 5, omuz: 2.5 }, yuru: 4.6, kos: 6.6, bekle: { bicme: .4, kanat: 4, orak: 4.5, suzul: 9 }, ilk: { bicme: 0, kanat: 0, orak: 1, suzul: 5 },
    tuslar: [["Sol tık", "Tırpan", "attack", "bicme"], ["Sağ tık", "Kanat şoku", "kanat", "kanat"], ["E", "Ay orakları", "skill", "orak"], ["Q", "Ölü Ay", "ulti", "ulti"], ["Boşluk", "Güve bulutu", "kacis", "suzul"]] },
  // Birlikte oynama. surum: kurallar değişince artırılır, eski sayfayla yeni sunucu konuşmaz; sunucu: internetteki adres (boşsa birlikte oynama yalnız kendi bilgisayarında çalışır)
  ag: { surum: 2, sunucu: "wss://boss-arena-oda.onrender.com", enCok: 8, anlik: 4 }, // anlik: kaç adımda bir durum yollanır (4 = saniyede 15)
  // Takıma göre denge (hesap.js takimDenge). vur: rolün botla ölçülen saniyelik hasarı; hedef: kişi başı beklenen; enCok: eksik kapatılırken vuruş en çok bu kata çıkar
  // dayan: rol takımdayken boss'un hasarı ne kadar artabilir (+) ya da azalmalı (-); etki: 1, 2, 3, 4 kişide bunun gücü
  takimGuc: { hedef: 38, enCok: 1.6, vur: { savasci: 72, tank: 32, suikastci: 49, nisanci: 45, buyucu: 45, sifaci: 20, cagirici: 41, kesis: 52, simyaci: 42, ozan: 33 },
    // tek: yalnız oynarken aynı değer; enHasar: boss'un hasarı en çok bu kata çıkar, fazlası 'tasma' üssüyle canına eklenir; olagan: o kişi sayısında sıradan takımın hasar katı (yalnız menü notu için). Bot maçlarından hesaplandı (2026-12-14)
    dayan: { savasci: 0, tank: .4, suikastci: .1, nisanci: -.05, buyucu: .1, sifaci: .35, cagirici: .35, kesis: .2, simyaci: .2, ozan: .5 }, etki: [1, .8, 1, .65],
    // takımın yapısı (1, 2, 3, 4 kişide): her yakın dövüşçü çifti aynı vuruşu birlikte yer; iyileştiren yoksa; önde kimse yoksa
    yakinCift: [0, -.45, -.19, -.09], sifasiz: [0, -.62, -.56, -.45], yakinsiz: [0, -.39, -.23, -.09],
    tek: { savasci: -.38, tank: .4, suikastci: -.77, nisanci: -.23, buyucu: -.38, sifaci: .8, cagirici: -.6, kesis: -.46, simyaci: -.25, ozan: .8 }, enHasar: [1.5, 1.3, 1.35, 1.4], olagan: [1, .65, .95, 1.17], tasma: .7 },
  // Zorluk. Hepsi çarpandır ve kişi sayısı katlarından (bosslar.*.takim) ayrı işler: ikisi çarpılır.
  // can, hasar: boss'un; hiz: hareketleri; uyari: vuruştan önceki hazırlığın hızı (küçük = daha çok kaçma zamanı); bekle: saldırılar arası; isaret: yerde silik uyarı çizgisi
  // alis: boss'un tekrara alışması { esik: aynı saldırı kaç kez üst üste, direnc: o saldırıdan ne kadar az hasar }; kac: kaçma { enCok: 15 sn'de kaç kez }
  zorluk: {
    kolay: { ad: "Kolay", acik: "Uyarılar uzun, yerde işaret var", can: .78, hasar: .65, hiz: .95, uyari: .78, bekle: 1.25, isaret: true, alis: null, kac: null },
    normal: { ad: "Normal", acik: "Dengeli, ama dikkat ister", can: 1, hasar: 1.24, hiz: 1, uyari: .86, bekle: 1, alis: { esik: 3, direnc: .12 }, kac: { enCok: 1 } },
    zor: { ad: "Zor", acik: "Daha hızlı, daha sert, tekrara hemen alışır", can: 1.06, hasar: 1.48, hiz: 1.04, uyari: .93, bekle: .85, alis: { esik: 2.5, direnc: .15 }, kac: { enCok: 2 } },
  },
  // Alışma: tekrar sayımı. duz: kombolu rolde bir vuruşun payı (üç vuruş = 1), tek: kombosuz rolde; unut: bu kadar saniye vurmayınca sıfırlanır; azal: başka saldırı ötekilerin sayısını bu kadar düşürür; gec: sayı eşikten bu kadar aşağı inince alışma biter ve sayı sıfırlanır (bir yetenek ya da yüklü vuruş yeter); arka: üst üste bu kadar sırttan saldırıya kanat şokuyla karşılık verir
  alisma: { duz: .34, tek: .34, unut: 8, azal: 2, gec: .5, arka: 4 },
  // Harita: 1, 2, 3 ... 8 kişide arenanın büyüme katı. Kapı ve koridor yerinde kalır, duvarlar, sütunlar ve siperler açılır
  // Ay Bahçesi büyük kurulu (yarıçap 40), ötekiler küçük (15,4): iki ayrı kat dizisi
  harita: [1.3, 1.4, 1.6, 1.9, 2, 2.1, 2.2, 2.3], haritaBuyuk: [1, 1, 1.1, 1.25, 1.3, 1.4, 1.5, 1.55],
  // Ortaya dönüş: boss arenanın bu oranından dışarı çıkınca ortaya çekilir (cek); 'kay' oranını geçince ve 'ara' saniye dolunca ortaya doğru kayar
  orta: { sinir: .36, cek: 6, kay: .55, ara: 7, yol: 9 },
  // Kaçma: saldırı aralarında yana ya da geriye kayar. yol: birim, sure: saniye, durak: ardından bekleyiş, yorgun: yere inmeye ne kadar yaklaştırır, yakin: bu kadar yakında oyuncu varsa, baski: son saniyelerde bu oranda hasar yediyse
  kacma: { yol: 5.5, sure: .5, durak: .4, yorgun: 1, pencere: 15, yakin: 4.2, baski: .012 },
  // Nişan. yelpaze: birden çok okun arasındaki açı (radyan); yardim: düz vuruş nişangâha kaç derece yakınsa boss'a döner; okPay: okun boss'a değme payı; okHiz: birim/sn
  nisan: { yelpaze: .075, yardim: 3, okPay: .15, okHiz: 26, uzak: 26 },
  // Karanlık hava: hepsi çarpan. ortam: gölgedeki ışık, gunes: ay/güneş, gok ve sis: arka plan, yerSis: yerde gezen sis (0-1)
  hava: { ortam: .48, gunes: .85, gok: .5, sis: .42, yerSis: .3, kenar: .5, doygun: 1.1 }, // doygun: renk canlılığı; bir arena bunları kendi verisindeki hava ile değiştirebilir
  // Son nefes: tek kişilik oyunda canı bitince kaç kez, canının ne kadarıyla kalkar; sure: hasar almadığı saniye; itme: geriye savrulması
  sonNefes: { kez: 1, can: .5, sure: 2.2, itme: 14 },
  kapi: { can: 120 },
  bot: { sayi: 3 },
  // Menüde önde duranlar; burada yazmayanlar "Taslak" grubuna düşer
  hazir: { roller: ["savasci", "tank", "suikastci", "nisanci", "buyucu", "sifaci", "cagirici", "kesis", "simyaci", "ozan"], bosslar: ["kralice"] },
  // Bitiş ekranı savaş bittikten kaç saniye sonra gelir (gerçek zaman)
  bitis: { zafer: 3.2, yenilgi: 1.8 },
};
if (typeof module !== "undefined") module.exports = AYAR;
