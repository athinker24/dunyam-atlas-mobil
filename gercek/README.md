# Gerçek Dünya atlası

Dünyam uygulamasının görünümünde, gerçek Dünya'nın atlası. Açmak: `gercek/`
(yayında `.../gercek/`, Dünyam'ın ayarlarında "Gerçek Dünya atlası").
Uygulama `gercek/index.html`, `app.js`, `gercek.css`; görünüm Dünyam'ın
`style.css`'inden. Veri `gercek/veri/`, önceden üretilmiş döşemeler.

## Çözünürlük

Harita eşit dereceli döşemelerden çizilir (seviye z'de dünya 1024·2^z piksel,
döşeme 512 piksel). Ekvatorda bir piksel:

| katman | en ince seviye | piksel | kaynak |
|---|---|---|---|
| Köppen-Geiger | z5 | ~1.2 km (~1.5 km²) | Beck vd. 2023, 1991-2020, 1 km |
| zemin (arazi rengi, deniz derinliği), kabartma | karada z5, denizde z4 | ~1.2 km, denizde ~2.4 km | ETOPO 2022, 30″ (~0.93 km) ve 60″ |
| aylık sıcaklık, yağış, kar örtüsü | z3 | ~4.9 km | WorldClim 2.1, 1970-2000, 2.5′ (~4.6 km) |
| kart için yükseklik | karada z4, denizde z2 | ~2.4 km, denizde ~9.8 km | ETOPO 2022 30″, 4 m adım |
| deniz yüzeyi sıcaklığı ve buz | 0.5° | ~55 km | NOAA OISST v2.1, 1991-2020 |
| okyanus akıntıları | 0.5° | ~55 km | NOAA GDP şamandıra iklimsel ortalaması (Laurindo vd. 2017) |
| rüzgâr | 1° (kaynak ~1.9°) | ~110 km | NCEP/NCAR Reanalysis 1, 10 m, 1991-2020 |
| göller, nehirler, buzullar, sınırlar | çizgi | 1:10 milyon | Natural Earth |
| il sınırları | çizgi, 0.005° | | Natural Earth 10m admin-1 |
| ilçe sınırları | çizgi, 0.001° | | geoBoundaries CGAZ ADM2 (~49 bin birim) |
| yer adları, çevrimdışı arama | ~40 bin yer | | Natural Earth (Türkçe adlar) ve GeoNames cities15000 |

## Yaşanabilirlik (`gercek-yasam` dalı)

Yaşam sekmesi → Yaşanabilirlik. Dünyam'ın endeksi (`YASAM.md`, `yasam/yasam.py`) gerçek Dünya
verisiyle: etkenler, ağırlıklar, eşikler ve birleşim AYNI (üretici `gercek/uret/yasanabilirlik.py`
Dünyam'ın `etkenler()`, `birlestir()`, `hastalik_aylari()` fonksiyonlarını doğrudan çağırır).
Değişen yalnız girdiler: WorldClim 2.1 aylık iklim, ETOPO 2022 30″ yükseklik, aynı su dengesi
(Oudin PE, kar ve 150 mm toprak kovası; Dünya'nın atmosfer üstü ışınımıyla), HWSD v2 toprak
türleri (birim bileşenlerinin paylarıyla; kent toprağı Technosol en yakın doğal toprakla
doldurulur; Dünyam'da olmayan WRB türlerinin verimliliği aynı ölçekte yargı), HydroRIVERS
nehirleri (ortalama debi ≥ 10 m³/s; sınıf 200 ve 2000 m³/s), Natural Earth gölleri, PB2002 levha
sınırları, Smithsonian GVP Holocene volkanları (30 km). Izgara 2.5′ (~4.6 km); Dünyam'ın hücre
cinsinden yarıçapları (~9.7 km) km'ye çevrildi, uzaklıklar küre üstünde. Harita z3 (~4.9 km),
kartın sınıf ve puanı z3, etkenleri z2 (~9.8 km). İki nehir çevresi seçeneği Dünyam'daki gibi.

Sonuç (kara alanına göre): yaşanmaz %41.6, çok zor %12.0, zor %15.5, orta %15.6, elverişli %4.2,
çok elverişli %1.2, buz %10.0; kara ortalaması 30.1 (Dünyam 56.0).

Sağlama (Dünyam'ın YASAM.md'deki bölgeleri, bu kez gerçek ızgaradan):

| bölge | Dünyam'daki ezbere sağlama | gerçek veriyle |
|---|---|---|
| Po ovası | 96 | 88 |
| Kuzey Çin ovası | 96 | 92 |
| Paris havzası | 91 | 91 |
| Ukrayna bozkırı | 85 | 87 |
| Nil vadisi | 83 | 83 |
| Mezopotamya | 82 | 83 |
| Etiyopya yaylası | 80 | 58 |
| Yunnan yaylası | 72 | 83 |
| Ganj ovası | 67 | 59 |
| Amazon | 42 | 32 |
| Kanada kalkanı | 21 | 17 |
| Sibirya taygası | 2 | 0 |
| Sahra içi | 0 | 0 |
| Tibet platosu | 0 | 0 |

Ek noktalar: ABD Ortabatı 92, Pampa 90, Konya ovası 97, Meksika yaylası 78, Polatlı 72, İsfahan 63,
Kongo havzası 61, Bengal deltası 57, Java 42, Kayseri 15.

Bilinen sapmalar (düzeltilmedi; modeli bölgelere uydurmak olurdu):
- **Eğim gerçek arazide daha sert işler.** Aynı ölçüyle (m / 9.7 km, ~19 km yumuşatma) kara
  eğiminin medyanı Dünya'da 40, Dünyam'da 29; 90. yüzdelik 212 ve 142. Arazi etkeni 0.5'in altında
  kalan kara Dünya'da %16, Dünyam'da %8. Dağlık platolar (Anadolu'nun kenarları, İran, Etiyopya)
  bu yüzden sert. Yumuşatma yarıçapı tek bir yanardağın yamacını çevresindeki ovaya yayıyor:
  Kayseri, Erciyes'in eteğinde, 15 puanla "yaşanmaz" (arazi etkeni 0.05); 60 km batıdaki düz
  ovalar orta ve elverişli.
- **Sıcak ve nemli yoğun bölgeler düşük.** Ganj 59, Bengal 57, Java 42: Dünyam'ın modelinde de
  bilinen sapma (YASAM.md): sıcaklık nişinin kenarı ve sıtma mevsimi; yılda iki ürünlük pirinç
  tarımı modelde yok.
- **İklim 1970-2000.** WorldClim normalleri; Köppen katmanı 1991-2020.
- Tehlike etkeni yalnız levha sınırına ve volkana bakar (Dünyam'daki gibi); gerçek sismik tehlike
  haritası (GEM) değil.

## Sınırlar

Ayarlardaki "Sınırlar" açıkken ülke sınırları her ölçekte (Natural Earth kara sınırı çizgileri, 0.001°; kıyı çizgisi sınır diye çizilmez, tartışmalı sınırlar kesik), il ve eyalet sınırları (kesik çizgi) ~8 km/piksel yakınında, ilçe sınırları ~2 km/piksel yakınında çizilir; il adları büyük harfle, ilçe adları daha yakında. Döşemeli (`veri/idari/1/` 45°, `veri/idari/2/` 22,5°), yalnız ekrandaki döşemeler yüklenir; en büyük ilçe döşemesi 1,6 MB (sıkıştırılınca ~0,6 MB). Kartta "Yer:" satırı ilçe, il ve ülkeyi verir. İl ve ilçe çizgileri yalnız iç sınırlardır (aynı ülkedeki iki birimin ortak kenarı); kıyı ve ülke sınırı bu katmanda yok. İki kademe farklı kaynaklardan geldiği için il çizgisi ile ilçe çizgisi bazı yerlerde birkaç yüz metre ayrışır.

## Yer arama

Büyüteç düğmesi. Yazdıkça `veri/yerler.json`'da arar (~40 bin yer: Natural Earth yerleşimleri Türkçe adlarıyla, GeoNames'te nüfusu 15 binden büyük yerleşimler, Natural Earth dağ, doruk, deniz, göl, nehir, çöl, ada adları; Türkçe karakter ve aksan duyarsız). Ara tuşu ya da "OpenStreetMap'te ara" düğmesi aynı sözcüğü OpenStreetMap'in Nominatim hizmetine sorar (köy, mahalle, doruk, her şey). Nominatim kullanım kuralları gereği yazdıkça sorulmaz (otomatik tamamlama yasak), istekler en az 1,1 saniye arayla gider ve sonuçlar oturum boyunca önbelleğe alınır; OSM atfı sonuçların altında. Sonuca dokununca harita oraya uçar ve hücre kartı açılır. Haritadaki şehir adları `veri/etiket.json` (Natural Earth, MIN_ZOOM'a göre yakınlaştıkça belirir; ayarlardan kapatılır).

Kar örtüsü ölçülmüş değil: WorldClim'in aylık sıcaklık ve yağışından Dünyam'ın
kar modeliyle (app.js `karHesapla`; −2..+4 °C kar payı, 75 mm/°C/ay erime,
ay ortasında 10 mm su eşiği) hesaplanır. Sınıflar 1991-2020'den, aylık iklim
1970-2000'den: kartta sınıf ile klimagram bazen birbirini tam tutmaz.

## Yeniden üretmek

Ham veri git'te değil (~4 GB). `gercek/uret/indir.sh` indirir (Beck haritası
figshare'den elle). Python: numpy, scipy, pillow ve ek olarak `netCDF4`,
`tifffile`, `imagecodecs`, `pyshp` (yalnız üretim için; uygulama bunları istemez).

    export GERCEK_HAM=/ham/klasor
    sh gercek/uret/indir.sh
    python gercek/uret/kop.py          # Köppen döşemeleri (~1 dk)
    python gercek/uret/zemin.py        # zemin, kabartma, yükseklik z0-z4 (~3 dk, ~8 GB bellek)
    python gercek/uret/ince.py         # karada z5 zemin ve kabartma, z4 kart yüksekliği (~12 dk, ~9 GB)
    python gercek/uret/yuk_webp.py     # kart yüksekliği kayıpsız WebP'ye (~15 dk)
    python gercek/uret/iklim.py        # aylık sıcaklık, yağış, kar (~3 dk)
    python gercek/uret/deniz_hava.py   # rüzgâr, akıntı, deniz sıcaklığı ve buz
    python gercek/uret/vektor.py       # göl, nehir, buzul, sınır
    python gercek/uret/yasanabilirlik.py # Dünyam'ın yaşanabilirlik endeksi (~12 dk, ~9 GB; pyogrio, shapely)
    python gercek/uret/idari.py        # il ve ilçe sınırları (pyarrow, shapely ister)
    python gercek/uret/yerler.py       # yer adı dizini ve harita etiketleri
    python gercek/uret/dizin.py        # hangi döşemelerin var olduğu

`yayinla.sh` ve `tunel.bat` `gercek/` klasörünü `site/`ye kopyalar (iki liste aynı).

## Lisanslar

Beck vd. 2023: CC BY 4.0. WorldClim 2.1: akademik ve ticari olmayan kullanım,
kaynak gösterilerek. ETOPO 2022, NCEP/NCAR, OISST, GDP: ABD hükümeti verisi,
kamu malı (GDP climatology CC BY 4.0). Natural Earth: kamu malı. GeoNames ve geoBoundaries: CC BY 4.0. OpenStreetMap: ODbL, sonuçlar © OpenStreetMap katkıcıları.
