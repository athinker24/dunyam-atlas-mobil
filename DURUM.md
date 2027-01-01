# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 1 Ocak 2027. Kalıcı kurallar `CLAUDE.md`'de; ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv; §1 8 Aralık'a kadar, §6 9-17 Aralık, §8 18-22 Aralık, §9 23-25 Aralık, §10 23-26 Aralık).

## Yayında (main) özeti

- **Katmanlar:** Sıcaklık, Yağış, Köppen, Kar, Dolaşım (akıntılar hareketli), Yeryüzü (Yükseklik, Levhalar, Kaya, Görünüm,
  Maden, Tehlike), Bitki, Toprak, Tarım, Hayvanlar, İnsan (Ulaşım), su kaplaması; sınıflı katmanlarda lejant süzgeci.
  İklim: muson 0,4, kış fırtınası kapalı, çözünürlük 0,25°. Arazi: sahibin Merak 16k haritası (`tuval-16k`).
- **Tehlike** (18-20 Aralık): on tehlike, gerçek Dünya'da ayarlı (GEM, GVP, NOAA, JRC, GFED5, IBTrACS, NCEP, NASA heyelan);
  çığ ve ani sel gözlemsiz VARSAYIM; deprem fay terimiyle. Ayrıntı `uretim/tehlike/README.md`, `belge/arastirma/TEHLIKE.md`.
- **Ulaşım** (20-22 Aralık): yaya, atlı, kervan, nehir ve yelkenli; aylık. Görünümler: rota (dokunulan noktalardan,
  telefonda Dijkstra; haritanın altında kart), geçilebilirlik, doğal koridorlar (karartılmış zemin, magma rampası).
  Tekne nehir kolunu izler (`data/ulasim_nehir.json`); hız akış hızından (Manning ve süreklilik, Ren çekme teknesine
  ayarlı), debi 100 m³/s altı, akış 3 m/s üstü ve donuk ay kapalı; tekne kipinde kara hızı yayanın üçte biri, kartta
  karaya çıkışın nedeni, haritada kapalı kesimler kesik gri. Gerçek Dünya ayarı `gercek/uret/ulasim_ayar.py`
  (CLIWOC yelkenlisi, SRTM eğimi, OISST deniz buzu). Ayrıntı `uretim/ulasim/README.md`, `belge/arastirma/ULASIM.md`.
- **Gerçek Dünya atlası** ayarlardan ("Gerçek Dünya atlası").
- **Gök kipi** (23-26 Aralık; karttaki "Buradan göğe bak" ya da haritadaki ay düğmesi): üç ay, evreler, tutulmalar, uzay görünümü,
  70 görünüm türüne göre 3B zemin. Haritada tutulma yolu, örtülme ve ay buluşması (`tutulma.js`). Yöntem `uretim/gok/README.md`, arayüz
  `uygulama/README.md` → "Gök kipi".
- **Kıyı ve renk sınırları yakında** keskin (23 Aralık): kıyı sahibin 16k haritasından, ince girinti üretilmiş (`uygulama/README.md`).
- **Yatak değiştirme riski** (23 Aralık): Tehlike > Su > Yatak; gerçek Dünya'da 174 olaya ayarlı (`uretim/tehlike/README.md`).
- **Dünyam'ın kendi hayvanları** (25-26 Aralık): karada 118 yaşayan ve 2 sönen, denizde 23, gölde 6 tür. "Kaç tür" haritası (yalnız kara), yer,
  deniz ve göl kartında türler, hayvan sayfası, 12 dönemlik göç haritası, "Bütün hayvanlar" listesi. Yerler `goc-ve-evrim-simulasyonu`
  reposunda bu atlastan hesaplandı; avcı balinanın avlanma payı ile göl türlerinin bugünkü yeri burada. Atlas değişirse uygulama "yerleri eski"
  yazar, ama yalnız deniz sıcaklığını ya da akıntıyı değiştiren iş yakalanmaz. `uretim/hayvan/README.md`.
- **Gerçek Dünya'da "Buradan bak"** (26 Aralık): uydu görüntülü 3B arazi, gerçek Güneş, Ay ve yıldızlar, yer adları, en yakından uzağa
  fotoğraflar. Keskin görüntü sahibin kendi Esri anahtarıyla; anahtar telefonda durur, her adreste ayrı girilir, en çok bir yıl geçerli.
  `gercek/README.md` → "Buradan bak".
- `sw.js` `AD` v49; uygulama testi 143/143 (yerelde). GitHub testi 30 Aralık'ta `yerden-bak`ta yeşil. GitHub testi 29 Aralık'ta aynı kodda iki koşuda da kırmızı: düşenler koşudan koşuya değişiyor,
  ikisinde de düşen gök akışı (makine 1,5 saniyede 2-3 kare çiziyor). Ötekilerin nedeni kanıtlanmadı.
- **29 Aralık'ta yayına alındı** (`kart-gecis`, 28-29 Aralık): balondan ayrıntı kartına takılmasız geçiş; sürükleme, yakınlaşma ve uzağa basmada
  takılma giderildi (büyük görseller işçide çözülür); Kar katmanında karsız yere basınca çıkan hata düzeldi. İki atlasta; test 135/135.
  Hızlı savurmada sekme giderildi (kayma adımı ekranın kare saatinden, üst tuvaller ekrandan taşan payla
  çiziliyor, rüzgâr çizgileri haritaya bağlı, parçacıklar haritayla kayıyor: yeni açılan kenar boş kalmıyor).
  Telefondaki akıcılık sahibin gözüyle doğrulanacak. GitHub testi 29 Aralık'ta bazı koşularda gök kipinde düştü (yayındaki sürüm de);
  sonra geçti: oradaki makinenin yavaşlığı.
- **29 Aralık'ta yayına alındı** (`gercek-ulasim`, 29 Aralık; `kart-gecis`'in üstünde, onu da içerir): Gerçek Dünya atlasında Ulaşım katmanı.
  Dünyam'ın kuralları, dar boğazlar, ayrı iş parçacığında rota. `gercek/README.md` → "Ulaşım".
- **29 Aralık'ta yayına alındı** (`optimizasyon`, 29 Aralık; `gercek-ulasim`'in üstünde, onu da içerir): iki atlasın optimizasyonu. Dünyam'ın açılışı
  (CPU x4) 6,1 sn yerine 3,6 sn; Gerçek Dünya'da boyanmış döşeme sızıntısı kapandı, Ulaşım'ın ilk açılışı 1,7 sn donmuyor. Görüntü değişmedi.
  `uygulama/README.md` → "Harita çizimi", `gercek/README.md` → "Optimizasyon". Telefondaki etkisi sahibin gözüyle doğrulanacak.
- **30 Aralık'ta yayına alındı** (`yerden-bak`): Gerçek Dünya'da "Buradan bak" → "Yerden": 360° ve düz sokak fotoğrafları (Panoramax; sahibin
  anahtarıyla Mapillary), Google Street View düğmesi. Test 143/143. Mapillary gerçek anahtarla burada denenmedi. Anahtar kaydedilmeden
  sınanır (Client Secret boş liste döndürüyordu; sahibinin gördüğü sorunun muhtemel nedeni, doğrulanmadı). `gercek/README.md` → "Yerden".
- **Dalda** (`arazi-paket`, 30 Aralık): sahibi Gaea ve Blender'la ilk ayrıntılı araziye başlıyor; yer Kaynak Sırası'nın çanağa bakan yamacı (44,24°K 3,56°B, 50 km).
  Gaea paketi ve kılavuz `uretim/arazi/`. İlk Gaea çıktısı (4096, EXR, sahibinin bilgisayarında; repoda yok) 31 Aralık'ta ölçüldü: kenarlar atlasla en çok 7 m farklı, doruk 2.946 m (atlas 2.975),
  dağda vadiler ortalama 285 m oydu, ova ortalama 16 m doldu. Kusur: batı kenarındaki 4 km'lik geçiş vadileri kesiyor. Blender sahnesi 31 Aralık'ta kuruldu (`uretim/arazi/blender/`): bozkır sırtından
  karlı doruğa bakış, sahibi "360° panorama yapalım" dedi.
  31 Aralık'tan beri uygulamayı da değiştirir: haritada dağ işareti, dokununca Kaynak Sırası'ndan 360° manzara, arkasında canlı üç aylı gök (`panorama.js`,
  `data/panorama*`, `sw.js` v50); görüntü 6144 piksel (1,9 MB) ve yakınlaşınca inen 16384 piksellik ufuk şeridi (8 parça, 3,8 MB); test 147/147. Gökteki kahverengi çizgiler için düzeltme telefonda doğrulanacak (burada eski kodla da çıkmıyordu). Kusur: doğuda çanak pusta düz gri. Sahibi 1 Ocak: "Bayağı güzel oldu bence"; yayına alınması için sözü bekleniyor.
  İkinci yer 1 Ocak'ta seçildi: çöl kıyısında dağ (`col_kiyisi`, 23,08°K 1,61°D). Gaea paketi hazır, sahibinin laptopta Gaea adımı bekleniyor; Blender'da deniz, çıplak kaya ve çöl zemini yeni yapılacak.
- Dalların ayrıntısı: `belge/gecmis/GUNLUK.md` §6 ve §8 (9-22 Aralık), §9 (hayvanlar), §10 (gök, deniz, "Buradan bak").

## Açık işler

- **Dünyam'da gemi 14 km'lik (bir hücre) kara dilinin üstünden atlayabiliyor** (29 Aralık'ta gerçek Dünya'da bulundu, orada düzeldi):
  düzeltme `kural.py`'de hazır (`kose`), Dünyam'da açmak `uygulama/app.js` ve `data/ulasim.json` ile birlikte olur; sahibinin kararı.
- **Sıradaki:** canlı yaşamda insan konusu, ayrı ve en sona (sahibinin kararı).
- **Rota kıyı yerine dağdan geçiyor** (21 Aralık; sahibi: "Buna sonra bakarız"). Neden: Nisan'da kıyı ormanı yağışlı ay cezasıyla
  10 km/gün (orman 0,3 × 2/3), açık yayla eğimle bile 20-30 km/gün (2-12°D, 33-41°K ölçüldü). Seçenekler: yağışlı ay
  cezasını kapalı örtüde uygulamamak (kıyı ormanı 15 km/gün) ya da orman çarpanını yükseltmek (kaynaksız VARSAYIM); ikisi
  de görselle sorulacak.
- **Telefonda gözle denenmedi:** ulaşımın su kipinde hız (CPU 4 kat yavaşlatmada uzun nehir rotası 0,25 s); kara
  hızlarının gözlem sınaması yok; CLIWOC gemileri 1750-1854'ün, sahibin çağından hızlı olabilir.
- **Geçici resim:** Desmostylus ve dev deniz kaplumbağası; sahibinden yeni resim bekleniyor (`uretim/hayvan/README.md`).
- **Tür reposunun belgeleri:** avcı balinanın alanı orada 100 km avlanma payı olmadan yazılı; hesabın ara dosyaları repoda yok.
- **Tehlikede yapılmayan:** Gerçek Dünya atlasında tehlike haritası; birleşik haritada lejant süzgeci ve uzak ölçek
  genel haritası.

## Sahibinin kararını bekleyen

- **Gök:** ayların adları (şimdilik iç, orta, büyük), takvimin başlangıcı.
- **Dallar** (26 Aralık'ta tam geçmişle sayıldı; bulut oturumu silemez, 403; GitHub → Branches): 111 dalın 89'u bütünüyle main'in içinde,
  silinebilir. Kendine ait commit'i olan, silinirse o commit'leri giden 22 dal: `relief-16k`
  (birleştirilmesi önerilmiyor), `gercek-yasam`, `bulut-kapali-k8`, `gorunum-arastirma`, `bozkir-hedef`, `deney-akdeniz-bati`,
  `deney-bozkir`, `deney-dunya-k10`, `arazi-ana-4`, `arazi-ana-5-koprusuz`, `arazi-ana-10`, `arazi-tarih` ve `arazi-tarih-2` ... `-10`,
  `chore/doc-exploration-15387891262814060215`. İçerikleri main'e başka yoldan girmiş olabilir; tek tek bakılmadı. Sığ klonda bu sayım
  yanlış çıkar (`git rev-parse --is-shallow-repository`).

## Telefonda bakılacak

- Tehlike katmanı (birleşik harita renkleri, iki satırlı seçici, karttaki bölüm).
- Hayvanlar: göç haritası, uzun listede kaydırma, denize ve göle dokunma. Gerçek Dünya'da "Buradan bak": akıcılık, ana adreste anahtar. Gök kipi ve tutulma yolu: dokunuş, akıcılık. Yakında keskin kıyı: akıcılık.
- Ulaşım: tekne rotası ve kapalı nehir kesimleri, doğal koridorların yeni renkleri.
- Levhalar katmanının yeni görünümleri (Kabuk blokları, Okyanus tabanı) ve Geçmiş zaman çubuğu.
- Paletli katmanlar ve Köppen yakında sınıf seçimiyle çiziliyor (`katSec`, `sinifSec`); yazılımsal GPU'da ana çizim
  ~83 → ~117-150 ms ölçüldü, telefon GPU'sunda gözle bakılmadı.

## Bilinen engeller

- Dal silme ve GitHub API ile yazma bu oturumdan kapalı (403).
- Arazi değişikliği için tuvali `.glb`'den üreten ve akıntıları kıyıdan türeten araçlar repoda yok
  (`uretim/iklim/README.md` → "Arazi değişince").
- Gerçek Dünya üreticileri ham veri ister (`gercek/_ham/`, ~380 MB, `gercek/uret/indir.sh`); bulut oturumunda bir kez
  indirildi, oturum kapanınca gider.
