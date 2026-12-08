# Görünüm: yer şekli ve toprak kalınlığı

Araştırma ürünleri; uygulamada YOK, kaya ve toprak katmanlarına girdi ve ölçüt. Çerçeve: `belge/arastirma/GORUNUM.md`.

| dosya | ne |
|---|---|
| `yersekli.py`, `yersekli_ayar.py` (gerçek Dünya'da ayar → `yersekli_ayar.json`), `yersekli_dunyam.py` | Hammond yer şekli sınıfları → `yersekli.png`, `yersekli_veri.png`, `yersekli_pay.json` |
| `toprak_kalinlik.py`, `toprak_kalinlik_ayar.py` (→ `toprak_kalinlik_ayar.json`), `toprak_kalinlik_dunyam.py` | kayalık ve toprak kalınlığı → `toprak_kalinlik.png`, `toprak_kalinlik_veri.png`, `toprak_kalinlik_pay.json`; kaya haritasını okur |

## Yer şekli sınıflaması (6 Aralık)

`uretim/gorunum/yersekli.py` (yöntem), `yersekli_ayar.py` (gerçek Dünya'da ayar → `yersekli_ayar.json`), `yersekli_dunyam.py`
(Dünyam → `yersekli.png`, `yersekli_veri.png` sınıf kodu, `yersekli_pay.json`). Uygulamaya girmez.

**Yöntem:** Hammond (1964), otomatik sürümü Dikau vd. (1991): her pikselin çevresindeki pencerede hafif eğimli alan payı,
yerel yükseklik farkı ve hafif eğimli alanın alt yarıda mı üst yarıda mı olduğu. 10 sınıf, WTE 2020'nin dört yer şekline
(ova, masa, tepe, dağ) toplanır. Hammond'un "tepeli/dağlı ova"sı Esri'nin geliştirilmiş Hammond katmanındaki gibi "dağınık
tepeler/dağlar" adıyla tepe ve dağa sayıldı (seçim). Sonra çoğunluk süzgeci: piksel çevresindeki ~30 km'nin baskın yer
şekline çevrilir (Karagulle vd. 2017'nin "bölge" fikrine yakın; süzgeçsiz harita kumlu çıkıyordu).

**Ayar (CLAUDE.md §7.2, eşikler çözünürlüğe duyarlı):** Hammond'un %8 eğim eşiği ~250 m'lik yükseklik için. Dünyam'ın ince
yüksekliği ~3,7 km; o çözünürlükte eğim çok küçük ölçülür. Referans: 24 bölgede (Alpler, Appalaşlar, Büyük Ovalar, Colorado,
Tibet, Dekkan, Kanada Kalkanı, İç ve Doğu Anadolu...) Copernicus GLO-90 yüksekliği ~270 m'ye indirilip Hammond'un kendi
ölçütüyle sınıflandı; aynı bölgeler Dünyam ızgarasına indirilip eşikler tarandı. İlk deneme 1 km'lik ETOPO ile yapılmıştı:
o çözünürlükte tepe sınıfı hiç çıkmıyor, referans olamaz.

| | Hammond'un kendi eşiği | ayarlı |
|---|---|---|
| eğim eşiği / fark çarpanı / pencere | %8 / 1 / 3 piksel | %2,5 / 1,3 / 5 piksel (~18 km) |
| dört yer şekli isabeti (alan ağırlıklı) | 0,58 | 0,84 |
| 10 sınıf isabeti | 0,41 | 0,71 |

Zayıf bölgeler: Appalaşlar 0,57, Ozark 0,66, Karoo 0,74 (ince yarılmış tepelik: kısa dalga boylu sırtlar 3,7 km'de
kayboluyor). Güçlüler: Himalaya, İskandinavya, Amazon 0,99-1,00; Doğu Anadolu 0,96. 270 m'de bile "dalgalı ova", "tepeler"
ve "açık tepeler" neredeyse hiç çıkmıyor (≤ %1); bu sınıflar ancak daha ince yükseklikte belirir.

**Dünyam (karanın alan ağırlıklı yüzdesi):** ova 45,6 (düz ova), tepe 21,7 (dağınık tepeler), masa 17,8, dağ 14,9
(açık dağlar 7,0, dağınık dağlar 4,8, yüksek dağlar 2,8). Gerçek Dünya örnek bölgelerinde masa %7; küresel paylar elimde
yok (WTE'nin dört yer şekli paylarını bulamadım).

**Bulgular:**
- **Dünyam'ın kıyıları Dünya'dan dik yükseliyor.** Kıyıdan uzaklığa göre kara yüksekliğinin medyanı (Dünyam / Dünya,
  ETOPO 60″ aynı ızgarada): 4-8 km 53 / 39 m, 8-12 km 103 / 57 m, 12-20 km 152 / 83 m, 20-40 km 218 / 127 m. Kıyı ovası
  dar; her kıyıyı bir masa ve dağınık tepe şeridi çeviriyor. Arazi sahibin; değiştirilmedi.
- **Büyük yaylaların içi "düz ova" çıkıyor** (Tuzak Çanağı, Şerit Yaylası): yöntem yerel biçime bakar, yüksekliğe bakmaz.
  Görünüm profilinde yükseklik ayrı eksen olmalı (Tibet'in içi de Hammond'da ova ve tepedir).
- Kalkanlar (Ak, Boz) çoğunlukla düz ova ve dağınık tepe: Kanada Kalkanı'na benziyor (referansta %82 ova, %18 tepe).

## Kayalık ve toprak kalınlığı (6 Aralık)

`uretim/gorunum/toprak_kalinlik.py` (model), `toprak_kalinlik_ayar.py` (gerçek Dünya → `toprak_kalinlik_ayar.json`),
`toprak_kalinlik_dunyam.py` (Dünyam → `toprak_kalinlik.png`, `toprak_kalinlik_veri.png` R = kayalık, G = sığ payı ×255).
Uygulamaya girmez.

**Hedefler (HWSD 2.0, harita birimindeki toprak bileşenlerinin payı):** kayalık payı = kayaya 10 cm'den az (Lithic ve
Nudilithic Leptosol; HWSD 2.0'da ayrı "kaya" birimi yok, çıplak kaya Nudilithic Leptosol); sığ toprak payı = kayaya 50 cm'den
az (bütün Leptosoller). HWSD 2.0'ın kök derinliği neredeyse ikili (29.538 bileşenden 228'i 50-100 cm); sürekli kalınlık
verisi (Shangguan vd. 2017, 250 m) 8,5 GB ve diske sığmadı. Kalınlık bu yüzden iki pay.

**Girdiler (iki dünyada aynı tanım, ~0,033°):** eğim, yerel yükseklik farkı, yer şekli (yukarıdaki), yükseklik, yıllık
yağış ve sıcaklık, en soğuk ay, kaba kuraklık, son buzul çağı buzu, kaya türü (gerçek Dünya GLiM 0,5°, Dünyam kaya taslağı;
6 küme: tortul, gevşek, kireçtaşı, kristalin, bazik, volkanik). Gerçek Dünya örneği: 730 bin piksel, 56°G-72°K, Grönland
hariç. Son buzul çağı buzu gerçek Dünya'da KABA bir elle çizim (ICE-6G parolalı); Dünyam'da yalnız dağ buzulları
(`uretim/buzul/_izler.npz`), çünkü kıta buzunun yayılımı henüz belirlenmedi.

**Model:** payların logit'i girdilerin doğrusal birleşimi; 20°'lik dama tahtası bloklarla çapraz doğrulama.

| | kayalık | sığ |
|---|---|---|
| gerçek Dünya ortalaması | %4,3 | %19,2 |
| piksel düzeyinde r / R² (çapraz) | 0,20 / 0,04 | 0,32 / 0,12 |
| 1° hücre ortalamasında r | 0,24 | 0,37 |
| tahminin en düşük ve en yüksek onda biri: gözlenen | %1 ve %15 | %5 ve %49 |

Model zayıf ama yönü doğru: tek tek yeri bilemez, koşulların payı nasıl değiştirdiğini bilir. Gerçek Dünya'da gözlenen sığ
pay: ova %10, tepe %17, masa %21, dağ %36; kireçtaşında %38, volkanikte %31, bazikte %26, tortul ve kristalinde %20, gevşek
çökelde %10. Sebep kısmen veride: HWSD harita birimleri kaba (1:5 milyon ölçekli haritalardan) ve ülkeden ülkeye farklı
çizilmiş; piksel düzeyindeki bilgi zaten az. "Hepsine derin toprak" demek piksel isabetinde modelden iyi (0,81 / 0,76): o
yüzden harita sınıf değil PAY olarak okunmalı.

**Dünyam:** ortalama sığ pay %20,7, kayalık %3,9 (gerçek Dünya %19,2 ve %4,3). Yer şekline göre sığ pay: ova 0,13, tepe 0,21,
masa 0,25, dağ 0,38; kireçtaşında 0,35, kristalinde 0,24. En kayalık yerler Mor ve Çanak-Uzak sıraları, Köprü Dağları ve
güney kıyılarının dik yamaçları.

**Bulgular:**
- **Toprak katmanı Leptosolü az gösteriyor.** `data/toprak.json`'da Leptosol ve "buz ve çıplak kaya" toplamı karanın %5,5'i;
  bu model sığ toprağın beklenen payını %20,7 buluyor (gerçek Dünya'da HWSD örneği %19). Toprak katmanı Leptosolü yalnız
  eğimden veriyor; buradaki sığ pay sonradan toprak katmanına girebilir.
- **Kıta buzu belirlenince kuzey değişecek:** gerçek Dünya'da buzla kazınmış alanda kayalık pay artıyor (katsayı +0,25),
  sığ pay azalıyor (-0,26; kalın moren ve göl çökeli). Kıta buzunun yayılımı bu modele girdi olarak lazım.



Kaynakça: `belge/arastirma/GORUNUM.md` → "Kaynaklar".
