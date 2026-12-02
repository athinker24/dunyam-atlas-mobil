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

**Tek fark: arazi etkeninin eğim eğrisi.** Dünyam'da 40 → 1, 300 → 0 (m / 9.7 km). Gerçek Dünya'da
GHS-POP 2020 nüfus ızgarasıyla (JRC) ölçüldü: iklimi uygun karada (500-2500 mm, en soğuk ay > −15,
en sıcak > 10 °C, < 2000 m) yoğunluk eğim 0-100'de 105, 100-300'de 107, 300-500'de 87, 500-700'de
98 kişi/km²; düşüş yok. Dünyam eğrisiyle 1.23 milyar kişinin (%16) yaşadığı hücre "yaşanmaz"
çıkıyordu, 723 milyonunda en zayıf etken araziydi (Los Angeles, Tahran, Java, Etiyopya, Güney
Hindistan, Kayseri). Eğimin yumuşatma ölçeğini 19 km'den 5 km'ye indirmek bunu yalnız 1.15 milyara
düşürdü; sorun ölçek değil eşikti. Eğri veriye göre 500 → 1, 1500 → 0 (1500 seçim; 700 üstünde örnek
yok denecek kadar az). Yükseklik eğrisi (2000 → 1, 5000 → 0) veriyle uyumlu (yoğunluk ~3000 m üstünde
düşüyor), değişmedi. Dünyam'da bu eğri pek devreye girmez (Dünyam kara eğiminin 90. yüzdeliği 142).

Sonuç (kara alanına göre): yaşanmaz %35.9, çok zor %10.4, zor %15.8, orta %19.9, elverişli %6.2,
çok elverişli %1.7, buz %10.0; kara ortalaması 34.8 (Dünyam 56.0). Dünya nüfusunun sınıflara
dağılımı (GHS-POP 2020): yaşanmaz %6.6, çok zor %11.5, zor %20.2, orta %36.5, elverişli %19.9,
çok elverişli %5.3. Gerçekte buzsuz karanın %68'inde yoğunluk 1 kişi/km²'nin altında; geniş
yaşanmaz pay bu yüzden gerçekçi.

Yaşanmaz sınıfta kalan 514 milyon kişinin 310 milyonunda en zayıf etken su (kurak ovalarda kanal ve
yeraltı suyu sulaması: modelde su erişimi yalnız debisi ≥ 10 m³/s nehir ve göl kıyısından),
188 milyonunda sıcaklık (en sıcak ay 33-40 °C'de sönme: Sahel, Sind, Körfez).

Sağlama (Dünyam'ın YASAM.md'deki bölgeleri, bu kez gerçek ızgaradan):

| bölge | Dünyam'daki ezbere sağlama | gerçek veriyle |
|---|---|---|
| Po ovası | 96 | 91 |
| Kuzey Çin ovası | 96 | 92 |
| Paris havzası | 91 | 91 |
| Ukrayna bozkırı | 85 | 87 |
| Nil vadisi | 83 | 83 |
| Mezopotamya | 82 | 83 |
| Etiyopya yaylası | 80 | 85 |
| Yunnan yaylası | 72 | 85 |
| Ganj ovası | 67 | 59 |
| Amazon | 42 | 32 |
| Kanada kalkanı | 21 | 17 |
| Sibirya taygası | 2 | 0 |
| Sahra içi | 0 | 0 |
| Tibet platosu | 0 | 0 |

Ek noktalar: ABD Ortabatı 92, Pampa 90, Konya ovası 97, Meksika yaylası 79, Kayseri 74, Polatlı 74,
İsfahan 64, Kongo havzası 61, Bengal deltası 57, Java 48.

Bilinen sapmalar (düzeltilmedi; modeli bölgelere uydurmak olurdu):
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
