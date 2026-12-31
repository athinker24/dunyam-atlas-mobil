# Gerçek Dünya atlası

Dünyam uygulamasının görünümünde, gerçek Dünya'nın atlası. Arayüz 3 Aralık'tan beri Dünyam'ın C tasarımı (sahibi:
"arayüz güncellemesini ona da uygula"): üstte başlık ve lejant şeridi, altta katman kadranı ve ay
cetveli (oynat), dokununca halka ve açık katmanın değerini veren çağrı balonu, balondan ayrıntı
kartı (kısa özet, dört sayı, klimagram, tek satırlık konular), katman, arama ve ayarlar alttan
açılan levhalarda; görünüm Dünyam'ın `style.css`'inden (yayında `site/style.css`; repoda `uygulama/style.css`, `yayinla.sh` kopyalar), farklar `gercek.css`'te. Açmak: `gercek/`
(yayında `.../gercek/`, Dünyam'ın ayarlarında "Gerçek Dünya atlası").
Uygulama `gercek/index.html`, `app.js`, `gercek.css`; 3B bakış `bak.js`, `bak_hesap.js`, `bak.css`, sokak fotoğrafı `yerden.js` ("Buradan bak"). Veri `gercek/veri/`, önceden üretilmiş döşemeler.

## Çözünürlük

Harita eşit dereceli döşemelerden çizilir (seviye z'de dünya 1024·2^z piksel,
döşeme 512 piksel). Ekvatorda bir piksel:

| katman | en ince seviye | piksel | kaynak |
|---|---|---|---|
| Köppen-Geiger | z5 | ~1.2 km (~1.5 km²) | Beck vd. 2023, 1991-2020, 1 km |
| zemin (arazi rengi, deniz derinliği), kabartma | karada z5, denizde z4 | ~1.2 km, denizde ~2.4 km | ETOPO 2022, 30″ (~0.93 km) ve 60″ |
| yakın ölçekte kabartma, Yükseklik'te z11-12 renk de (internetle) | Web Mercator z6-z12 | ekvatorda ~38 m (z12) | Mapzen Terrain Tiles, AWS Open Data (karada çoğunlukla SRTM 30 m) |
| aylık sıcaklık, yağış, kar örtüsü | z3 | ~4.9 km | WorldClim 2.1, 1970-2000, 2.5′ (~4.6 km) |
| kart için yükseklik | karada z4, denizde z2 | ~2.4 km, denizde ~9.8 km | ETOPO 2022 30″, 4 m adım |
| deniz yüzeyi sıcaklığı ve buz | 0.5° | ~55 km | NOAA OISST v2.1, 1991-2020 |
| okyanus akıntıları | 0.5° | ~55 km | NOAA GDP şamandıra iklimsel ortalaması (Laurindo vd. 2017) |
| rüzgâr | 1° (kaynak ~1.9°) | ~110 km | NCEP/NCAR Reanalysis 1, 10 m, 1991-2020 |
| Tarım (en uygun ekin, verimlilik; ekin modeli) | z3 (harita z0-z3) | ~4,9 km | iklim WorldClim (z3), arazi ETOPO, toprak SoilGrids 2.0 (250 m, çoğunluk), nehir ve göl Natural Earth |
| göller, nehirler, buzullar, sınırlar | çizgi | 1:10 milyon | Natural Earth |
| il sınırları | çizgi, 0.005° | | Natural Earth 10m admin-1 |
| ilçe sınırları | çizgi, 0.001° | | geoBoundaries CGAZ ADM2 (~49 bin birim) |
| yer adları, çevrimdışı arama | ~40 bin yer | | Natural Earth (Türkçe adlar) ve GeoNames cities15000 |

## Yakın ölçekte kabartma ve renk (5 Aralık)

Sahibi: "gerçek dünyaya da gerçek dünya verileri ile olan bir versiyonunu yap" (Dünyam'daki arazi ayrıntısının
karşılığı). Dünyam'da ince arazi verisi olmadığı için ayrıntı üretilir; burada gerçek veri var, o yüzden üretilmez,
okunur. Kendi gölge döşemelerimiz z5'te (ETOPO 2022 30″) bitiyor; ekranda bir z5 pikseli ~1,1 cihaz pikselini
geçince (`araziGerek`) ekrandaki Mapzen Terrain Tiles döşemeleri canlı indirilir
(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`, 256 piksel, Web Mercator, Terrarium
kodu m = R·256 + G + B/256 − 32768; CORS açık) ve gölgeye çevrilir (`araziHesap`): `uret/zemin.py`'nin `boya()`'suyla
aynı dört yönlü ışık (315° %50, 270° %20, 0° %20, 225° %10; yükseklik açısı 45°), piksel boyu enlemle düzeltilir,
denizde %35. Abartı ince ölçekte 1 (zemin.py'nin formülü 60 m'lik pikselde ~0,2 verip dağları düzlüyordu). Seviye
ekranın yoğunluğundan seçilir (z6-z12, ekranda en çok 90 döşeme, son 160 döşeme bellekte), Mercator döşeme eşit
dereceli haritaya yatay şeritlerle oturtulur. ETOPO gölgesi alt kat olarak kalır; döşeme gelmediyse elde olan üst
seviye döşeme büyütülür, o da yoksa ETOPO görünür (başarısız döşeme 30 s sonra yeniden denenir).

**Renk (Yükseklik katmanı, z11-12; ekran ~1 boylam derecesinden darken):** kendi zeminimiz ~1,2 km, renk vadileri
tutmuyordu; yakında renk de 30 m'lik yükseklikten (`ARAZI_DURAK`). Kara/su ayrımı düzlükle: SRTM'de göl ve deniz
yüzeyleri tamamen düz (3×3 komşulukta fark 2 cm'den az), z11-12'de deniz de düz 0 m (derinlik verisi yok), deniz
altı kara (Flevoland, Hazar çöküntüsü) pürüzlü (ölçüldü). Düz maskeye 5×5 açma uygulanır, tarla gibi küçük düz
parçalar kara kalır. Su saydam, altında kendi derinlik renkli zeminimiz; yalnız kıyıdan ~3 km içinde zemin.py'nin sığ
deniz rengi ve kıyı köpüğü boyanır ve dışa doğru saydamlaşır (yoksa zeminin bulanık kara rengi denize taşıyordu).
z6-10'da renk yok: orada denizde ETOPO1 derinliği var ve ara değer izleri kıyı açığında +19 m'ye çıkıyor (Finike
körfezi, 10/598/401), kara güvenle ayrılmıyor.

**İstek düzeni (sahibi: "bazen zoom yapınca yükseltmiyor normal kalıyor"):** eskiden her karede ekrandaki bütün
döşemeler isteniyordu; hızlı bir yakınlaşma her ara seviyeyi istiyordu (ölçüldü: tek hareket 297-396 istek, son
görünüm döşeme başına 150 ms gecikmeyle 10,7 s'de tamamlandı). Şimdi istek listesi yalnız son görünüm, ortadan dışa;
görünüm değişirken yeni istek açılmaz, 120 ms durunca listede olmayan yoldaki istekler kesilir, aynı anda en çok 6.
Aynı ölçüm: 28 istek, 2,2 s (1,2 s'lik hareket dahil). Gelen döşemeler en çok 150 ms'de bir yeniden çizdirir.

**Worker:** indirme, PNG çözme ve hesap bir Web Worker'da (kodu `araziHesap`'ın kendi kaynağından kurulur, ayrı dosya
yok); ana iş parçacığında döşeme başına 5-16 ms, CPU 4 kat yavaşken 40-46 ms sürüyordu. Worker ya da OffscreenCanvas
yoksa aynı hesap ana iş parçacığında. İki yolun çıktısı piksel piksel aynı (ölçüldü). Bulut makinesinde yavaşlatılmış
CPU ile Worker yolu daha geç bitti (8,6 s / 3,8 s; yavaşlatmasız ikisi ~1,4 s); CDP yavaşlatmasının Worker'a etkisi
bilinmiyor, telefonda bakılacak.

**Piksellenme (sahibi, telefonda):** eski arayüzün "Piksel görünümü" anahtarı C arayüzünde kalkmıştı ama kayıtlı
değeri okunmaya devam ediyordu; açık kalmışsa renk en yakın komşuyla büyüyor, kapatacak yer de yoktu. Artık okunmaz.

Karışım: Yükseklik katmanında soft-light (önceki gibi). Renkli katmanlarda (Köppen, sıcaklık, tarım...) yakın
ölçekte hard-light, %50: soft-light kanalı 0 ya da 255 olan renge hiç dokunmuyor, Köppen'in saf sarısında ve
morunda kabartma görünmüyordu (uzak ölçekte bu hâlâ böyle; geçiş eşiğinde Köppen'de kabartma birden belirir).

Yalnız görüntüdür: kartın yüksekliği, ölçüm profili ve iklim hâlâ kendi döşemelerimizden (ETOPO) okunur.
Kaynak dökümü tilezen/joerd `docs/attribution.md`; uygulamada "Kaynaklar" listesinde. Gizlilik: yakınlaşınca
bakılan bölgenin döşemeleri AWS'den istenir, yani AWS hangi bölgeye bakıldığını ve IP adresini görür; uzak
ölçekte ve çevrimdışıyken istek yok. Döşemeler service worker'dan geçmez (yalnız aynı kaynak önbelleklenir),
tarayıcının HTTP önbelleğinde kalır. Testte istekler kesilir, ağa çıkılmaz.

## Sınırlar

Ayarlardaki "Sınırlar" açıkken ülke sınırları her ölçekte (Natural Earth kara sınırı çizgileri, 0.001°; kıyı çizgisi sınır diye çizilmez, tartışmalı sınırlar kesik), il ve eyalet sınırları (kesik çizgi) ~8 km/piksel yakınında, ilçe sınırları ~2 km/piksel yakınında çizilir; il adları büyük harfle, ilçe adları daha yakında. Döşemeli (`veri/idari/1/` 45°, `veri/idari/2/` 22,5°), yalnız ekrandaki döşemeler yüklenir; en büyük ilçe döşemesi 1,6 MB (sıkıştırılınca ~0,6 MB). Kartta "Yer:" satırı ilçe, il ve ülkeyi verir. İl ve ilçe çizgileri yalnız iç sınırlardır (aynı ülkedeki iki birimin ortak kenarı); kıyı ve ülke sınırı bu katmanda yok. İki kademe farklı kaynaklardan geldiği için il çizgisi ile ilçe çizgisi bazı yerlerde birkaç yüz metre ayrışır.

## Yer arama

Büyüteç düğmesi. Yazdıkça `veri/yerler.json`'da arar (~40 bin yer: Natural Earth yerleşimleri Türkçe adlarıyla, GeoNames'te nüfusu 15 binden büyük yerleşimler, Natural Earth dağ, doruk, deniz, göl, nehir, çöl, ada adları; Türkçe karakter ve aksan duyarsız). Ara tuşu ya da "OpenStreetMap'te ara" düğmesi aynı sözcüğü OpenStreetMap'in Nominatim hizmetine sorar (köy, mahalle, doruk, her şey). Nominatim kullanım kuralları gereği yazdıkça sorulmaz (otomatik tamamlama yasak), istekler en az 1,1 saniye arayla gider ve sonuçlar oturum boyunca önbelleğe alınır; OSM atfı sonuçların altında. Sonuca dokununca harita oraya uçar ve hücre kartı açılır. Haritadaki şehir adları `veri/etiket.json` (Natural Earth, MIN_ZOOM'a göre yakınlaştıkça belirir; ayarlardan kapatılır).

Kar örtüsü ölçülmüş değil: WorldClim'in aylık sıcaklık ve yağışından Dünyam'ın
kar modeliyle (app.js `karHesapla`; −2..+4 °C kar payı, 75 mm/°C/ay erime,
ay ortasında 10 mm su eşiği) hesaplanır. Sınıflar 1991-2020'den, aylık iklim
1970-2000'den: kartta sınıf ile klimagram bazen birbirini tam tutmaz.

## Tarım katmanı

**6 Aralık: düzeltmeler** (sahibi: "Tamam düzeltmeleri yap"; tanı ve sayılar `belge/arastirma/TARIM_GERCEK_EKSIKLER.md`). En uygun ekin
artık uygunluk × değer (gözlenen tercihten kestirildi) × yılda hasatla seçiliyor; toprakta ekin toleransı, patateste gece
sıcaklığı, derece-gün sınırları, çeltikte teras, sızma ve set içi birikim; sulamaya Tarihsel Sulama Verisi 1900 (Siebert vd.
2015; `uret/sulama1900.png`) eklendi. Haritanın en uygun ekini gözlenen baskın ekinle (2010) %23 yerine %45 aynı; puanın
gözlenen tarım alanıyla Pearson'ı 0,46 → 0,43, GAEZ düşük girdiyle Spearman 0,79 → 0,75. Dağılım (sulamalı, kara): elverişsiz
%32, çok düşük %7, düşük %20, orta %17, yüksek %12, çok yüksek %3, buz %10; en uygun ekin buğday %18, mısır %15, çeltik %12,
darı %4, yulaf %2. Aşağıdaki 5 Aralık sayıları eski sıralamayla.

**5 Aralık: ekin modeli** (sahibi: "Gerçek dünyaya da uygula bunu"). Dünyam'daki ekin modeli (`uretim/tarim/ekin.py`, `uretim/tarim/README.md`)
gerçek veriyle: 22 ekin, 16-17. yüzyıl tarımı, GAEZ v4'ün sadeleştirilmiş yöntemi, aynı sınıf eşikleri (GAEZ uygunluk sınıfları)
ve aynı kart (ilk üç ekin, beş etken, ekim zamanı, yılda ürün, nadas). Harita varsayılan olarak en uygun ekin (`te`, `tey`),
seçenek "Verimlilik" (`tep`, `tepy`, viridis); kart verisi `tev`, `tevy` (z3, 512 × 2560, dikey 5 bölüm, iki su seçeneği
birlikte okunur). Üretici `uret/tarim_ekin.py` (~14 dk, 4 çekirdek; ham veri gerekmez, girdiler döşemelerden):
iklim WorldClim z3, toprak `tara` z4'ün 2 × 2 çoğunluğu, eğim eski modelin `egim_olc`'u × 0,4 (eski modelin bölgesel çapraz
doğrulaması Dünyam'ın eğim eşiklerini gerçek arazide ~2,5 kat sert bulmuştu), gezegen Dünya. SoilGrids'in 30 türünün
özellikleri (pH, drenaj, derinlik, tuz, su tutma, besin, işlenebilirlik, nadas) `TOPRAK_OZ`'da; Dünyam'da olan 14 tür
aynı değerlerle, ötekiler WRB tanımlarından (seçim). Sulamalı seçenekte kurak bölgede (yağış < 500 mm) nehir koridorunda
~10 km içindeki en verimli tür kullanılır: 4,9 km'lik piksel dar vadide platonun toprağını alıyordu (Nil, Asyut: Leptosol,
sulamalı 28 → 68); nemli bölgede kural Moskova'yı 41'den 94'e çıkardığı için uygulanmaz.

Sonuç (kara, alan ağırlıklı, sulamalı): elverişsiz %33, çok düşük %8, düşük %26, orta %10, yüksek %10, çok yüksek %3, buz %10;
buzsuz kara ortalaması 27 (yağmurla 26). En uygun ekin: buğday %12, manyok %6, patates %6, arpa %5, tatlı patates %4, darı,
sorgum, bakla ve bezelye, yam %3. Sağlama (sulamalı; en uygun ekin ve puanı): Ukrayna arpa 97, Iowa buğday 95, Yangtze çeltik 90,
Pampalar buğday 89, Endülüs buğday 78, Paris buğday 74, Po ve Kuzey Çin buğday 70, Nil Asyut sorgum 68 (yağmurla 0), Ganj
sorgum 61 (çeltik 57), Bengal çeltik 52, Etiyopya buğday 43, Moskova yulaf 41, Murray buğday 30, Orta Anadolu arpa 30, Kongo
manyok 29, Amazon manyok 27, Cava yam 25, Sahel darı 21; Sahra, Tibet, Orta Sibirya, Gobi 0.

Karşılaştırma (z3, kara, alan ağırlıklı; yeni / eski dört etkenli model): GAEZ yağmurla Pearson 0,76 / 0,82, Spearman 0,79 / 0,78;
GAEZ sulamalı Pearson 0,59 / 0,60, Spearman 0,61 / 0,55; gözlenen tarım alanıyla Pearson 0,46 / 0,42, Spearman 0,46 / 0,44;
gözlenen tarımın modelin en elverişli %20 alanındaki payı %59 / %63. Sınıfa göre ortalama tarım alanı (yeni): elverişsiz %0,9,
çok düşük %3,6, düşük %7,6, orta %17, yüksek %24, çok yüksek %48. Eski model bu iki hedefe göre ayarlanmıştı, yenisi hiç
ayarlanmadı (Dünyam'da kurulan eşikler aynen); gözlemle uyumu biraz daha iyi, GAEZ'le Pearson biraz daha düşük. GAEZ yüksek
girdilidir (gübre, ıslah tohum), bizimki 16-17. yüzyıl.

Bilinen kusurlar: Nil Deltası'nın ortası 0 (Natural Earth'te deltanın kanal ağı yok, iki kola 20 km'den uzak); Cava'nın teraslı
çeltiği yok (eğim çeltiği eliyor, teras modellenmedi); Kanada Kalkanı buğday 67 (SoilGrids orada Cambisol veriyor; Moskova'nın
Albeluvisol'ü 41); Orta Anadolu düşük (Regosol, toprak %35); yayla çeşitleri yok (Dünyam'daki sınamayla aynı). Kartta gösterilen
toprak türü dokunulan z4 pikselinin SoilGrids sınıfıdır; hesap z3 çoğunluğunu kullanır.

### Önceki model (3 Aralık, dört etken)

Dünyam'daki Tarım katmanının (`uretim/tarim/tarim.py`) gerçek veriyle karşılığı: aynı dört etken (ısı, su, toprak, arazi), aynı
birleşim (karekök(en zayıf × geometrik ortalama)), aynı sınıf eşikleri ve viridis rampası; iki varyant, "Nehirle sulamalı"
ve "Yalnız yağmur". Girdiler: aylık sıcaklık ve yağış mevcut `t0-t3`, `p0-p3` döşemelerinden (WorldClim); potansiyel
buharlaşma Oudin vd. 2005, kar ve toprak kovası `uretim/su/akim.py` ile aynı; eğim ve yükseklik `yuk` döşemelerinden (ETOPO);
toprak SoilGrids 2.0 WRB en olası sınıfı (30 tür, tarımsal sıra `uret/tarim.py` `TOPRAK`, seçimdir); nehir ve göl kıyısı
`su.json` çizgilerinden (nehir 20 km, göl 15 km, kosinüs profili). Bu doğal elverişliliktir: bugünkü arazi kullanımı, gübre,
makine ve gerçek verim yok; Nil vadisi gibi sulanan çöl şeritleri baskın toprak türü ve su kaynağı çözünürlüğü
yüzünden düşük çıkabilir.

**Ayar (3 Aralık).** İlk sürüm Dünyam'ın eşiklerini aynen taşıyordu; gözlem ve GAEZ ile karşılaştırınca fazla sertti (özellikle eğim:
Dünyam'ın kurgusal arazisine göre ayarlı eşik gerçek ETOPO arazisinde dağlık ama işlenen yerleri eliyordu). `uret/tarim_kalibre.py`
girdileri bir önbelleğe toplar; ısı, su, eğim, yükseklik ve toprak ölçeğindeki 14 eşik bölgesel çapraz doğrulamayla ayarlandı (12°'lik
bloklar iki yarıya bölündü, bir yarıda ayarlanıp öbüründe sınandı, ölçüt: gözlenen tarım alanı ve GAEZ ile alan ağırlıklı Spearman).
İki yönde de sınama kümesi iyileşti (birleşik ölçüt +0,08 ve +0,06) ve ayarlar iki yarıda aynı yöne gitti; değerler yuvarlanıp
uzlaştırıldı. Yapı (dört etken, birleşim) aynı, toprak türü sırasına dokunulmadı: ılıman topraklarda gözlemle uyumlu
(Chernozem > Phaeozem > Fluvisol > Kastanozem), tropik topraklarda gözlem ormanla karıştığı için güvenilir bir hedef değil. Sonra
ham puan, GAEZ'in yağmurla uygunluk dağılımına tekdüze bir dönüşümle kalibre edildi (`tarim_donusum.json`, sıralama değişmez):
puan ve sınıf eşikleri artık GAEZ ölçeğiyle karşılaştırılabilir (kara ortalaması 36, GAEZ 35).

Sonuç (alan ağırlıklı, kara; önce → sonra): GAEZ yağmurla Pearson 0,77 → 0,82, sulamalı 0,56 → 0,59; gözlenen tarım alanıyla Spearman
0,33 → 0,38 (örneklem), tarım alanının ilk %20 alanda yakalanan payı %54 → %61 (GAEZ %54), "tarım alanı ≥ %20" ayrımında ROC altındaki alan
0,80 → 0,83. Gözlenen tarım alanıyla Pearson değişmedi (0,41); model hâlâ gözlenen tarımın yarıdan azını açıklıyor, çünkü tarım alanı
nüfus, sulama altyapısı ve tarihe de bağlı. Sağlama (sulamalı puan): Iowa, Pampalar, Po, Paris, Kuzey Çin ve Ganj 100, Etiyopya
Yaylası 76, Kuzeydoğu ABD 81, Amazon 59, Cerrado 53, Kanada Kalkanı 43, Orta Anadolu 38, Patagonya 27, Murray 22, Sahel 8, Sahra ve Tibet 0.
Bilinen: üst uçta çok piksel 100'e doyuyor (dört etken de 1), orada ayrım kalmıyor.

## Tarım alanı (gözlem)

Tarım katmanıyla karşılaştırmak için gözlenmiş harita: Potapov vd. (2021, Nature Food 2) küresel tarım alanı haritası, 2019,
30 m uydu verisinden 3 km'ye özetlenmiş piksel başına tarım alanı yüzdesi (GLAD, Maryland Üniversitesi, CC BY 4.0).
Model değil gözlemdir; otlak, meyve bahçesi ve kaydırmalı tarım sayılmaz, kapsam 70°K ile 60°G. Balonda "%88 tarım alanı" ve
"Model: çok yüksek · 100/100", kartta yorumlu karşılaştırma satırı. Sayısal karşılaştırma (ayardan sonra, alan ağırlıklı, kara): modelin puanı ile tarım alanı payı arasında Pearson r = 0,41;
model sınıfına göre ortalama tarım alanı Elverişsiz %1,6, Çok düşük %6,8, Düşük %8,0, Orta %9,8, Yüksek %20, Çok yüksek %39.
Sıralama tutuyor, ama elverişli yerlerin de büyük kısmı işlenmiyor: tarım alanı doğal elverişlilikten fazlasına bağlı (nüfus, sulama
altyapısı, politika, tarih).

## GAEZ uygunluğu

FAO ve IIASA'nın GAEZ v4 modelinin (Fischer vd. 2021) ekin uygunluk indeksi, Tarım katmanıyla karşılaştırmak için. GAEZ ekin
başına hesaplanır; burada her hücrede 15 ana ekinin (buğday, arpa, mısır, pirinç, sorgum, inci darı, soya, patates, manyok,
şeker kamışı, şeker pancarı, pamuk, ayçiçeği, yerfıstığı, kolza) en yüksek uygunluğu alınır (Suitability Index, hücrenin bütün
arazisi için, 0-10000 → 0-100; 1981-2010 CRU TS iklimi, yüksek girdi, CO2 gübrelemesi dahil, 5 yay dakikası ~9 km). Yağmurla
ve sulamalı iki varyant (Tarım'daki su seçimiyle birlikte döner); sulamalıda GAEZ her yeri sulanabilir sayar, bizim modelimiz yalnız
nehir ve göl kıyısını. Ağaç ve çok yıllık ekinler (zeytin, çay, yağ palmiyesi, kahve) yok. Veri FAO'nun S3 kovasından
(`data.gaezdev.aws.fao.org`, katalog `gaez-services.fao.org`). Sayısal karşılaştırma (ayardan sonra, alan ağırlıklı, kara): Tarım modeli yalnız yağmurla GAEZ ile Pearson r = 0,82 (ortalama
puan 36 ve 35), sulamalı r = 0,59 (36 ve 47; GAEZ her yeri sulanabilir sayıyor). Ayar öncesi 0,77 ve 0,56 idi. Kalan farklar: GAEZ yüksek girdi ve en
uygun ekin seçimi varsayıyor, Amazon'da ve Ganj'da toprak etkenini farklı ağırlıklandırıyor.

## Bitki ve hayvanlar (8 Aralık)

Sahibi: "Bitki ve hayvan katmanını gerçek dünyaya ekleyelim. Önce mümkünse gerçek araştırmalardan bak. Ve uygulamaya koy. Sonra
bizimkini koş. Sonra karşılaştırma yapalım." İki katman, ikisinde de "Gözlem / Model" seçimi; Hayvanlar'da ayrıca "Topluluklar /
Tür zenginliği". Gözlem Dünyam'ın sınıflarına çevrilir, böylece iki harita aynı renklerle yan yana okunur. Kartın Yaşam bölümünde
her katmanda üç satır (bitki örtüsü, hayvan topluluğu, tür zenginliği), gözlem ve model birlikte.

Gözlem verileri (araştırma sonucu seçilenler):
- Bitki örtüsü: Ramankutty ve Foley 1999, potansiyel doğal bitki örtüsü, 5' (SAGE). Seçildi çünkü Dünyam'ın katmanı da
  potansiyel örtüdür (insan etkisi yok). 15 sınıf; DISCover uydu örtüsünden, tarım alanı %50'yi geçen hücrelerde Haxeltine ve
  Prentice'in BIOME3 modeliyle doldurulmuş (o hücreler gözlem değil). Hengl vd. 2018'in (PeerJ 6, e5457) makine öğrenmesiyle
  kestirilmiş potansiyel biyom haritası daha yeni ama kendisi de bir model; elendi. Çeviri `yasam_gozlem.py` RF_BIYOM ve
  rf_biyom: doğrudan eşleşenler (tropik yaprak dökmeyen → yağmur ormanı, karışık orman → serin karışık orman, kuzey yaprak
  dökmeyen → tayga...), iklim nitelikli sınıflar (savan, otlak, çalılık, çöl) gözlenen Köppen'le (Beck) ayrılır: tropikte
  savan → tropik kuru orman ve savan, sıcak kurakta dikenli savan, Akdeniz ikliminde çalılık → maki.
- Hayvan toplulukları: Dinerstein vd. 2017, RESOLVE Ekobölgeleri (846 ekobölge, 14 biyom). Biyom Dünyam'ın topluluğuna
  (RESOLVE_TOPLULUK): dağ otlağı → dağ, sel basan otlak ve mangrov → sulak alan, kuru tropik orman → tropikal orman. Kartta
  ekobölgenin adı (İngilizce).
- Tür zenginliği: Jenkins vd. 2013 (PNAS 110), BiodiversityMapping.org: memeli (2018), üreyen kuş (v7, deniz kuşu yok),
  kurbağa (2017) tür sayısı, 10 km, Eckert IV (döşemeye ileri izdüşümle örneklenir). Raster sıfır türü "veri yok" yazıyor;
  60°G kuzeyinde karada boş sıfır sayılır (kurbağa Sahra'da, Tibet'te yok: karanın %15'i). Haritada bileşik indeks: üç grubun
  karada 99,9. yüzdeliğe (193, 552, 118) bölünmüş sayılarının ortalaması, 0,2 adımla sınıflanır (`GOZLEM_ESIK`; modelin eşikleri 18 Aralık'tan beri ayrı, aşağıda).

Model (`yasam_model.py`): Dünyam'ın kodu olduğu gibi yüklenir (`uretim/bitki/bitki.py` siniflandir ve yangın otlağı, `uretim/hayvan/hayvan.py`
topluluk ve zenginlik). Girdiler WorldClim (z3, ~4,9 km), uretim/su/akim.py ile aynı kova (PE, AET, buzul), kendi Köppen sınıfı
(`uretim/iklim/motor/koppen.py`, aynı WorldClim'den), ETOPO yüksekliği ve eğimi (Dünyam ölçeği × 0,4, tarım modelindeki gibi), Natural Earth
nehirleri (kademe ≤ 6, Dünyam'daki ≥ 200 m³/s yerine) ve gölleri. Yangın otlağı penceresi ve zenginlikteki yükseklik std
9,8 km'lik hücrede (Dünyam'ın kaba ızgarasına yakın).

Karşılaştırma (`yasam_kiyas.py`; alan ağırlıklı, buzsuz kara; görseller `gercek/kiyas/`, yayınlanmaz). 8 Aralık düzeltmelerinden sonra (yangın kuralı, tropik ormanlar nem oranıyla, sıcak çöl yalnız BWh, sulak alan kuralı); parantezde ilk sürüm:

| ölçü | değer |
|---|---|
| biyom, aynı sınıf (16 sınıf) | %54,1, kappa 0,50 (%48,2, 0,44) |
| biyom, sekiz geniş grup | %61,8, kappa 0,54 (%62,1) |
| orman / açık / çöl / tundra | %74,1, kappa 0,61 (%74,6) |
| biyom, tarım alanı > %50 (Potapov 2019, RF'nin BIOME3 doldurmasının vekili, karanın %8,4'ü) çıkarılınca | %55,4 (%49,1) |
| buz (Beck EF ile modelin buzulu), ortak alan / birleşim | %95 |
| topluluk, aynı sınıf (10 sınıf) | %59,6, kappa 0,53 (%59,6) |
| topluluk, dağ ve sulak alan dışı: model-RESOLVE / RF'den türetilen-RESOLVE | %63,6 / %60,8 (%63,3) |
| dağ: gözlem %3,8, model %4,1, ortak / birleşim | %43 |
| sulak alan, RESOLVE: gözlem %1,3, model %5,3, ortak / birleşim | %6 (%3) |
| sulak alan, GLWD v2 (pikselin yarısından çoğu sulak): gözlem %5,5, model %5,3, ortak / birleşim | %17 (%10) |
| tür zenginliği, Spearman (bileşik; memeli, kuş, kurbağa) | 0,86 (0,78; 0,80; 0,88); ~1,4° bloklarda 0,88 (değişmedi) |
| zenginlik, yalnız AET ile Spearman | 0,87 |
| zenginlik sınıfı, aynı sınıf | %51, kappa 0,30 (eski 0,2 adım eşiklerle; 18 Aralık'tan beri model eşikleri gözleme ayarlı: %63,9) |

Okuma:
- Topluluklarda model RESOLVE'a, RF'den türetilen gözlemin RESOLVE'a uyduğu kadar uyuyor (%63 ve %61): iki gözlem kümesinin
  kendi arasındaki uyumsuzluk modelinkiyle aynı büyüklükte. Biyom düzeyinde kesin sınır çizgisi verinin kendisinde de belirsiz.
- Yağmur ormanı az (gözlem %13,1, model %5,1): gözlenen yağmur ormanının %40'ı modelde mevsimsel orman. BIOME1'de tropik
  yaprak dökmeyen (α ≥ 0,80) ile yağmurla yeşeren (0,45 ≤ α ≤ 0,95) birlikte varsa biyom mevsimsel orman; yağmur ormanı için
  α > 0,95 gerekiyor. Bu piksellerde α medyanı 0,88 (Amazon'un kurak mevsiminde 150 mm'lik kova boşalıyor). Kural Dünyam'ın;
  değiştirilmedi.
- Tayga fazla (gözlem %4,6, model %15,3): RF'nin karışık ormanının çoğu (modelde tayga çıkan kısmın %73'ü Dfc, Tc medyanı
  −22,5 °C) kuzeyin huş-kavak-ladin karışığı. RF bunu karışık orman sayıyor, Dünyam'ın kuralı tayga; kısmen tanım farkı.
- Ilık yaprak dökmeyen orman fazla (gözlem %0,9, model %7,5): ABD'nin güneydoğusu, Güney Çin, Uruguay ve Pampa, Güneydoğu
  Afrika. Pampa'da gözlem otlak; iklim ormana yeter, otlak yangın ve tarihle açıklanıyor (yangın kuralı yalnız Tc < 5 °C).
- Kuru ağaçlık ve açık orman (gözlem %5,5, model %1,4) yalnız %9 tutuyor; gözlem tarafı benim çevirimden geliyor (RF'de
  ılıman savan ve çalılık), modelde ılık orman, tayga ve bozkıra dağılıyor. Bu sınıfın eşleşmesi zayıf.
- Sıcak çöl %97, tayga %92 yakalanıyor; maki %54.
- Tür zenginliğinin sırası iyi tutuyor ama formülün AET dışındaki çarpanları (sıcaklık, arazi çeşitliliği, sulak alan) gerçek
  Dünya'da Spearman'ı artırmıyor (yalnız AET 0,87, tam formül 0,86). Sınıflar tutmuyor: model yüksek sınıfları fazla buluyor
  (yüksek + çok yüksek %32, gözlem %6); bileşik indeksin ölçeği seçim olduğu için sınıf uyumu anlamlı bir ölçü değil.
- Sulak alan iki ayrı şey: RESOLVE büyük taşkın ovaları (Sudd, Pantanal, Okavango), model her büyük nehrin ~10 km'lik koridoru.

### Farkların analizi ve iyileştirme yolları (8 Aralık; sahibi: "Genel olarak farkları analiz et ve en iyi şekilde nasıl yapabileceğimizin yolunu ara")

Yöntem: modelin girdileri (Tc, Tw, GDD5, α, Köppen, kurak ay, MCWD) önbelleğe alındı; her uyuşmazlık için gözlenen sınıfların iklim
dağılımına bakıldı, kural seçenekleri gerçek Dünya'da ölçüldü, sonra aynı seçenekler Dünyam'a uygulandı (seçenek görselleri 9 Aralık'ta silindi, git geçmişinde). Model değiştirilmedi.

Tavan: aynı iklim değişkenleriyle gerçek Dünya'dan öğrenilen bir iklim zarfı sınıflayıcısı (iklim uzayında kutu başına en yaygın
gözlenen sınıf, 10°'lik dama tahtası bloklarla çapraz doğrulama) biyomda %64-65, toplulukta %72 (yükseklik ve rölyef eklenince
%77) tutuyor. Kurallarımız %48 ve %60. İki gözlem (RF ve RESOLVE) kendi aralarında %61 tutuyor; %100 hedef değil.

Uyuşmazlıklar ve nedenleri:
- Kuzeyde karışık orman → tayga (karanın %6,8'i). RF'nin karışık ormanı (Tc medyanı −22 °C, GDD5 837) ile kuzey yaprak
  dökmeyen ormanı (−18 °C, 913) iklimce aynı yerde; ayrım iklimden çıkmıyor, sınıflama farkı. Düzeltilmedi; ikisi birleşik
  sayılınca uyum %55.
- Yağmur ormanı → mevsimsel orman. BIOME1'in örtüşme kuralı (α 0,80-0,95 arası mevsimsel orman). RF'nin tropik yaprak dökmeyen
  ormanında α medyanı 0,92 (çeyrekler 0,83-0,99), tropik yaprak döken ormanda 0,69 (0,55-0,79). Malhi vd. 2009'un MCWD > −200 mm
  ölçütü de denendi (%50,8), α eşiği daha iyi.
- Kurak çalılık → sıcak çöl (%4,3) ve soğuk çöl → sıcak çöl (%1,8). Model sıcak çölü yalnız en sıcak aydan ayırıyor (Tw ≥ 22);
  RF'nin açık çalılığı α 0,08-0,32'de, yani modelin çöl dediği nem aralığında.
- Ilık yaprak dökmeyen orman fazla (Pampa, ABD güneydoğusu, Güney Çin) ve tropik savan → yağmur ormanı: iklimle ayrılmıyor.
  Pampa'da α 0,94, kurak ay yok; otlak otlatma ve yangınla açıklanıyor (Paruelo vd. 2022). Tropikte 1000-2500 mm yağışta ağaç
  örtüsü iki durumlu, savan ile ormanı yangın ayırıyor (Staver vd. 2011). Tc eşiği (8, 10, 12 °C) ve ılık kışa genişletilmiş
  yangın kuralı denendi: kazanç yok (±0,1).

Seçenekler (gerçek Dünya, RF'ye uyum / RESOLVE topluluk uyumu; Dünyam'a etkisi):

| seçenek | RF biyom | RESOLVE topluluk | Dünyam |
|---|---|---|---|
| yangın kuralı genişlemeden önce | %48,2 (κ 0,44) | %59,6 | |
| A: yağmur ormanı α ≥ 0,80, mevsimsel 0,70-0,80, örtüşme kalkar | %51,7 (κ 0,48) | %59,3 | yağmur ormanı %0 → 2,8, tropik savan 6,9 → 4,6 |
| A + B: çöl sıcak/soğuk Köppen h ile (kodda kurak çalılık için zaten böyle) | %53,4 (κ 0,49) | %59,3 | sıcak çöl 6,9 → 3,7, soğuk çöl 12,8 → 16,0; çanakta değişiklik yok |
| A + B + C: Tw ≥ 22 ve α ≥ 0,10 kurak çalılık | %55,5 (κ 0,52) | %57,8 | sıcak çöl → %0,7; 12-30°K kuşağında kurak çalılık 18 → 28 |

A ve B iki gözleme göre de kötüleştirmiyor. C yalnız RF'ye göre iyileştiriyor, RESOLVE'a göre kötüleştiriyor (RESOLVE kurak
çalılığı çöl biyomunda sayıyor) ve Dünyam'ın çöl kuşağını çalılığa çeviriyor; önerilmiyor.

Tür zenginliği: formülün AET dışındaki çarpanları gerçek Dünya'da sırayı iyileştirmiyor (Spearman: yalnız AET 0,864, AET ×
sıcaklık 0,864, tam formül 0,861; yalnız yağış 0,78, yalnız sıcaklık 0,34). Sınıf eşikleri gözlenen sınıf paylarına göre
ayarlanırsa (0,30 / 0,77 / 0,82 / 0,92) sınıf uyumu %51 → %65; ama Dünyam'da yüksek ve çok yüksek sınıf %19 → %1'e iner
(kıta ılıman ve kuzey ağırlıklı, Dünya'nın zengin yerleri tropik yağmur ormanı). 18 Aralık'ta uygulandı (aşağıda).

Sulak alan: RESOLVE'un sel basan otlakları (Sudd, Pantanal) ile modelin nehir koridoru aynı şey değil; adil sınama için bir sulak
alan haritası gerekir (ör. Global Lakes and Wetlands Database, Lehner ve Döll 2004). Yapılmadı.

Yangın (8 Aralık; sahibi: "Bu yangın olayını ekleyemez miyiz modele?"): modelin orman dediği yerde gözlemin savan dediği tropik
piksellerde kurak mevsim uzun (kurak ay 4, ormanda 2; MCWD −323, ormanda −138 mm; en kurak ay 12, ormanda 45 mm), ılık kuşakta açık
alanlar daha kuru ve düz (α 0,85 ve 0,92; rölyef 242 ve 414 m). Kural olarak denendi (A + B üstüne): tropikte orman → savan
(MCWD < −300, kurak ay ≥ 4, rölyef < 300 m) biyom +0,3, topluluk +0,5 puan; ılık kuşakta orman → açık orman (α < 0,85,
rölyef < 300 m) +0,4 ve +0,4 daha; serin kuraldaki eşik değişiklikleri ±0,1. Toplam ~+0,7 / +0,9. Kazanç küçük, çünkü aynı
iklimde yerin yarısı orman yarısı savan: hangisinin yandığını iklim değil geçmiş belirliyor (Staver vd. 2011, iki kararlı durum).

Uygulanan (8 Aralık, sahibi: "1 olsun"): kural bütün enlemlere genişletildi (`uretim/bitki/bitki.py` yangin_maske; Dünyam ve bu atlas
aynı kodu kullanır). Bir orman hücresi (tropik, ılık, ılıman, karışık, kuru ağaçlık; tayga hariç) nem oranı < 0,90, kurak mevsimin
birikimli su açığı yıllık potansiyel buharlaşmanın %25'inden derin, en az bir büyüme ayında yağış < PE/2 ve ~50 km'de rölyef
< 300 m ise yanar; yerine kışa göre tropik savan (Tc ≥ 18), açık orman (5-18) ya da bozkır (< 5) gelir. Sabit −300 mm eşiği
ve α < 0,85 gerçek Dünya'da biraz daha iyiydi (%49,1 / %59,9) ama serin iklimde çok sertti: Tuzak Çanağı'nın bozkırını %44'ten
%34'e indiriyordu; oranlı açık çanağı %44'te tutuyor. Gerçek Dünya: biyom %48,2 → 48,8, topluluk %59,6 → 59,7; geniş gruplar
ve orman/açık ayrımı ~0,5 puan geriledi (yangının açtığı yerlerin bir kısmında gözlem orman).

Uygulanan düzeltmeler (8 Aralık, sahibi: "Bitki ve hayvan şeylerini düzeltme işine"; Dünyam'da `bitki-duzeltme` dalı, aynı kod):
A (tropik ormanlar nem oranıyla) ve B (sıcak çöl yalnız BWh) `uretim/bitki/bitki.py`'de; sulak alan kuralı `uretim/hayvan/hayvan.py`'de (büyük nehir
ya da göl kıyısında eğim < 20 ve < 1200 m, ya da eğim < 5 ve < 100 m ova). Sulak alan gözlemi GLWD v2 (Lehner vd. 2025,
Earth System Science Data 17, 2277; CC BY 4.0; HAM/glwd/GLWD_v2_0_main_class.tif): taşkın ovası, göl kıyısı, bataklık, delta,
mangrov, tuzlu bataklık sayıldı; turbalık, geçici sulak alan, tuz düzlüğü ve çeltik sayılmadı. Gözlenen sulak alan en çok çok düz
arazide (eğim < 5: pikseli sulak olan pay %22), 100 m altında (%18) ve büyük nehre 5 km'de (%21); kara geneli %5,5. Sonuç: biyom
%48,8 → 54,1, sulak alan GLWD örtüşmesi %10 → 17; RESOLVE topluluğu %59,7 → 59,6. Zenginlik sınıf eşikleri
(18 Aralık, sahibi: "B: Dünya'ya ayarlı"): model 0,30 / 0,77 / 0,82 / 0,92 (`uretim/hayvan/hayvan.py` `ZENGIN_ESIK`), gözlem 0,2
adımla (`yasam_gozlem.py` `GOZLEM_ESIK`). `veri/zm` döşemeleri `veri/ym/3`'teki model indeksinden (B = indeks × 250) yeniden
sınıflandı (eski eşikle aynı yoldan eski döşemelerin %99,6'sı çıkıyor; fark 1/250 yuvarlaması); `yasam_model.py` tam koşuda aynı
sonucu verir. Sınıf uyumu %51,1 → %63,9 (z3, |enlem| < 70°, buz hariç, alan ağırlıklı); model payları gözleme yakın (yüksek
%4,1 / gözlem %4,3, çok yüksek %2,0 / %1,9). `yasam_kiyas.py` ham veri istediği için koşulmadı; `veri/yasam_kiyas.json` eski
eşikle kaldı.

Daha büyük adım: kuralların yerine gerçek Dünya'dan öğrenilmiş iklim zarfı (biyomda +10-12 puan). Bedeli: kara kutu, RF'nin
sınıflamasını öğrenir, motorun Dünya'dan iki kat mevsimsel yağışı (CLAUDE.md §8) zarfın görmediği iklimler üretir.

Üretim:

    python gercek/uret/yasam_gozlem.py   # ~2 dk; HAM: vegtype_5min.nc, resolve/Ecoregions2017.*, biyocesitlilik/Richness_10km_*.tif
    python gercek/uret/yasam_model.py    # ~3 dk, ~8 GB
    python gercek/uret/yasam_kiyas.py    # ~1 dk, gercek/kiyas/ ve veri/yasam_kiyas.json
    python gercek/uret/dizin.py

İndirme: [SAGE potansiyel bitki örtüsü](https://sage-public-files.s3.amazonaws.com/global-potential-vegetation/potveg_nc.tar.gz)
(içinden `vegtype_5min.nc`), [RESOLVE Ekobölgeleri 2017](https://storage.googleapis.com/teow2016/Ecoregions2017.zip),
[GLWD v2](https://doi.org/10.6084/m9.figshare.28519994) (`GLWD_v2_0_combined_classes_tif.zip` içinden `GLWD_v2_0_main_class.tif`, `glwd/` altına), [BiodiversityMapping.org TIFF'leri](https://biodiversitymapping.org/wp-content/uploads/2020/02/BiodiversityMapping_TIFFs_2019_03d14_revised.zip)
(içinden üç `Richness_10km_*` dosyası ve `.tfw`'leri, `biyocesitlilik/` altına).

## Kaya türleri (8 Aralık)

Sahibi: "gerçek dünyanınkini görmek istiyorum" (Dünyam'ın Kaya katmanının karşılığı). Kaynak GLiM (Hartmann ve Moosdorf 2012,
G-Cubed 13, Q12004): bölgesel jeoloji haritalarından derlenmiş küresel kaya haritası, 1.235.259 çokgen, ortalama ölçek
1:3,75 milyon, Eckert IV. Birinci düzey 16 sınıftan 14'ü katmanda (su ve veri yok boş). `gercek/uret/kaya_gozlem.py`
çokgenleri kendi izdüşümünde ~2,5 km ızgaraya döker, z3 enlem-boylam ızgarasına çoğunlukla taşır; GLiM'siz kıyı pikselleri
(karanın %0,05'i) en yakın sınıfla, Köppen EF buz. Çıktı `veri/ky/` (z0-z3 paletli, ~2 MB) ve `veri/kaya_gozlem.json`.

Ad standardı Dünyam'la aynı (`uretim/kaya/kaya_taslak.py`): başlıkta yalnız kaya adı, oluştuğu ortam kartta ayrı satırda. Lejantta her
sınıfın buzsuz kara payı ve Dünyam'daki karşılığının payı (kaya taslağının 15 grubu en yakın GLiM sınıfına toplanarak):

| sınıf (GLiM) | gerçek Dünya | Dünyam | Dünyam grupları |
|---|---|---|---|
| Çakıl, kum ve kil (su) | %27,7 | %28,3 | Çakıl, kum ve kil |
| Kumtaşı, şeyl ve çakıltaşı (ss) | %18,3 | %19,2 | Kumtaşı ve şeyl, Çakıltaşı ve kumtaşı |
| Kumtaşı, şeyl ve kireçtaşı (sm) | %16,2 | %3,8 | Fliş |
| Gnays, şist ve mermer (mt) | %14,3 | %26,6 | Gnays ve granit, Şist ve gnays, Kuvarsit ve şist, Yeşil şist |
| Kireçtaşı ve dolomit (sc) | %8,2 | %5,6 | Kireçtaşı, Mermer |
| Granit (pa) | %6,3 | %6,4 | Granit |
| Bazalt (vb) | %3,8 | %4,1 | Bazalt, Bazalt ve çakıltaşı |
| Andezit (vi) | %1,9 | %2,1 | Andezit ve tüf |
| Riyolit ve dasit (va) | %1,1 | yok | |
| Tüf ve volkanik breş (py) | %0,7 | yok | |
| Gabro ve peridotit (pb) | %0,6 | %0,3 | Serpantinit ve peridotit |
| Diyorit (pi) | %0,4 | yok | |
| Kaya tuzu ve jips (ev) | %0,3 | %3,6 | Kızıl kumtaşı ve kaya tuzu |
| Buz ve kar (ig) | bütün karanın %9,9'u | | |

Dünyam payları 8 Aralık'taki son karşılaştırmadan sonra (main'deki `belge/arastirma/GORUNUM.md` → "Gerçek Dünya ile son
karşılaştırma"): gevşek çökel kuralı gerçek Dünya'da ayarlandı (`uretim/kaya/gevsek_ayar.py`), mermer eklendi. Altı kümede
(gevşek, tortul, kireçtaşı, kristalin, bazik, volkanik) Dünyam gerçek kıtaların aralığında, yalnız kristalin %33 ile Afrika'nın
(%28,5) üstünde (kaya haritası ince ızgarada yeniden kuruldu, 8 Aralık). ss ile sm ayrımı adlandırma farkı: Dünyam'ın yatay örtüsü (Kumtaşı ve şeyl, yer yer kireçtaşı) GLiM'de
çoğu yerde karışık tortul (sm) sayılırdı; iki sınıfın toplamı (%34,5 ve %20) küme düzeyinde karşılaştırılır. Kaya tuzu ve jips
satırı da tam karşılaştırılamaz: Dünyam'ın grubu kızıl kumtaşıyla birlikte, GLiM yalnız saf evaporiti ayırır.

## Hareket sırasında yumuşatma yok (12 Aralık)

Sahibi: "piksellik kapalı olduğu zaman aşırı donuyor, pikselliği açınca kullanılabilir oluyor". Sebep: her karede döşemeler
(zemin, katman, gölge) ekrana ~0,55-1,1 kat ölçeklenerek çiziliyor; yumuşatma açıkken bu ölçekleme kareyi CPU 4 kat yavaşken kıta
ölçeğinde 94 ms'den 162-181 ms'ye çıkarıyordu (kalite "high" yerine "low" yalnız ~5 ms kazandırdı). Çözüm: görünüm son 180 ms içinde
değiştiyse (sürükleme, iki parmak, kayma, geçiş) kare en yakın pikselle çizilir, durunca 200 ms sonra bir kez yumuşak çizilir.
Ölçüm (CPU x4, hareket halinde, ortanca): dünya 66 → 44 ms, kıta 181 → 104 ms, bölge 126 → 87 ms; piksellik açıkken 35, 91, 53 ms.
Bulutta GPU yazılımla taklit edildiği için gerçek telefon farkı ölçülmedi; telefonda gözle doğrulanmalı. İkinci donma kaynağı (piksellikten bağımsız): Sıcaklık ve Yağış'ın yıllık rengi her pikselde `rampa()` ile renk dizgelerini
yeniden çözüyordu; yeni bölgeye kayınca ana iş parçacığı bir kerede 603 ms kilitleniyordu (CPU x4). Renk artık 1/1024 adımlı hazır
tablodan (`YLUT`) ve kare başına en çok bir döşeme renklendiriliyor (`RENK_BUTCE`); en uzun kilit 233 ms, kalanlar sonraki karelere
dağılır. Kalan süre döşeme piksellerinin okunması (`getImageData`); bunu ana iş parçacığından çıkarmak bir Worker ister.

**Asıl donma: debili nehirler** (12 Aralık). Test Chromium'u GPU taklidiyle (SwiftShader) koşar; telefonda da tuval GPU'da
çizilir. Bu ortamda 11 Aralık'ta eklenen HydroRIVERS nehirleri tek bir kareyi ~30 s kilitliyordu (nehirler kapalıyken aynı
yakınlaşma 1,5 s, 42 kare). Sebep: nehirler derece uzayında bir kez kurulmuş büyük Path2D'lerdi, her karede ölçekli dönüşümle
çiziliyordu; GPU yolu her karede baştan parçalıyordu (GPU'suz ölçümde görünmüyordu). Artık yol her karede ekran koordinatında,
yalnız görünen kollardan ve ekranda 1,5 pikselden yakın ardışık noktalar atlanarak kurulur: aynı yakınlaşma 1,5 s, 37 kare,
en uzun kare 133 ms. Testteki ara sıra düşen denetimler (arama yere gider, kart açılır, Levhalar) bu kilitten kaynaklanıyordu:
o sırada sayfa 3 s'de tek kare üretmiyordu.

## Optimizasyon (29 Aralık)

Sahibi: "Genel olarak uygulamanın tamamının optimizasyonunu elden geçir testlerle". Bütün katmanlarda geçiş, sürükleme ve yakınlaşma
ölçüldü (CPU x4, telefon ekranı); yalnız ağır çıkan yerlere dokunuldu, görüntü eski sürümle piksel piksel aynı (Rüzgâr hariç: parçacıklar rastgele).

- **Bellek:** renklendirilmiş döşemeler (`renkli`, her biri 1 MB) hiç silinmiyordu, temizlik ham döşemenin adıyla arıyordu. Artık en çok 160,
  en eski kullanılan silinir.
- **Ulaşım'ın ilk açılışı:** indirme, çözme ve tablolar iş parçacığında (`ulasim.js` `yukle`), ana işe hazır diziler taşınır. En uzun donma
  1.706 ms yerine 147 ms.
- **Kar:** buz çokgenlerinde `closePath` kaldırıldı (dolgu zaten kapatır); sürüklemede uzun işlerin toplamı 3,7 sn yerine 1,9 sn.
- **Her katman:** ekran boyu saklanır (`EW`, `EH`); `innerWidth` okumak kare başına onlarca kez yerleşim hesaplatıyordu. Ölçek çubuğu yalnız değişince,
  çözünürlük notu yalnız durunca yazılır. Sıcaklık, yağış, kar ve kara maskesi hazır 32 bitlik renk tablolarından boyanır.

Yakınlaşırken kalan süre gölgenin karışımında yazılımsal GPU'yu beklemek; telefonda ne kadar olduğu buradan ölçülemez.

## Görünüm (12 Aralık)

Sahibi: "Görünüm'ü de gerçek dünyaya ekle". Dünyam'ın Görünüm türleri ve kuralları gerçek girdilerle, `uret/gorunum_gercek.py`.
Kurallar tek yerde: `uretim/gorunum/gorunum.py`'nin sınıflama zinciri `turle()` fonksiyonuna ayrıldı, iki dünya da onu çağırır
(ayrılmadan sonra Dünyam'ın `data/gorunum*` çıktısı bayt bayt aynı). Girdiler: biyom ve örtü yapısı Ramankutty ve Foley gözlemi
(`yg`, `og`), en soğuk ve sıcak ay WorldClim (`t0-t3`), nem oranı WorldClim 10' su kovası, yükseklik ETOPO (`yuk` z4 → z3), yer
şekli Hammond gerçek Dünya ayarıyla (`yersekli_ayar.json`; z3'te pencere 5, çoğunluk 7), ana kaya GLiM → Dünyam grupları
(`ANA`; GLiM yaş vermediği için kalkan ile dağ kökü ayrılmaz), yüzey çökeli `kyu`, sulak alan RESOLVE (`hg`), nehir HydroRIVERS
(>= 300 m³/s), volkan GVP'nin 40 km çevresi, son buzul çağı buzu `gevsek_ayar.py`'nin kaba kutuları. **İki vekil** (gerçek Dünya
haritası yok): buzul izi = dağda bugünkü en sıcak ay − 6 °C < 2 °C; delta = denize dökülen 1. ve 2. kademe nehrin ağzında
min(120, 1,2 · Q^0,45) km yarıçap (185 delta). 70 türün 64'ü var; en büyük paylar (bütün kara): buz %11,0, kum denizi %6,8, ormanlı
dağlar %5,8, ormanlı tropik tepeler %3,8, çıplak kurak dağlar %3,7. Yoklamalar: Amazon geniş nehir ovası, Rub al-Hali kum denizi,
Alpler buzul oyması yüksek dağlar, Ukrayna uzun otlu çayır. Dünyam'daki "Doğal" renk portresi (`dogal.py`) burada yok; harita
Dünyam'ın "Türler" renkleriyle. ~5 dk, ~10 GB bellek.

```bash
python gercek/uret/gorunum_gercek.py && python gercek/uret/dizin.py
```

## Nehirler debiyle (11 Aralık)

Su tasarımının 6. aşaması (`belge/arastirma/SU_TASARIMI.md`): Dünyam'ın nehir çizimi gerçek veriyle, `uret/nehir_debi.py`.
Kaynak HydroRIVERS v1.0 (Lehner ve Grill 2013; 8,5 milyon parça, her birinde WaterGAP'tan uzun dönem ortalama debi ve aşağı
parça). Dünyam'ın kuralları: debisi >= 50 m³/s olan parçalar (394.746), kol bir kaynaktan büyük kola katıldığı yere kadar
(birleşmede debisi büyük olan sürer), kademe Dünyam'ın eşikleriyle ağızdaki debi ve boydan; çizgi 0,01°'ye sadeleşir.
7.558 kol (k1 170, k2 497, k3 1.349, k4 5.542), 223 bin nokta, `veri/nehir.json` 2 MB. En büyük: Amazon 205.604 m³/s,
5.917 km. Kalınlık Dünyam'daki `tabanK` (debinin 0,75 kuvveti); uzakta yalnız büyük kademeler. Göller Natural Earth'ten
kalır; Natural Earth nehirleri `nehir.json` yüklenemezse yedek. İndirme 544 MB (`HydroRIVERS_v10_shp.zip`); yalnız shp, shx,
dbf gerekir, üretici dbf'yi doğrudan okur.

```bash
mkdir -p gercek/_ham/hydrorivers && curl -o gercek/_ham/hydrorivers/h.zip https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_shp.zip
(cd gercek/_ham/hydrorivers && unzip h.zip 'HydroRIVERS_v10_shp/*.shp' 'HydroRIVERS_v10_shp/*.shx' 'HydroRIVERS_v10_shp/*.dbf' && rm h.zip)
python gercek/uret/nehir_debi.py
```

## Bitki örtü yapısı ve yüzey çökeli (11 Aralık)

Dünyam'daki iki seçeneğin karşılığı. **Bitki → Örtü yapısı** (`uret/yapi_gozlem.py`, `og`/`om`): gözlem Ramankutty ve Foley
1999'un 15 sınıfı `uretim/bitki/yapi_ayar.py`'nin `RF_YAPI` eşlemesiyle yedi yapıya; model Dünyam'ın yapı kuralları gerçek Dünya'da
ayarlı eşiklerle, WorldClim 10' (`yapi_ayar.py`'nin `_yapi_ayar.npz`'si; yer düzeltmeleri yok). Uyum (buz dışı, z3) %64. Gözlem
payları (bütün kara): kapalı orman %38, çıplak %22 (buz dahil), açık ağaçlık %13, otlak %10, seyrek %8, tundra %5, çalılık %4.
**Kaya → Yüzey** (`uret/yuzey_gozlem.py`, `kyu`): gevşek örtünün yeri GLiM'in pekişmemiş çökel sınıfından (buz dışı karanın %28'i),
türü GUM v1.0'dan (0,5°, `yuzey_ayar.py`'nin `gum_tur` eşlemesi); tür sınırları bu yüzden ~55 km'lik basamaklı. Paylar (buz dışı
kara): alüvyon %10,4, kumul %7,2, karışık %4,6, yamaç %2,4, buzul %1,1, göl ve tuzla %1,0, lös %0,9. Yüzey modelinin gerçek Dünya
haritası eklenmedi (ayarı `yuzey_ayar.py`'de, uyum %53). Seçimler ayarlarda saklanır (`bitkiMod`, `kayaMod`).

```bash
python uretim/bitki/yapi_ayar.py gercek/_ham/yapi && python gercek/uret/yapi_gozlem.py
python gercek/uret/yuzey_gozlem.py gercek/_ham/gum/GUM_v1.0 && python gercek/uret/dizin.py
```

## Levhalar (11 Aralık)

Dünyam'daki Levhalar katmanının karşılığı, `uret/levha.py`. Kaynak Bird 2003 PB2002 modeli (52 levha, 5.824 sınır adımı; her
adımda Bird türü ve göreli hız; GeoJSON `github.com/fraxen/tectonicplates`, `_ham/pb2002/`) ve Smithsonian GVP Holosen volkanları
(1.209; WFS, `_ham/gvp/holosen.json`). Aynı levha çifti ve türdeki ardışık adımlar tek çizgi (1.687). Dalma yönü PLATEBOUND'daki
eğik çizgiden ("NA/PA" Aleut: üstteki soldaki; "NZ\SA" And: sağdaki), dişin tarafı sınırın iki yanındaki levha kimliğinden;
73 dalma çizgisinin 71'inde bulundu. Renkler ve çizim Dünyam'ınkiyle aynı (yakınsak kırmızı, ıraksak yeşil, kıta yarığı kesik,
dönüşüm turuncu); volkanlar son patlaması 1900 ve sonrası (439) parlak, daha eskiler soluk. Levha kimliği 0,25° (`levha.png`),
balon dokunulan levhayı ve en yakın sınırı (300 km) ya da volkanı (25 km) verir; kartın Yeryüzü bölümünde Levha, En yakın
sınır, Volkan satırları. Sınır uzunluğu: okyanus sırtı 67 bin km, dalma-batma 51 bin, okyanus dönüşüm fayı 48 bin, kıta yarığı 27
bin, kıta dönüşüm fayı 26 bin, kıta çarpışması 23 bin, okyanusal yakınsama 17 bin km.

```bash
mkdir -p gercek/_ham/pb2002 gercek/_ham/gvp
for f in PB2002_steps PB2002_plates; do curl -o gercek/_ham/pb2002/$f.json https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/$f.json; done
curl -o gercek/_ham/gvp/holosen.json "https://webservices.volcano.si.edu/geoserver/GVP-VOTW/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=GVP-VOTW:Smithsonian_VOTW_Holocene_Volcanoes&outputFormat=application%2Fjson"
python gercek/uret/levha.py
```

## Doğal tehlike ayarı (18 Aralık)

`uret/tehlike_ayar.py`, Dünyam'ın tehlike kurallarını (`uretim/tehlike/kural.py`) gerçek Dünya'da uydurur ve
`uretim/tehlike/ayar.json`'u yazar; yöntem ve uyum `uretim/tehlike/README.md`'de. Ek kütüphane `tifffile`. Ham veri: GEM
Küresel Deprem Tehlike Haritası v2023.1 (PGA, 475 yıl, kaya; CC BY-NC-SA 4.0) ve NOAA NCEI tsunami tırmanmaları; levha ve
volkanlar `veri/levha.json`'dan.

```bash
mkdir -p gercek/_ham/gem gercek/_ham/tsunami
curl -L -o gercek/_ham/gem/gem.zip "https://zenodo.org/records/8409647/files/GEM-GSHM_PGA-475y-rock_v2023.zip?download=1"
(cd gercek/_ham/gem && unzip gem.zip)
for p in $(seq 1 176); do curl -s -o gercek/_ham/tsunami/r_$p.json "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/runups?page=$p"; done
pip install tifffile && python -I gercek/uret/tehlike_ayar.py
```

Öbür tehlikeler (19 Aralık) bölüm bölüm koşulur (`--taskin`, `--yangin`, `--tropik`, `--heyelan`, `--cig`, `--firtina`,
`--sel`, `--fay`); her bölüm ayar.json'un yalnız kendi anahtarını yazar. Deprem fayları (20 Aralık, `--fay`, ~10 dk):
GEM Küresel Etkin Fay veritabanı GAF-DB (CC BY-SA 4.0). Ek kütüphaneler `pyshp` (HydroRIVERS) ve `netCDF4` (GFED5,
NCEP). Taşkın: JRC GloFAS v2.1.2 100 yıllık taşkın haritası (271 parça; betik kendisi indirir, 1/30°'ye toplayıp siler) ve
HydroRIVERS v1.0. Yangın: GFED5 yanan alan (Zenodo 7668424). Tropik fırtına: IBTrACS v04r01. Orta enlem fırtınası: NCEP/NCAR
Reanalysis 1, 6 saatlik 10 m rüzgâr 2011-2020 (~1 GB), aylık 2 m sıcaklık, kara maskesi. Heyelan, çığ ve selin ham verisi yok
(repo içindeki `veri/ky` kaya, `veri/yuk` yükseklik ve WorldClim iklimiyle).

```bash
mkdir -p gercek/_ham/hydrorivers gercek/_ham/gfed5/ba gercek/_ham/ibtracs gercek/_ham/ncep gercek/_ham/heyelan gercek/_ham/gaf
curl -L -o gercek/_ham/gaf/gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
curl -o gercek/_ham/hydrorivers/h.zip https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_shp.zip
(cd gercek/_ham/hydrorivers && unzip h.zip 'HydroRIVERS_v10_shp/*.shp' 'HydroRIVERS_v10_shp/*.shx' 'HydroRIVERS_v10_shp/*.dbf' && rm h.zip)
curl -L -o gercek/_ham/gfed5/BA.zip https://zenodo.org/api/records/7668424/files/BA.zip/content
(cd gercek/_ham/gfed5 && unzip -d ba BA.zip)
curl -o gercek/_ham/ibtracs/since1980.csv https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.since1980.list.v04r01.csv
P=https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis
for y in $(seq 2011 2020); do for c in uwnd vwnd; do curl -s -o gercek/_ham/ncep/$c.10m.gauss.$y.nc $P/surface_gauss/$c.10m.gauss.$y.nc; done; done
curl -o gercek/_ham/ncep/land.sfc.gauss.nc $P/surface_gauss/land.sfc.gauss.nc
curl -o gercek/_ham/ncep/air.2m.mon.mean.nc $P.derived/surface_gauss/air.2m.mon.mean.nc
pip install pyshp netCDF4
for b in taskin yangin tropik heyelan cig firtina sel fay; do python -I gercek/uret/tehlike_ayar.py --$b; done
```

## Ulaşım ayarı (20 Aralık)

`uret/ulasim_ayar.py`, Dünyam'ın ulaşım kurallarını (`uretim/ulasim/kural.py`) gerçek Dünya'da ayarlar ve
`uretim/ulasim/ayar.json`'u yazar: yelkenli hız kutbu (CLIWOC 2.1 jurnallerinden, `veri/ruzgar.png` ve `akinti.png`
üzerinde), rota verimi (sefer parçalarının yarısında uydurulur, öbür yarısında sınanır), ORBIS v2 açık deniz kenarlarıyla
karşılaştırma, deniz buzu eşiği (`veri/deniz.png`), eğim ölçeği (80 rastgele terrarium z8 karosu, tohum 7). Yöntem ve sayılar
`uretim/ulasim/README.md`'de. Ek kütüphane yok (gpkg `sqlite3` ile okunur). Ham veri (indirme ~95 MB, açılmış gpkg 190 MB):

```
mkdir -p gercek/_ham/orbis gercek/_ham/cliwoc gercek/_ham/terrarium
S=https://stacks.stanford.edu/file/druid:mn425tz9757
curl -L -o gercek/_ham/orbis/orbis_edges_0514.csv $S/orbis_edges_0514.csv
curl -L -o gercek/_ham/orbis/orbis_nodes_0514.csv $S/orbis_nodes_0514.csv
curl -L -o gercek/_ham/cliwoc/cliwoc21-data.zip https://www.historicalclimatology.com/downloads/cliwoc21-data.zip
(cd gercek/_ham/cliwoc && unzip -j cliwoc21-data.zip '*.gpkg')
python3 -I - <<'P' > gercek/_ham/terrarium/karolar.txt
import numpy as np, math
from PIL import Image
S=np.asarray(Image.open('gercek/veri/deniz.png'))[:360]; kara=S[...,2]==0
rng=np.random.default_rng(7); out=[]
while len(out)<80:
    x=int(rng.integers(0,256)); y=int(rng.integers(0,256)); n=2**8
    lon=(x+.5)/n*360-180; lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+.5)/n))))
    if abs(lat)>60: continue
    if kara[int((90-lat)/.5), int((lon+180)/.5)]: out.append((x,y))
for x,y in out: print(x,y)
P
while read x y; do curl -sS -o gercek/_ham/terrarium/8_${x}_${y}.png https://s3.amazonaws.com/elevation-tiles-prod/terrarium/8/$x/$y.png; done < gercek/_ham/terrarium/karolar.txt
python -I gercek/uret/ulasim_ayar.py
```

## Toprak türleri (11 Aralık)

Sahibi: "gerçek dünya kısmına eklemediğimiz şeyleri ekle". Dünyam'daki Toprak katmanının karşılığı, `uret/toprak_gozlem.py`.
**Gözlem** (`sg`, z0-z3): SoilGrids 2.0 WRB en olası sınıfı (z4, `uret/toprak_ham.py`) z3'e 2 × 2 çoğunlukla; 30 WRB grubu
Dünyam'ın 21 türüne `uretim/toprak/toprak_ayar.py`'nin `SG_DUNYAM` eşlemesiyle (Nitisol ve Plinthosol Ferralsol, Phaeozem
Chernozem, Stagnosol ve Planosol Gleysol...). SoilGrids'in boş bıraktığı kara 6 piksele kadar en yakın türle, Köppen EF ve
kalan boşluk "Buz ve çıplak kaya". **Model** (`sm`): Dünyam'ın toprak tablosu gerçek Dünya'da (`TOPRAK_HARITA=... toprak_ayar.py`,
WorldClim 10'), azonal kurallar (nehir Fluvisol'ü, volkan Andosol'ü, rendzina) yok. Gözlem/model seçimi Bitki ve Hayvanlar'la
ortak. Uyum (buz dışı kara, z3) %48; tablo yarıkürede kurulup ötekinde sınanınca %30 ve %32. Gözlem payları (bütün kara):
Cambisol %16,3, Luvisol %10,6, buz ve çıplak kaya %9,8, Ferralsol %9,4, Arenosol %7,7, Acrisol %7,5, Leptosol %7,3.
Kartta Toprak satırı artık her katmanda (önce yalnız Tarım açıkken): Dünyam türü, SoilGrids sınıfı ve model.

```bash
TOPRAK_HARITA=gercek/_ham/toprak_model_10m.npy python uretim/toprak/toprak_ayar.py gercek/_ham/yapi gercek/_ham/soilgrids_wrb_z4.npy
python gercek/uret/toprak_gozlem.py && python gercek/uret/dizin.py
```

## Buradan bak (26 Aralık)

Sahibi: "Bunun bir benzerini gerçek dünya atlasına da uygulamak istiyorum. Gerçek görüntülerle. Çok işe yarar olur"; seçimi: uydulu 3B
arazi ve gerçek fotoğraflar birlikte, üstünde gerçek Güneş, Ay ve yıldızlar. Karttaki "Buradan bak" açar. Dosyalar: `bak.js` (ekran, arazi, gök
çizimi, fotoğraf; ilk basışta yüklenir), `bak_hesap.js` (gök hesabı, ekrandan bağımsız), `bak.css`.

- **Arazi:** bakılan yerin 200 km çevresi, 900 yön × 480 halka. Yükseklik Mapzen Terrarium (z12, z10, z8; yüksek enlemde bir ya da birkaç seviye
  kaba), altında atlasın kendi ETOPO'su (`veri/yuk`, z4): internet yoksa arazi ondan kurulur. Kaba seviyelerde deniz tabanı da var; atlasın kara
  maskesine göre deniz 0 m'ye çekilir. Eğrilik ve kırılma dahil, düşey abartma yok.
- **Keskin görüntü (sahibi: "Görüntü daha yüksek çözünürlüklü ve okunabilir olsun"):** Esri World Imagery, z17, z16, z14, z12, z9 (Türkiye'de z17 pikseli
  0,9 m; kaynak çoğu karada 0,3-1,2 m). Sahibin kendi ArcGIS Location Platform anahtarıyla (yalnız Basemaps yetkisi, ayda 2 milyon döşeme ücretsiz); anahtar
  `localStorage`'da durur, repoya YAZILMAZ, her adreste (önizleme, yayın) ayrı girilir ve en çok bir yıl geçerlidir. Geçersizse silinir, Sentinel-2'ye
  dönülür. Anahtarsız eski adres (`services.arcgisonline.com`) teknik olarak açık ama Esri uygulamaların ondan geçmesini istiyor; yayında kullanılmaz.
- **Anahtarsız görüntü:** Sentinel-2 cloudless 2024 (EOX), z14, z13, z12, z10, z8; açılış yüksekliği 1 km (anahtarla 300 m). Piksel 10 m: 2 m yükseklikten bakınca yakın zemin tek renk leke oluyordu
  (taslakta görüldü), bu yüzden bakış 300 m, 1 km ya da 3 km yukarıdan. Görüntü bulutsuz bir yıllık birleşimdir: karı ve bitkisi seçilen tarihe göre
  değişmez; ışık (Güneş'in yönü, gece) değişir.
- **Veri miktarı:** yer başına 48 yükseklik ve 216 görüntü döşemesi, dağlık yerde ~10 MB; anahtarla 400 görüntü döşemesi, ~14 MB. "Buraya git" komşu yere geçince inmiş döşemeler yeniden istenmez.
- **Gök:** Güneş ve Ay Meeus'un formülleriyle; `ephem` 4.2 ile 1980-2060 arası 600 rastgele yer ve anda karşılaştırıldı: en büyük fark Güneş'te 0,009°,
  Ay'da 0,030° (Ay'ın çapı 0,5°). Güneş ve Ay tutulması bu konumlardan çıkar; Ay'ın hatası yerde ~70 km (0,01°), en kötü ~200 km kaymaya karşılık gelir, tam tutulma şeridinin
  kenarına yakın yerde "tam mı, parçalı mı" sorusuna güvenilmez. Yıldızlar HYG
  (kadir ≤ 5, 1.637 yıldız), takımyıldız çizgileri d3-celestial. Gezegenler yok. Geniş açıda Güneş ve Ay en çok 4 kat büyütülür, yakınlaşınca gerçek boyuttadır.
- **Saat:** yerin kendi saat dilimi (`veri/saat.png`, 0,1°; yaz saatini tarayıcı hesaplar). 2026-2028'de aynı kurallı dilimler birleşik, eski
  tarihlerde saat kayabilir. Açılışta orası karanlıksa öğle gösterilir; "Şimdi" o anı açar.
- **Yer adları:** atlasın çevrimdışı dizininden 150 km içindeki şehir, doruk, göl; arada arazi varsa yazılmaz. Dizinde köy yok.
- **Fotoğraflar:** Wikimedia Commons. İlk sürüm "seçkin ve yakın" diye seçiyordu, Refahiye'de kelebekler geldi (sahibi: "fotolar çok alakasız"). Şimdi 2 km
  içindeki bütün fotoğraflar, 12'den azı uygunsa 8, 30, 70 km içinde metninde manzara, dağ, vadi, göl, köy, kale gibi sözcük geçenler aranır (`MSOZ`); başlık ve kategorilere göre
  canlı, eşya, insan, taşıt, iç mekân elenir (`ELE`, `canli`); kalanın manzara, yapı ya da yerin adını taşıması gerekir (`secili`; yer adı en az 3 fotoğrafın ortak kategorisinden bulunur).
  Sıra en yakından uzağa (sahibi: "En başta o noktaya en yakın olanlar gözüksün"); aynı yerin seri çekiminden tek fotoğraf kalır. Kategorisi yanlış ya da eksik fotoğraf yine kaçabilir. Çekeni ve lisansı altında yazar. Issız yerde olmayabilir.
  Commons gerçek tarayıcıya dakikada 200 istek tanır, burada yer başına en çok 4 arama; 429 gelirse beklenip yeniden denenir.
- **Gizlilik:** bakılan yerin konumu EOX ya da Esri, AWS ve Wikimedia'ya gider (yalnız "Buradan bak"a basınca).
- **Lisans:** EOX görüntüsü CC BY-NC-SA 4.0: ticari kullanılamaz. Ticari gerekirse 2016 sürümü CC BY 4.0.

### Yerden (29 Aralık)

Sahibi: "Gerçek dünya gerçek görüntülerde insan gözünden yani yerden görme istiyorum"; seçimi: fotoğraflar uygulama içinde, yanında Google düğmesi.
"Buradan bak"ta yükseklik seçiminin başındaki "Yerden". Dosya: `yerden.js` (ilk basışta iner), stil `bak.css`.

- **Neden fotoğraf:** uydu görüntüsü 2 m yükseklikten denendi; yakın zemin bulanık leke, ağaç ve bina yok. Yer görüntüsü ancak orada çekilmiş fotoğraftan gelir.
- **Kaynaklar:** Panoramax (`api.panoramax.xyz`, anahtarsız) ve Mapillary (sahibin ücretsiz Client Token'ı; `localStorage`'da `gercek-mapillary`, repoya YAZILMAZ,
  her adreste ayrı girilir, reddedilirse silinir). Panoramax'ın kapsamı 29 Aralık'ta 5 km çevrede ölçüldü: İstanbul ve İzmir merkezinde bol 360°, Göreme ve Trabzon'da
  düz fotoğraf, Van'da az; Ankara, Konya, Antalya, Erzurum'da en çok bir iki, Refahiye'de 30 km içinde hiç. **Mapillary'nin kapsamı anahtar olmadan ölçülemedi.**
- **Anahtar sınaması (30 Aralık, sahibi: "Anahtarı giriyorum ama tekrar google street view e dönüyor"):** Client Secret da `MLY|` ile başlar; Mapillary onu reddetmez, boş liste
  döner ([forum](https://forum.mapillary.com/t/new-app-graph-api-returns-no-images-error-subcode-33/10767)). Anahtar kaydedilmeden Eyfel çevresinde küçük bir kutuyla denenir; boş dönerse
  Client Secret olduğu, reddedilirse reddedildiği yazılır. Anahtar çalışıp o yerde fotoğraf yoksa bu da ayrı yazılır.
- **Arama:** 60 m, 250 m, 1 km, 4,5 km halkalar; 360° bulununca durur. Sonra Panoramax 30 km, Mapillary çevredeki 8 kutu (kutu 0,01 derece kareden küçük olmalı). Düz fotoğraf iki kat
  uzaktaymış gibi sayılır. Dosyası olmayan ya da sunucusu cevap vermeyen fotoğraf atlanır.
- **Görüntü:** önce 2048 piksellik kopya, üstünde yarım saniye durulursa asıl boyu (en çok 6144 piksel; tek fotoğraf birkaç MB, ölçülen birinin aslı 10 MB; veri tasarrufu açıksa inmez).
  Oklar 3-60 m içindeki komşu 360°'lere götürür. Tarih fotoğrafın çekildiği aydır; ışık seçilen saate göre değişmez.
- **Yön:** Panoramax'ta `view:azimuth` resmin ortasının pusulası (Eyfel Kulesi'yle doğrulandı: 350° hesaplandı, ekranın ortasında çıktı); yoksa yön yazılmaz, ok çıkmaz. Mapillary'de hesaplanmış
  duruş (`computed_rotation`) eğikliği de düzeltir, pusulayla 20 dereceden çok ayrışırsa kullanılmaz. **Mapillary'nin gerçek cevabıyla denenmedi** (anahtar yok); testte yalnız taklit cevap var.
- **Google Street View:** anahtarsız Maps bağlantısı, uygulamadan çıkıp Google Haritalar'ı açar. İçine gömmek anahtar ister, yapılmadı.
- **Gizlilik:** bakılan yerin konumu Panoramax'a, anahtar varsa Mapillary'ye gider; Google'a yalnız düğmeye basınca. Çekenin kullanıcı adı e-posta adresiyse yalnız @ öncesi yazılır.

Veri: `python3 gercek/uret/gok.py` (`timezonefinder` ister; ham dosyalar betiğin başında).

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
    python gercek/uret/idari.py        # il ve ilçe sınırları (pyarrow, shapely ister)
    python gercek/uret/yerler.py       # yer adı dizini ve harita etiketleri
    python gercek/uret/yasam_gozlem.py # bitki ve hayvanlar: gözlem (~2 dk)
    python gercek/uret/yasam_model.py  # bitki ve hayvanlar: Dünyam'ın modeli (~3 dk, ~8 GB)
    python gercek/uret/yasam_kiyas.py  # karşılaştırma (gercek/kiyas/, veri/yasam_kiyas.json)
    python gercek/uret/kaya_gozlem.py <LiMW_GIS 2015.gdb> [Dünyam reposu]   # kaya türleri, GLiM (~10 dk; pyogrio, rasterio, shapely)
    python gercek/uret/dizin.py        # hangi döşemelerin var olduğu

`yayinla.sh` `gercek/` klasörünü `site/`ye kopyalar.

## Lisanslar

Beck vd. 2023: CC BY 4.0. WorldClim 2.1: akademik ve ticari olmayan kullanım,
kaynak gösterilerek. ETOPO 2022, NCEP/NCAR, OISST, GDP: ABD hükümeti verisi,
kamu malı (GDP climatology CC BY 4.0). Natural Earth: kamu malı. SoilGrids 2.0: CC BY 4.0 (Poggio vd. 2021). GAEZ v4: FAO ve IIASA, kaynak gösterilerek. GeoNames ve geoBoundaries: CC BY 4.0. Mapzen Terrain Tiles: kaynakların kendi lisansları (SRTM, GMTED, ETOPO1 kamu malı; EU-DEM Copernicus; ayrıntı joerd attribution.md). OpenStreetMap: ODbL, sonuçlar © OpenStreetMap katkıcıları. RESOLVE Ekobölgeleri 2017: CC BY 4.0. Ramankutty ve Foley 1999: SAGE, kaynak gösterilerek. BiodiversityMapping.org (Jenkins vd. 2013): kaynak gösterilerek (IUCN ve BirdLife verisinden). GLiM (Hartmann ve Moosdorf 2012): CC BY 3.0 (PANGAEA).


## Ölçüm (4 Aralık)

Dünyam'daki araçla aynı: sağ üstte cetvel düğmesi ya da ayrıntı kartında "Buradan ölç". Dokunuş nokta koyar, köşe sürüklenince taşınır ve büyüteç açılır, uzun basış parmağın altına köşe koyar, ilk köşeye dokununca alan kapanır. Mesafe büyük daire, alan büyük daire kenarlı küresel çokgen; Dünya'nın ortalama yarıçapı 6.371 km (WGS84'e göre hata %0,5'in altında; İstanbul-Ankara 349 km). Kart: yolda yükseklik profili (ETOPO z2, ~10 km; denizde derinlik) ve Köppen şeridi; alanda kara payı, ilk üç Köppen sınıfı, yağış ve sıcaklık (WorldClim z2), en yüksek nokta, Türkiye ile oran (~430 örnek).

## Ulaşım (29 Aralık)

Sahibi: "Ulaşım katmanını gerçek dünyaya da ekle". Kurallar Dünyam'ınkinin aynısı (`uretim/ulasim/kural.py`, `ayar.json`; yöntem
`uretim/ulasim/README.md`), görünümler ve kart da aynı: Rota, Geçilebilirlik, Doğal koridorlar; yaya, atlı, kervan, tekne ve gemi; aylık.

```
sh gercek/uret/indir.sh                 # + GRUN (elle, betiğin sonundaki adres)
python gercek/uret/nehir_rejim.py       # ~25 sn, _ham/hydrorivers/rejim50.npz
python gercek/uret/ulasim.py            # ~8 dk, 4 çekirdek, ~9 GB bellek
```

**Izgara** 1/8°, 60°G-84°K, 2880 × 1152 hücre; 180° boylamında kapanır, Antarktika yok. **Yol, köprü, liman, kanal ve baraj yoktur**;
örtü insan etkisinden önceki doğal örtüdür (Ramankutty ve Foley), bu yüzden bugünkü ya da Roma yollarındaki sürelerden uzundur. Süveyş,
Panama ve Korint karadır.

**Dünyam'dan farkları:**

- **Dar boğazlar.** 1/8° hücrede İstanbul ve Çanakkale kara çıkar. Kıyı (Natural Earth 1:10m) 1/192°'de çizilir; iki denizi en çok 14
  hücrelik zincirle bağlayan ve deniz yolunu 5 kattan çok kısaltan geçit boğazdır (dünyada 2.917 hücre). Tekneye deniz, yürüyene karadır:
  kayıkla geçer, bekleme eklenmez (VARSAYIM).
- **Gemi kara dilinden atlamaz.** Çapraz ve at hamlesinde arada kara varsa kenar yoktur. Bu kural olmadan gemi Büyük Okyanus'tan
  Nikaragua Gölü'ne 14 km'lik kıstağın üstünden geçiyordu. **Dünyam'da bu kural yok**: orada da gemi bir hücrelik kara dilinden atlayabilir.
- **Nehrin aylık rejimi** GRUN v1'in akışından (Ghiggi vd. 2019, 1902-2014), yıllığı HydroRIVERS debisine ölçekli, havza boyuyla ve gölle
  gecikmeli (0,1 ay + yol / 8.000 km + göl payı en çok 4 ay). Ölçülen aylarla fark (payların karekök ortalaması): Mekong Kratie 0,21,
  Vientiane 0,11, Orinoco Ciudad Bolívar 0,26. Gecikme bu üç istasyona bakılarak ayarlandı, bağımsız sınama değildir. Dünyam'ın gecikme
  formülü (0,5 ay + yol / 2.000 km) bu ölçümlere göre mevsimi fazla düzlüyordu; Dünyam değiştirilmedi.
- **Rota A\*** ile ve ayrı iş parçacığında (`gercek/ulasim.js`, Worker): 3,3 milyon hücre ana parçacıkta haritayı dondururdu. Sonuç
  Dijkstra ile aynıdır; tarayıcı süreleri üreticinin denetim süreleriyle karşılaştırılır (en büyük göreli fark 2 × 10⁻⁵).
- **Koridor** 1.600 nokta, 1.200 km'den yakın çiftler. Kuş uçuşu çizgisi 100 km'den uzun kesintisiz su kesen çift sayılmaz
  (VARSAYIM): Mısır'dan Arabistan'a bütün Kızıldeniz'i dolaşan çiftler kıyıyı tek parça boyuyordu.

**Bilinen eksikler.** Şelale ayrı işlenmez: eğim 20 km boyunca ortalanır, kapanma akış hızı 3 m/s'yi aşınca olur; bu yüzden
Kongo'da İnga çevresinin çoğu kapalıyken Asvan çağlayanı ve Boyoma bütün yıl, Niagara, Viktorya ve Khone çoğu ay açık görünür. Nehirde yelken yok (Nil'de kuzey rüzgârıyla yukarı çıkış bu yüzden yavaş:
Kahire-Asvan Ağustos'ta 38 gün). İklim 1970-2000, buz 1991-2020 ortalamasıdır. Kara süreleri tarihsel yolculuklarla sınanmadı.

`veri/`: `ulasim_a.png`, `ulasim_b.png`, `ulasim_c.png` (hücreler; düzen `ulasim.py` başlığında), `ulasim.json`, `ulasim_nehir.json` (6 MB).
