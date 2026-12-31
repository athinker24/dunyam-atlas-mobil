# Ulaşım

Sahibinin isteği (20 Aralık): "yürüyüş hesaplama olayı"; kararlar: araçlar yaya, atlı, yük kervanı / araba, nehir ve
yelkenli (hepsi); görünüm noktadan süre haritası, iki nokta arası yol, geçilebilirlik haritası, doğal koridorlar (hepsi);
mevsim aylık; yolsuz arazi (yol, sahibinin yerleşimleri olursa sonra). Sonra "Başla". Araştırma, seçenekler ve kaynaklar
`belge/arastirma/ULASIM.md`'de; bu belge yöntemi, sayıları ve varsayımları tutar.

```
python -I gercek/uret/ulasim_ayar.py   # ~65 sn; gerçek Dünya ayarı -> uretim/ulasim/ayar.json (ham veri gerekir, gercek/README.md)
python uretim/ulasim/ulasim.py         # ~65 sn; Dünyam -> data/ulasim_a.png, _b, _c, _koridor.png, data/ulasim.json, ulasim_nehir.json
```

Dosyalar: `kural.py` (kurallar, komşuluk, deniz hızı, Dijkstra; ayar betiği ve üretici aynı kodu çağırır), `ayar.json`
(gerçek Dünya'da uydurulan katsayılar ve sınama sayıları; ara ürün, izlenir, elle düzenlenmez), `ulasim.py` (Dünyam
üreticisi). Girdiler: kara payı ve ince yükseklik (`maden.oku`), görünüm türleri ve örtü yapısı (`gorunum`), göller ve
nehirler (`data/su.json`), motorun bugünkü iklimi 0,25° (`uretim/buzul/_iklim_bugun025.npz`: aylık sıcaklık ve yağış),
kar dokuları (`kar_XX.png`), deniz yüzeyi sıcaklığı (`data/dolasim.png`); deniz rüzgârı ve akıntısı uygulamada zaten yüklü
olan dolaşım verisinden okunur. İklim, su, kaya, görünüm ya da arazi değişince üretici yeniden koşulur; `ayar.json` yalnız
`kural.py`'nin deniz ya da eğim kuralı değişince.

Aynı kurallar Gerçek Dünya atlasında da koşar (29 Aralık; `gercek/uret/ulasim.py`, `gercek/README.md` → "Ulaşım"):
`kural.py` ya da `ayar.json` değişince o da yeniden koşulur. Orada açık olan `kose` kuralı (gemi bir hücrelik kara dilinin
köşesinden ve üstünden geçmez) Dünyam'da kapalıdır.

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

**Nehir** (yalnız "Tekne, gemi"; 21 Aralık, sahibi: "Her nehre akış yönüne göre ve akış hızına göre dönemin şartlarına
uygun şekilde bir hız yapalım. Aynı zamanda bunlar gerçekten nehir kolunu takip etsin, göllerde vesaire de çalışsın,
denizde okyanusta da"). Önce tekne sabit hızlıydı (ORBIS v2: akıntı yönünde 65, karşı 15 km/gün) ve yan yana iki nehir
hücresi arasında her yöne geçebiliyordu: kol ile kolun yanındaki hücre ayrılmıyor, kollar arasında atlanabiliyordu.

*Ağ.* `su.json`'daki her kol 0,01° adımla örneklenir; örnek yeni bir 1/8° hücreye girince önceki hücreden bu hücreye
akış yönünde bir kenar (`ulasim.nehir_ag`). Nehir düğümleri kara hücrelerinden ayrıdır (düğüm n + k): tekne yalnız
kolun hücre sırasıyla gider, kollar birleştiği hücrede birbirine bağlanır. Kenarın km'si çizginin o hücredeki boyu
(kıvrımlarıyla). Kara hücresinden aynı hücrenin nehir düğümüne biniş 1 gün (denizdeki gibi, VARSAYIM), iniş 0. Kolun
ağzı çevresindeki (3 × 3) göl ve deniz hücrelerine, göl çıkışındaki başı göle bağlanır; nehirden göle geçiş aynı tekne,
nehirden denize geçiş gemi değişimi (biniş 1 gün, VARSAYIM). Rota çizgisi nehir kesiminde kolun kendi eğrisini izler.
23.475 kenar, 220.342 km kol.

*Akış hızı.* Manning bağıntısı v = d^(2/3) S^(1/2) / n ve süreklilik Q = w d v; yatak genişliği ayın debisinden hidrolik
geometriyle w = 7,2 Q^0,5 (Andreadis vd. 2013'ün küresel yatak genişliği veri setinin bağıntısı; katsayıları kaynağın tam
metninde doğrulayamadım), ikisinden d = (Q n / (w S^(1/2)))^(3/5) ve v = Q / (w d); n = 0,035 (Chow 1959, doğal ana yatak),
S kolun yatak eğimi. Dik yatak sığlaşır, hız eğimin 0,3. kuvvetini izler. 22 Aralık'a kadar derinlik yalnız debiden
alınıyordu (d = 0,27 Q^0,39; Moody ve Troutman 2002) ve hız eğimin karekökünü izliyordu; sahibi: "Ani yükseklik farkından
dolayı olan bazı yerler çok bozuyor. Bunun elle yapılmış olduğunu unutma. Arazi her ne kadar öyle gösterse de öyle
olmayabilir." Elle çizilmiş arazinin dik basamakları ovadaki büyük nehirleri kesik kesik çağlayan yapıyordu: Ağustos'ta
31.721 km çağlayan, 8.281 km'si 300 m altında; süreklilikle 5.322 ve 1.221 km. Eğim penceresini uzatmak (50, 100, 200 km)
eski kuralla çağlayanı artırıyor, yenisiyle %8-23 azaltıyor; 20 km kaldı. Ayın debisi
`su.json` rejiminden (yıllık debi × ayın yüzdesi). Eğim ince yükseklikten kolun boyunca 20 km pencerede; ince yükseklik
nehir boyunca basamaklı olduğu için (900 m dolayında ~20 m adımlar) profil önce düzlenir: çukur ve tümsek kaldırılır
(yukarıdan aşağı en düşük ile aşağıdan yukarı en yüksek yüksekliğin ortası), sonra her düz basamağın ortası düğüm sayılıp
düğümler arası doğrusal. Ham profilde kenarların çoğu sıfır, basamakta bir kenar dik çıkıyordu (testere dişi). Düz
basamakta eğim en az 2e-5. Gezilir kenarlarda km ağırlıklı akış hızı p10, ortanca, p90: 0,58, 1,07, 2,05 m/s; eğim 1,7e-05, 4,1e-04, 3,8e-03.

*Tekne hızı.* Sabit güçle çekiş ya da kürek, suya göre karesel dirençle: v (v ± u)² = K (v yer hızı, u akış hızı; +
akıntıya karşı, - akıntı yönünde). K, Ren'de çekme yolunda akıntıya karşı günde ~17 km'den uyduruldu (Kunow 1980:
orta çağ ve erken modern çekme teknesi 15-17 km/gün; Ren'in akış hızı yere ve debiye göre 0,7-2,9 m/s, 1,5 alındı),
günde 10 saat. Sonuç: durgun suda 44 km/gün (4,4 km/sa; İngiliz kanal atı yüklü teknede ~3 km/sa), 0,3 m/s'lik
durgun nehirde akıntı yönünde 52, karşı 37 (Drennan: oyma kayıkla durgun nehirde 40 ve 20), 1 m/s'de 71 ve 24, Ren'de
(1,5 m/s) 86 ve 17 (Kunow: Ren'de yalnız sürüklenerek 50-60, kürekle daha çok; ORBIS 65 ve 15), 2,5 m/s'de 117 ve 9.
Dünyam'da km ağırlıklı akıntı yönünde 59, 73, 103, karşı yönde 12, 23, 31 km/gün (p10, ortanca, p90).

*Kapalı.* Ayın debisi 100 m³/s altı (VARSAYIM; ~72 m genişlik, eğime göre ~0,6-1,6 m derinlik), akış hızı 3 m/s üstü (VARSAYIM; çağlayan ve
dar boğaz; Ren 2,9 m/s'ye kadar çekilirdi), kenarın iki ucunda aylık ortalama sıcaklık 0 °C altı (donuk, VARSAYIM).
Yıllık debiyle çağlayan sayılan kol 2.770 km (eski derinlik bağıntısıyla 22.283), gezilir 159.469 km. Dünyam'ın kıtası Dünya'dan yüksek olduğu için bazı büyük nehirler yayladan
denize dik iner (örnek: en uzun kollardan biri 2.800 km'de 40 m düşüp son 300 km'de ~950 m iniyor); ağzın önündeki bu
kesim tekneye kapalı, gemi oradan nehre giremez (Kongo'nun ağız çağlayanları gibi).

**Karada tekne** (21 Aralık, sahibi görselle sorulan üç seçenekten "C: Nehirde kal"). "Nehir ve yelkenli" aracında
kara hızı yayanın üçte biri (`kural.SU_KARA`, VARSAYIM: tekne ve yük karadan taşınır). Önce yaya hızıydı ve akıntıya karşı
yolculukta kıvrımlı nehirde çekilmek düz yürümekten yavaş kaldığı için rota sık sık karaya kayıyordu: 12 büyük kolda 24
rotada nehirde geçen yol payı akıntı yönünde 0,72 ve karşı yönde 0,43 (Nisan); üçte birle 0,77 ve 0,72, Ağustos'ta 0,94
ve 0,80. Rota artık karaya yalnız nehre ya da kıyıya varmak, kapalı kesimi aşmak ya da kısa bir kıvrımı kesmek için
çıkar. Bedeli: nehirler donukken (kışın, kuzeyde ilkbaharda) kara yolu çok yavaşlar; örnek bir 650 km'lik yukarı yolculuk
Ağustos'ta 19, Nisan'da 192, Ocak'ta 249 gün. Karada yolculuk için Yaya, Atlı ya da Kervan seçilir.

Kartta her ayağın karada geçen yolu nedenine göre yazılır: kara adımının iki ucu açık nehir hücresiyse "kestirme"
(kıvrımı kesmek); değilse adımın çevresine (±3 hücre, ~40 km) bakılır: açık nehir varsa "nehre ya da kıyıya varış",
çevredeki nehirlerin hepsi bu ay kapalıysa en çok görülen neden ("nehir donuk", "debi düşük", "çağlayan"), nehir yoksa
varış. 5 km altındaki pay yazılmaz. Haritada ayın kapalı kesimleri koyu kılıf üstünde seyrek gri kesik çizgiyle çizilir
(Nisan 12.543, Ağustos 9.712 kenar; Ağustos'takilerin çoğu debisi 100 m³/s altındaki küçük kollar).

**Deniz** (yalnız "Nehir ve yelkenli"; karada yayanın üçte biri). Yelkenli hızı rüzgâr hızı ve rüzgâra göre rota açısından:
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

Uygulamada (22 Aralık, sahibi görselle sorulan seçeneklerden "A: Bant, karartılmış zemin") bütün kara karartılır ve
yoğunluk magma rampasıyla çizilir (koyu mor, kırmızı, turuncu, açık sarı; değer^0,6); önceki sarı-turuncu bant aynı
tonlardaki araziyle karışıyordu. Seçilmeyen seçenek: her çiftin tek en ucuz yolunu saymak (eşit yollar arasında seçim
için maliyete σ = 0,25 log-normal gürültü) yol ağı gibi çizgiler veriyordu; sahibi bantı tuttu.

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

Veri: `ulasim_a.png` (R sınıf, G eğim çarpanı × 255, B nehir akış yönü 1-8, yalnız işaret), `ulasim_b.png` (24 bit: bit m yağışlı ay,
bit 12+m karlı ay), `ulasim_c.png` (R, G 12 bit: karada su o ay donuk değil, suda o ay açık; B debi sınıfı),
`ulasim_nehir.json` (nehir ağı: düğüm hücreleri, kol kenarları, debi, eğim, kol eğrisindeki yer, rejim, göl ve deniz bağları;
yalnız ulaşım katmanı açılınca indirilir, ~1,1 MB, sıkıştırılmış ~0,4 MB),
`ulasim_koridor.png`, `ulasim.json` (ızgara, kodlar, kurallar, sınıf payları, koridor bilgisi, denetim süreleri, kaynak
sınamaları).

## Sınırlar

Kara hızlarının sistematik bir gerçek Dünya gözlem sınaması yok; değerler yazından (Tobler, Pozzi ve Robinson, Weiss,
ORBIS). ORBIS'in karayolu ve nehir süreleri sabit hızlardan hesaplandığı için onlar sınama değil, kaynaktır; yalnız açık
deniz kenarları bağımsız karşılaştırma. CLIWOC gemileri 1750-1854'ün gemileridir; sahibin çağı 16-17. yüzyıl. Kelly ve
Ó Gráda bakır kaplamanın gemileri yaklaşık üçte bir hızlandırdığını bulur; 16-17. yüzyıl gemisi bu modelden yavaş olabilir
(düzeltilmedi). Kar, buz, yağışlı ay, nehir eşiği, donma, biniş ve koridor genişliği VARSAYIM. Nehir teknesinin gücü (K)
tek bir kaynaktan (Ren çekme teknesi) ayarlı, akış hızının nehir nehir gerçek Dünya sınaması yok; Manning n'si ve
genişlik bağıntısı her nehirde aynı; elle çizilmiş arazinin kalan dik basamakları birkaç kısa çağlayan bırakır; 3 m/s çağlayan eşiği VARSAYIM. Bulutta CPU 4 kat yavaşlatılınca en uzun kollardan
biri boyunca 2.600 km'lik tekne rotası 0,25 s (eski kuralla 0,16 s); telefonda gözle doğrulanmadı.

## Kaynaklar

- Tobler, W. (1993). Three presentations on geographical analysis and modeling. NCGIA Technical Report 93-1.
- Weiss, D. J. vd. (2018). A global map of travel time to cities. Nature 553, 333-336; Weiss vd. (2020) Nature Medicine 26, 1835-1838 (yürüme yüzeyi).
- Pozzi, F. ve Robinson, T. (2008). Accessibility mapping in the Horn of Africa. FAO.
- Scheidel, W. (2015). Orbis: The Stanford Geospatial Network Model of the Roman World; veri Meeks, Scheidel, Weiland ve Arcenas (2014), Stanford Digital Repository mn425tz9757.
- García-Herrera, R. vd. (2005). CLIWOC: a climatological database for the world's oceans 1750-1854. Climatic Change 73, 1-12; 2.1 sürümü historicalclimatology.com.
- Pinto, N. ve Keitt, T. H. (2009). Beyond the least-cost path. Landscape Ecology 24, 253-266.
- Kelly, M. ve Ó Gráda, C. (2019). Speed under sail during the early industrial revolution. Economic History Review 72, 459-480.
- Manning, R. (1891); Chow, V. T. (1959). Open-Channel Hydraulics. McGraw-Hill (pürüzlülük tablosu).
- Moody, J. A. ve Troutman, B. M. (2002). Characterization of the spatial variability of channel morphology. Earth Surface Processes and Landforms 27, 1251-1266.
- Andreadis, K. M., Schumann, G. J.-P. ve Pavelsky, T. (2013). A simple global river bankfull width and depth database. Water Resources Research 49, 7164-7168.
- Herzog, I. (2014). Least-cost paths: some methodological issues. Internet Archaeology 36 (§5.4 su yolu: Kunow 1980 çekme ve Ren hızları, Drennan oyma kayık hızları).
- Leopold, L. B. ve Maddock, T. (1953). The hydraulic geometry of stream channels and some physiographic implications. USGS Professional Paper 252.
