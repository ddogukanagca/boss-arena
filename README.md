# Boss Arenası

Tarayıcıda çalışan, omuz arkası kameralı **3D piksel boss savaşı**. Kapıyı kır, bahçeye gir, Solgun Kraliçe'yi yen.
Hiçbir oyun motoru ya da kütüphane kullanılmadı: çizim doğrudan WebGL2 ile, bütün modeller ve animasyonlar Blender'da Python koduyla üretildi.

![Ölü Ay: kraliçenin son hamlesi](gorseller/olu-ay.png)

> Oyun geliştiriliyor. Şu an tam biten boss Solgun Kraliçe, tam biten roller savaşçı, tank ve suikastçı. Öteki boss ve roller ilk hâlleriyle oynanabiliyor.

## Nasıl oynanır

Dosyaları indirip `index.html` dosyasına çift tıkla. Kurulum gerekmez; güncel Chrome ya da Edge yeterli.

| Tuş | Ne yapar |
|---|---|
| Fare | Bakar ve nişan alır |
| W A S D, Shift | Yürür, koşar |
| Sol tık | Düz vuruş, art arda 3'lü kombo |
| Sol tık basılı | Güç toplar; halka dolunca bırak |
| E ve Q | Yetenekler: kısa bas at, basılı tutup yerini gör |
| Boşluk | Role özel kaçış |
| Tab | İstersen boss'a kilitlenir |
| Esc, sonra M | Menü |

## Neler var

- **Gerçek isabet:** Kılıç, tırpan ve ok görünen yerlerinden vurur; hayali bir daireye değil, boss'un gövdesine değmesi gerekir.
- **Yerde kırmızı işaret yok:** Boss ne yapacağını duruşu, silahının parlaması ve sesiyle belli eder.
- **5 hamle, 3 faz:** Tırpan zinciri, kanat şoku, kavisli ay orakları, pul bulutuyla arkana geçme ve Ölü Ay.
- **Her rolün kendi kaçışı:** Savaşçı zırhlı adım atar, tank kalkanının arkasında kayar, suikastçı sis olup boss'un içinden geçer.
- **Uzakta durmak da güvenli değil:** Kraliçenin kanatlarından çıkan güveler uzaktakileri kovalar, vurup düşürebilirsin.
- **Yapay zeka takım arkadaşları:** Boss'un gücü takım büyüdükçe artar.

![Tırpan zinciri](gorseller/savas.png)

## Nasıl yapıldı

Oyunun kuralları ekrandan tamamen ayrıdır. Aynı başlangıç sayısı hep aynı maçı verir, bu yüzden yüzlerce maç ekransız oynatılıp zorluk ölçülebilir.

| Dosya | Görevi |
|---|---|
| `ayar.js` | Bütün sayılar |
| `hesap.js` | Saf hesaplar |
| `dunya.js` | Oyun kuralları (ekranı bilmez) |
| `oyun.js` | Tuşlar, kamera, ses, efektler |
| `motor.js` | WebGL2 çizimi |
| `blender/` | Modelleri ve animasyonları üreten Python kodu |
| `veri/` | Blender çıktısı |

Node.js varsa:

```
node test.js                                   # testler
node mac.js kralice savasci,tank,suikastci 20  # 20 bot maçı
node denge.js                                  # farklı takımlarla zorluk ölçümü
```

## Sırada

Boss'un oyuncuya alışması, takım kurma ekranı, arkadaşlarla internetten oynama, kalan roller ve boss'lar.
