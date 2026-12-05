# Gerçek Dünya atlası

Dünyam uygulamasının görünümünde, gerçek Dünya'nın atlası. Arayüz 3 Aralık'tan beri Dünyam'ın C tasarımı (sahibi:
"arayüz güncellemesini ona da uygula"): üstte başlık ve lejant şeridi, altta katman kadranı ve ay
cetveli (oynat), dokununca halka ve açık katmanın değerini veren çağrı balonu, balondan ayrıntı
kartı (kısa özet, dört sayı, klimagram, tek satırlık konular), katman, arama ve ayarlar alttan
açılan levhalarda; görünüm `../style.css`'ten, farklar `gercek.css`'te. Açmak: `gercek/`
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

**6 Aralık: düzeltmeler** (sahibi: "Tamam düzeltmeleri yap"; tanı ve sayılar `tarim/GERCEK_EKSIKLER.md`). En uygun ekin
artık uygunluk × değer (gözlenen tercihten kestirildi) × yılda hasatla seçiliyor; toprakta ekin toleransı, patateste gece
sıcaklığı, derece-gün sınırları, çeltikte teras, sızma ve set içi birikim; sulamaya Tarihsel Sulama Verisi 1900 (Siebert vd.
2015; `uret/sulama1900.png`) eklendi. Haritanın en uygun ekini gözlenen baskın ekinle (2010) %23 yerine %45 aynı; puanın
gözlenen tarım alanıyla Pearson'ı 0,46 → 0,43, GAEZ düşük girdiyle Spearman 0,79 → 0,75. Dağılım (sulamalı, kara): elverişsiz
%32, çok düşük %7, düşük %20, orta %17, yüksek %12, çok yüksek %3, buz %10; en uygun ekin buğday %18, mısır %15, çeltik %12,
darı %4, yulaf %2. Aşağıdaki 5 Aralık sayıları eski sıralamayla.

**5 Aralık: ekin modeli** (sahibi: "Gerçek dünyaya da uygula bunu"). Dünyam'daki ekin modeli (`tarim/ekin.py`, `TARIM.md`)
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

Dünyam'daki Tarım katmanının (`tarim/tarim.py`) gerçek veriyle karşılığı: aynı dört etken (ısı, su, toprak, arazi), aynı
birleşim (karekök(en zayıf × geometrik ortalama)), aynı sınıf eşikleri ve viridis rampası; iki varyant, "Nehirle sulamalı"
ve "Yalnız yağmur". Girdiler: aylık sıcaklık ve yağış mevcut `t0-t3`, `p0-p3` döşemelerinden (WorldClim); potansiyel
buharlaşma Oudin vd. 2005, kar ve toprak kovası `su/akim.py` ile aynı; eğim ve yükseklik `yuk` döşemelerinden (ETOPO);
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
    python gercek/uret/dizin.py        # hangi döşemelerin var olduğu

`yayinla.sh` ve `tunel.bat` `gercek/` klasörünü `site/`ye kopyalar (iki liste aynı).

## Lisanslar

Beck vd. 2023: CC BY 4.0. WorldClim 2.1: akademik ve ticari olmayan kullanım,
kaynak gösterilerek. ETOPO 2022, NCEP/NCAR, OISST, GDP: ABD hükümeti verisi,
kamu malı (GDP climatology CC BY 4.0). Natural Earth: kamu malı. SoilGrids 2.0: CC BY 4.0 (Poggio vd. 2021). GAEZ v4: FAO ve IIASA, kaynak gösterilerek. GeoNames ve geoBoundaries: CC BY 4.0. Mapzen Terrain Tiles: kaynakların kendi lisansları (SRTM, GMTED, ETOPO1 kamu malı; EU-DEM Copernicus; ayrıntı joerd attribution.md). OpenStreetMap: ODbL, sonuçlar © OpenStreetMap katkıcıları.


## Ölçüm (4 Aralık)

Dünyam'daki araçla aynı: sağ üstte cetvel düğmesi ya da ayrıntı kartında "Buradan ölç". Dokunuş nokta koyar, köşe sürüklenince taşınır ve büyüteç açılır, uzun basış parmağın altına köşe koyar, ilk köşeye dokununca alan kapanır. Mesafe büyük daire, alan büyük daire kenarlı küresel çokgen; Dünya'nın ortalama yarıçapı 6.371 km (WGS84'e göre hata %0,5'in altında; İstanbul-Ankara 349 km). Kart: yolda yükseklik profili (ETOPO z2, ~10 km; denizde derinlik) ve Köppen şeridi; alanda kara payı, ilk üç Köppen sınıfı, yağış ve sıcaklık (WorldClim z2), en yüksek nokta, Türkiye ile oran (~430 örnek).
