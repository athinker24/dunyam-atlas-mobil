# Ulaşım

Sahibinin isteği (20 Aralık): "yürüyüş hesaplama olayı"; kararlar: araçlar yaya, atlı, yük kervanı / araba, nehir ve
yelkenli (hepsi); görünüm noktadan süre haritası, iki nokta arası yol, geçilebilirlik haritası, doğal koridorlar (hepsi);
mevsim aylık; yolsuz arazi (yol, sahibinin yerleşimleri olursa sonra). Sonra "Başla". Araştırma, seçenekler ve kaynaklar
`belge/arastirma/ULASIM.md`'de; bu belge yöntemi, sayıları ve varsayımları tutar.

```
python -I gercek/uret/ulasim_ayar.py   # ~65 sn; gerçek Dünya ayarı -> uretim/ulasim/ayar.json (ham veri gerekir, gercek/README.md)
python uretim/ulasim/ulasim.py         # ~55 sn; Dünyam -> data/ulasim_a.png, _b, _c, _koridor.png, data/ulasim.json
```

Dosyalar: `kural.py` (kurallar, komşuluk, deniz hızı, Dijkstra; ayar betiği ve üretici aynı kodu çağırır), `ayar.json`
(gerçek Dünya'da uydurulan katsayılar ve sınama sayıları; ara ürün, izlenir, elle düzenlenmez), `ulasim.py` (Dünyam
üreticisi). Girdiler: kara payı ve ince yükseklik (`maden.oku`), görünüm türleri ve örtü yapısı (`gorunum`), göller ve
nehirler (`data/su.json`), motorun bugünkü iklimi 0,25° (`uretim/buzul/_iklim_bugun025.npz`: aylık sıcaklık ve yağış),
kar dokuları (`kar_XX.png`), deniz yüzeyi sıcaklığı (`data/dolasim.png`); deniz rüzgârı ve akıntısı uygulamada zaten yüklü
olan dolaşım verisinden okunur. İklim, su, kaya, görünüm ya da arazi değişince üretici yeniden koşulur; `ayar.json` yalnız
`kural.py`'nin deniz ya da eğim kuralı değişince.

## Yöntem

Sürtünme yüzeyi ve en ucuz yol (Tobler 1993; Weiss vd. 2018). Izgara 1/8° (atlas bölgesi, 1053 × 887 = 934 bin hücre),
16 komşu (8 komşu ve at hamleleri; at hamlesi iki ara hücre de geçilebiliyorsa). Kenar süresi iki hücrenin yarı yollarının
toplamı. En kısa yol Dijkstra ile, uygulamada telefonda anlık; aynı kod Python'da (`kural.en_kisa`) ve JS'te
(`ulDijkstra`), üretici 32 süreyi `ulasim.json` `denetim`'e yazar, uygulama testi tarayıcının aynı süreleri bulduğunu
sınar (en büyük göreli fark 8e-7).

**Kara.** Günlük yol (km/gün) = saatte km × günde saat × örtü çarpanı × eğim çarpanı × (yağışlı ay ise 2/3) × (karlı ay
ise kar çarpanı).

| araç | km/saat | saat/gün | kar çarpanı |
|---|---|---|---|
| yaya | 5 | 10 | 0,5 (VARSAYIM) |
| atlı | 6,25 | 10 | 0,4 (VARSAYIM) |
| yük kervanı / araba | 3,0 (ORBIS sivil karayolu 30 km/gün) | 10 | 0,4 (VARSAYIM) |

Örtü çarpanı yola göre: açık (otlak, tarla, tuzla) 0,6 (Pozzi ve Robinson'ın yolsuz açık arazi 3 km/sa'i; Tobler'in yol
dışı çarpanı da 0,6), kapalı (orman, çalılık) 0,3, çıplak kaya 0,3, kum 0,3 (Pozzi 1,5 km/sa), sulak alan 0,2 (Weiss
2020 yürüme yüzeyinde 1 km/sa), buz 0,3 (VARSAYIM; hayvanlı araçlarda 0,15). Sınıf hücrenin görünüm türlerinden çoğunlukla:
buz; erg kum; turbalık, bataklık, mangrov, delta sulak; tuzla açık; yoksa örtü yapısı 1-3 kapalı, 4-6 açık, 7 çıplak.
Dünyam karasının alan ağırlıklı payları: açık %40,5, kapalı %47,7, çıplak %2,0, kum %4,2, sulak %3,5, buz %2,0.

Eğim çarpanı Tobler'in yürüyüş işlevinin iki yönlü ortalaması (`tobler_cift`: inişle çıkışın ortalaması, düzlüğe bölünmüş),
ince yükseklikten (~0,033°) her pikselde hesaplanıp hücrede ortalanır. Ince ızgara gerçek eğimi düzlediği için eğim
gerçek Dünya'da ölçeklenir: 80 rastgele SRTM karosunda (terrarium z8, ~0,6 km piksel) 0,6 km'lik eğimle hesaplanan
çarpanın 3,7 km bloğa ortalaması ile 3,7 km eğimden hesaplanan çarpan karşılaştırıldı; kaba eğim 2,57 ile çarpılınca
blok ortalaması tutuyor (ortalama çarpan ince 0,932, kaba ölçekli 0,944, ölçeksiz 0,989).

Yağışlı ay (çamur): ayın yağışı 100 mm ve üstü (VARSAYIM), hız 2/3. Karlı ay: kar dokusunda 10 mm su eşdeğeri (bayt 47)
ve üstü (VARSAYIM).

**Nehir** (yalnız "Nehir ve yelkenli"): ORBIS v2 sivil teknesi akıntı yönünde 65, akıntıya karşı 15 km/gün. Ayın debisi
100 m³/s ve üstü (VARSAYIM) ve sıcaklık 0 °C üstü (VARSAYIM, donma) ise geçilir. Akış yönü 8 yöne nicelenir; kenarın
yönüyle açı farkının kosinüsü sıfır ya da üstüyse akıntı yönü. Kenar süresi tekne ile yürüyüşün kısası.

**Deniz** (yalnız "Nehir ve yelkenli"; karada yaya). Yelkenli hızı rüzgâr hızı ve rüzgâra göre rota açısından:
v = k0 + k1·W + k2·W·cosθ + k3·W·cos2θ + k4·W² (km/gün; θ = 0 rüzgâra karşı, W 9 m/s'de kırpılır), üstüne rota
yönündeki akıntı eklenir; alt sınır 24 km/gün (VARSAYIM, rüzgârsızlıkta kürek ve sürüklenme), süre = km / (v × 0,85).
Katsayılar CLIWOC 2.1 gemi jurnallerinde (1750-1854; 246.660 ardışık gün çifti) NCEP aylık iklimsel rüzgârına uyduruldu:
k = [130,56; 1,963; -12,21; -1,525; 0,898], 105 bölmede (1 m/s × 15°, her biri en az 80 gün) R² 0,879, ortanca 177 km/gün.
Rotanın düz olmayışı (0,85) 400 sefer parçasında uyduruldu, öbür 400'de sınandı: ortanca oran 1,037, ortanca mutlak log
hata 0,226 (sabit hızlı büyük daire kıyası 0,304), Spearman 0,876 (kıyas 0,838), ±%25 içinde %52 (kıyas %42). ORBIS'in 89
açık deniz kenarına (Roma gemileri) göre modelin süresi ay ay ortanca 1,08 ile 1,18 kat, çeyrekler arası ~0,93-1,28.
Deniz buzu: motorun deniz yüzeyi sıcaklığı -1,1 °C altı (OISST'ye uyduruldu: buz alanı 0,957 kat, hata buz alanının %23'ü);
göller 0 °C altı ayda donar. Kara ile su arasında biniş 1 gün (VARSAYIM).

**Doğal koridor** (Pinto ve Keitt 2009'un en ucuz koridoru): 400 rastgele kara noktası (alan ağırlıklı, tohum 11),
birbirine 1200 km'den yakın 7652 çift; her çift için d_a(x) + d_b(x) ≤ 1,05 × d_ab olan hücreler sayılır; yaya grafiğinin
1, 4, 7, 10. aylarının ortalaması. Görüntü sayının %99,5 değerine bölünür. Geniş bant = yolların sık geçtiği berzah, geçit,
açık kuşak; tek bir yol değil.

## Uygulama

`Ulaşım` katmanı (kadranda İnsan grubunda) üç görünüm: rota, geçilebilirlik, doğal koridorlar. Rotada her dokunuş
numaralı yeni bir nokta olur (sahibi, 20 Aralık: "Süre ve yol katmanındaki çizgiler benim koyduğum noktalardan teker teker
hesaplansın"): yol ardışık iki nokta arasında ayrı ayrı en hızlı yoldur (Dijkstra, hedefte durur), toplam süre ve km
ayakların toplamıdır; noktaların yanında oraya varış süresi. Yol çizgisi kara, nehir, deniz parçalarına göre renkli.

21 Aralık düzeni (sahibi: "görüntü olarak çok aklıma yatmadı, erişilebilirlik olarak da sıkıntılı kullanımı. Ay
değiştirmek sorun oluyor, nokta koyduktan sonra kaldırmak sorun oluyor, ... gelen şey her yeri kaplıyor"): süre bantları
kaldırıldı (görselle dört seçenek, sahibi "D: Bant yok"); dokunuş balon ve iklim kartı açmaz; haritanın altında kart
(toplam süre ve km, ayaklar, "Geri al", "Temizle", araç seçici); ay, iklim katmanlarındaki ay cetvelinden (oynat ayları
döndürür; "Yıl" yok); bir noktaya yeniden dokunmak onu kaldırır, çift dokunuş son eylemi geri alıp yakınlaşır.
Geçilebilirlikte kart yalnız araç seçer; doğal koridor yıl boyu yaya olduğu için kartsız ve cetvelsiz. Ayrıntı kartında
"Buradan başla" (noktaları silip oradan başlar). Hesap dilimli iş kuyruğunda (her 40 bin düğümde bir), arayüz donmaz.
Bulutta CPU 4 kat yavaşlatılınca dört noktalı (üç ayaklı) bir rotanın yeniden hesabı yaya 1,3 s, nehir ve yelkenli 4,5 s;
telefonda gözle doğrulanmadı.

Veri: `ulasim_a.png` (R sınıf, G eğim çarpanı × 255, B nehir akış yönü 1-8), `ulasim_b.png` (24 bit: bit m yağışlı ay,
bit 12+m karlı ay), `ulasim_c.png` (R, G 12 bit: karada nehir o ay geçilir, suda o ay açık; B debi sınıfı),
`ulasim_koridor.png`, `ulasim.json` (ızgara, kodlar, kurallar, sınıf payları, koridor bilgisi, denetim süreleri, kaynak
sınamaları).

## Sınırlar

Kara hızlarının sistematik bir gerçek Dünya gözlem sınaması yok; değerler yazından (Tobler, Pozzi ve Robinson, Weiss,
ORBIS). ORBIS'in karayolu ve nehir süreleri sabit hızlardan hesaplandığı için onlar sınama değil, kaynaktır; yalnız açık
deniz kenarları bağımsız karşılaştırma. CLIWOC gemileri 1750-1854'ün gemileridir; sahibin çağı 16-17. yüzyıl. Kelly ve
Ó Gráda bakır kaplamanın gemileri yaklaşık üçte bir hızlandırdığını bulur; 16-17. yüzyıl gemisi bu modelden yavaş olabilir
(düzeltilmedi). Kar, buz, yağışlı ay, nehir eşiği, donma, biniş ve koridor genişliği VARSAYIM.

## Kaynaklar

- Tobler, W. (1993). Three presentations on geographical analysis and modeling. NCGIA Technical Report 93-1.
- Weiss, D. J. vd. (2018). A global map of travel time to cities. Nature 553, 333-336; Weiss vd. (2020) Nature Medicine 26, 1835-1838 (yürüme yüzeyi).
- Pozzi, F. ve Robinson, T. (2008). Accessibility mapping in the Horn of Africa. FAO.
- Scheidel, W. (2015). Orbis: The Stanford Geospatial Network Model of the Roman World; veri Meeks, Scheidel, Weiland ve Arcenas (2014), Stanford Digital Repository mn425tz9757.
- García-Herrera, R. vd. (2005). CLIWOC: a climatological database for the world's oceans 1750-1854. Climatic Change 73, 1-12; 2.1 sürümü historicalclimatology.com.
- Pinto, N. ve Keitt, T. H. (2009). Beyond the least-cost path. Landscape Ecology 24, 253-266.
- Kelly, M. ve Ó Gráda, C. (2019). Speed under sail during the early industrial revolution. Economic History Review 72, 459-480.
