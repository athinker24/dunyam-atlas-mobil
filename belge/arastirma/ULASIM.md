# Ulaşım (yürüyüş, kara, nehir, deniz): araştırma

20 Aralık. Sahibi: "yürüyüş hesaplama olayı falan vardı ya yapabiliriz demiştin. Ona bakalım. Direkt yapma ama". Bu belge
yalnız araştırma ve karar soruları; kod yok. Öneri ilk kez 19 Aralık'ta "Ulaşım ve yollar" diye geçti (Tobler'in yürüyüş
formülü, geçitler, nehirler, limanlar, yelkenli rotaları; "buradan oraya kaç gün").

## 1. Yöntem ailesi: sürtünme yüzeyi ve en ucuz yol

Bugünkü küresel erişilebilirlik haritaları (Weiss vd. 2018, Nature 553: 333-336) her hücreye bir geçiş hızı verir
(sürtünme yüzeyi, dakika/metre), sonra en ucuz yol algoritmasıyla her hücreden hedefe süreyi bulur. Aynı yapı geçmiş için
de kullanılır: ORBIS (Scheidel ve Meeks, Stanford) Roma dünyasını yollar, gezilebilir nehirler ve 1.026 yönlü deniz
rotasıyla bir ağ olarak kurar; deniz rotaları aylık rüzgâra, akıntı ve dalga sınırlarına bağlıdır; çıktı süre ve
maliyettir, mevsime ve araca göre değişir. Dünyam için ikisinin karışımı uygun: karada ızgara üstünde sürtünme yüzeyi,
nehir ve denizde yönlü kenarlar.

## 2. Kara: eğim ve zemin

- **Eğim:** Tobler (1993) yürüyüş formülü, hız = 6 · e^(-3,5 · |eğim + 0,05|) km/sa; düzde 5 km/sa, hafif inişte en hızlı.
  Yolsuz arazide 0,6 ile, atlıda 1,25 ile çarpılır. Yönlüdür (çıkış ile iniş farklı).
- **Bilinen zayıflık:** Tek çarpanlı yolsuz düzeltme bitki örtüsünü ayırmaz (Wood vd. 2023, arXiv 2303.16065: çalılık
  ile çayır aynı sayılıyor). Bataklık, kum, sık orman, kar için ayrı katsayı gerekir; Soule ve Goldman (1972) arazi
  katsayıları bunun klasik kaynağı (tablolarına bu turda ulaşamadım).
- **Günlük menzil (16-17. yüzyıl düzeyi):** Boyer'in 14. yüzyıl Fransa kayıtları: yaya ~30 mil (~48 km)/gün, atlı 30-40
  mil; yüklü yaya 8 saatte ~30 km, engebede yarıya iner (Rodrigue, Geography of Transport Systems); araba düz ve iyi yolda
  ancak ~30 mil/gün. Bu sayılar koşulların ortalamasıdır; eğim ve zemin çarpanları ayrıca uygulanır.

## 3. Nehir ve deniz

- **Nehir:** akıntı yönünde hızlı, karşı yönde yavaş; gezilebilirlik debiye ve eğime bağlı (çağlayan, kış donması).
  Dünyam'da `data/su.json` nehirleri ve debisi var.
- **Deniz:** yelkenli hızı rüzgâr hızına ve rüzgâra göre rotaya bağlıdır (kutup diyagramı). Kelly ve Ó Gráda (UCD WP17/10)
  CLIWOC'un 280.000 günlük seyir defteri kaydıyla (1750-1850) gemi hızını rüzgâr kuvvetine göre ölçtü; bakır kaplama
  sonrası hız ~1/3 arttı. Kutup diyagramı bu kayıtlardan kurulabilir. Mayflower 3.300 mili 57 günde aldı (~2 mil/sa
  ortalama). Dünyam'da aylık rüzgâr (dolaşım) ve elle tanımlı akıntılar var.

## 4. Gerçek Dünya'da sınama

- **Yol tahmini zayıftır:** en ucuz yol, bilinen Roma yollarıyla Yakın Doğu'da ancak ~%25 örtüşür ve eğim tabanlı
  işlevler (Tobler dahil) eğimsizden iyi çıkmaz (UAB ddd 326480); Sardinya'da yol, enerji en azından çok önceki
  yerleşim ve rotalarla açıklanır (J. Archaeol. Method Theory, s10816-023-09621-w). Yani "doğal koridor" haritası bir
  yatkınlıktır, gerçek yolların yeri değildir.
- **Süre sınanabilir:** ORBIS'in v2 kenar tabloları (Stanford purl mn425tz9757) kesim başına süreyi verir; aynı
  kurallar gerçek Dünya'da Akdeniz'de koşulup ORBIS süreleriyle karşılaştırılabilir. Deniz için CLIWOC.

## 5. Dünyam'daki girdiler

Yükseklik ve eğim (ince ızgara), bitki örtüsü (biyom ve yapı: orman, çalı, otlak), yer şekli (kum denizi, sulak alan),
aylık kar örtüsü (`data/kar_01..12.png`), nehirler ve debi (`su.json`), göller, aylık rüzgâr, akıntılar, buzullar. Yerleşim
ve yol yok: Dünyam'da insan altyapısı hiç tanımlı değil.

## 6. Açık kararlar (sahibine sorulacak)

1. Hangi ulaşım araçları (yaya, atlı, yük hayvanı kervanı, araba, nehir teknesi, yelkenli).
2. Uygulamada ne görünür: (a) dokunulan noktadan her yere süre haritası (eş zaman eğrileri), (b) iki nokta arası en
   hızlı yol ve gün sayısı, (c) sabit geçilebilirlik haritası, (d) doğal koridorlar.
3. Mevsim: yıl ortalaması mı, aylık mı (kar, muson rüzgârı, nehir donması).
4. Yol: yolsuz arazi mi, yoksa koridorlardan türetilmiş varsayımsal yollar mı (VARSAYIM; yerleşim yok).
5. Hesap nerede: telefonda anlık (dokunulan noktadan ~1/15° ızgarada en ucuz yol, tahminen 1 sn altı; ölçülmedi) ya da
   önceden üretilmiş haritalar.

## 6.1 Sahibinin kararları (20 Aralık)

- Araçlar: yaya, atlı, yük kervanı / araba, nehir ve yelkenli (hepsi).
- Görünüm: noktadan süre haritası, iki nokta arası yol, geçilebilirlik haritası, doğal koridorlar (hepsi).
- Mevsim: aylık.
- Yol: yolsuz arazi; yol, sahibinin yerleşimleri olursa sonra.

## 6.2 Aşamalar (20 Aralık'ta üçü de yapıldı; yöntem, sayılar ve varsayımlar `uretim/ulasim/README.md`)

1. Gerçek Dünya'da ayar: kara hızları (eğim, bitki örtüsü, sulak alan, kum, kar) ve nehir ve yelkenli hızları; ORBIS v2
   kenar süreleriyle (Akdeniz) ve CLIWOC gemi hızlarıyla karşılaştırma.
2. Dünyam'ın aylık sürtünme yüzeyleri (araç başına) ve deniz için aylık rüzgâr ve akıntı alanı: `uretim/ulasim/`.
3. Uygulama: geçilebilirlik haritası (sabit), telefonda anlık en ucuz yol (dokunulan noktadan süre haritası; iki nokta
   arası yol), önceden üretilmiş doğal koridor haritası. 20-21 Aralık'ta sahibinin isteğiyle değişti: süre haritası
   kaldırıldı ("D: Bant yok"); rota sahibinin koyduğu noktalar arasında ayak ayak, ay cetvelde, araç alttaki kartta
   (`uretim/ulasim/README.md` "Uygulama").
4. Nehir teknesi (21 Aralık, sahibi: "Her nehre akış yönüne göre ve akış hızına göre dönemin şartlarına uygun şekilde
   bir hız yapalım. Aynı zamanda bunlar gerçekten nehir kolunu takip etsin, göllerde vesaire de çalışsın"): sabit ORBIS
   hızları yerine debi ve yatak eğiminden akış hızı (Manning), akış hızından çekme ya da kürekle yer hızı; tekne
   `su.json` kolunun kendi hücre sırasıyla gider, göl ve deniz bağları kolun ucunda (`uretim/ulasim/README.md` "Nehir").
   Sonra (21-22 Aralık, sahibinin görselle seçtikleri): tekne kipinde kara hızı yayanın üçte biri ("C: Nehirde kal"),
   kartta karaya çıkışın nedeni ve haritada kapalı kesimler ("Evet, göster"); akış hızı süreklilikle (genişlik debiden,
   derinlik eğimden çözülür), çünkü elle çizilmiş arazinin basamakları ovadaki nehirleri çağlayan yapıyordu.
5. Doğal koridor görünümü (22 Aralık, "A: Bant, karartılmış zemin"): veri aynı, kara karartılır, yoğunluk magma rampasıyla.

## 7. Kaynaklar

- Tobler, W. (1993). Three presentations on geographical analysis and modeling. NCGIA Technical Report 93-1.
- Weiss, D. J. vd. (2018). A global map of travel time to cities. Nature 553, 333-336.
- Scheidel, W. (2015). Orbis: The Stanford Geospatial Network Model of the Roman World. SSRN 2609654.
- Arcenas, S. (2021). Mare ORBIS: a network model for maritime transportation in the Roman world.
- Kelly, M., Ó Gráda, C. (2017). Speed under sail during the early industrial revolution. UCD WP17/10.
- Wood, A. vd. (2023). Improved prediction of hiking speeds using a data driven approach. arXiv 2303.16065.
- Rodrigue, J.-P. The Geography of Transport Systems, "The Performance of Pre-industrial Means of Transportation".
