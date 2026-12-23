# Gök: üç ayın ve Güneş'in yeri

Gök kipinin verisi. Aylar `athinker24/dunyam-aylar` reposunda tasarlandı (köken, gelgit geçmişi, kararlılık sınamaları orada);
buraya yalnız sonucu, `aylar.json` (o reponun `data/aylar.json`'u, olduğu gibi) alınır.

```
node uretim/gok/uret.js          # ~2 dk; data/gok.json, data/gok_durum.bin
```

## Yöntem

- Beş cisim (gezegen, üç ay, Güneş), gezegenin basıklığı (J2) dahil; Blanes-Moan 4. derece simplektik birleştirici, adım 0,005 gün.
  Birleştirici `uygulama/gok_hesap.js`'tedir: telefon ve üretici aynı kodu koşar.
- `gok_durum.bin`: 1000 yıl boyunca her yarım yılın başında üç ayın ve Güneş'in gezegene göre konum ve hızı (Float32, 24 sayı).
  Telefon yalnız bakılan yarım yılı 0,025 gün adımla birleştirir. Neden: orta ay zayıf kaotik, 1000 yılın telefonda baştan
  hesaplanması farklı işlemcilerde farklı sonuç verebilirdi.
- `gok.json`: cisimlerin özellikleri ve üç ayın gezegen merkezinden 5 dereceden dar alanda toplandığı anlar.
- Tutulmalar, doğuş ve batışlar telefonda, seçilen yerden hesaplanır (gözlemcinin yeri ve kırılma dahil).

## Sınama (23 Aralık)

| Sınama | Sonuç |
|---|---|
| Buluşma listesi, `dunyam-aylar`'ın C çekirdeğiyle | 1.746 olayın 1.738'i aynı (en çok 0,007 gün, 0,05°); kalan 8'i 4,97 ile 5,00° arasında, eşikte |
| Telefonun yarım yıl sonundaki yeri, üreticinin koşusuyla (21 parça) | iç ay en çok 0,04°, orta 0,002°, büyük 0,0005° |
| Büyük ayın yeni ay anları, C listesindeki ilk 40 tutulmayla | en çok 0,005 gün |

## Üç ay birden Güneş'in önünde olabilir mi (sahibinin sorusu, 23 Aralık)

Takvimin 1000 yılında yok: 12.282 yeni ayın her birinde ±3,8 saat, dakikada bir, üç yarı gölgenin gezegenin gündüz yüzünde ortak noktası
arandı. İki ay birden mümkün: büyük ayla iç ayın yarı gölgesi 445, büyük ayla orta ayınki 120 yeni ayda kesişiyor. En yakın ıskalama
hesabın 155.773,7. gününde: iç ve orta ayın yarı gölgeleri arasında ~910 km kalıyor. Yasak değil, seyrek.

Ne sıklıkta: aynı denklemler C'de dört ayrı kolda 50'şer bin yıl yürütüldü (kollar ayların hızında milyonda birkaç farkla başlar), toplam
200.000 yılda 50 üçlü geçiş sayıldı: **ortalama 4000 yılda bir** (%95 aralık 3000 ile 5400; olaylar kümelendiği için gerçek belirsizlik
biraz daha geniş). Üç karaltının Güneş üstünde ayrı ayrı seçildiği hâl 16 kez: ~12.500 yılda bir (7700 ile 22.000). 1000 yılda en az bir
kez olma olasılığı ~%22. Sayım gezegenin herhangi bir yeri içindir. Doğrulama: ilk 1000 yılda 12.282 yeni ay, ikililer 432 ve 117, üçlü 0
(ayrı yazılan telefon koduyla 445, 120, 0; oradaki ikili ölçütü biraz gevşek). Eksen presesyonu ve gelgit göçü bu koşuda yok.

Uygulamadaki örnek (`data/gok_ornek.json`, "Örneği izle"): bu koşuda çıkan, üç karaltının ayrı seçildiği gerçek bir geçiş (kol 0, 9222. yıl).
Dosya geçişten 60 gün önceki durumu taşır, telefon oradan kendi hesaplar. Gün Güneş'in yerinden bulunur. VARSAYIM: geçişin saati ve boylamı
olay atlastaki karaya düşsün diye seçildi; o uzaklıkta gezegenin dönme açısı bilinemez. Yeniden üretmek:

```
K=/tmp/uclu; mkdir -p $K; node uretim/gok/ornek.js veri $K
gcc -O3 -march=native -I$K -o $K/uclu uretim/gok/uclu.c -lm
for k in 0 1 2 3; do $K/uclu $k 50001 0 > $K/k$k.txt & done; wait     # dört çekirdekte ~8 dk
node uretim/gok/ornek.js sec $K/k*.txt
```

## Seçimler ve sınırlar

- **Takvim (VARSAYIM):** hesabın başladığı gün 1. yılın 20 Mart'ı (ilkbahar ekinoksu) sayılır, yıl 365,25 gün, dört yılda bir artık gün.
  Saat, bulunulan boylamın ortalama güneş saatidir; t = 0'da 0 boylamında gece yarısıdır.
- Ortalama güneş günü tam 24 saat alınır; yıldız günü bundan 23,93447 saat çıkar (`dunyam.json`'daki 23,934 bunun yuvarlanmışı;
  olduğu gibi kullanılsa saat yılda 10 dakika kayardı).
- Eksen presesyonu yok sayılır (aylar reposunda da eksen sabit). Presesyon ~23.900 yıl; 1000 yıl sonunda yıldızlara göre 15° eder,
  ayların ve Güneş'in birbirine göre yerini değiştirmez.
- Ayların adları geçicidir (iç, orta, büyük).
