# Ekin modeli gerçek Dünya'da: ortaya çıkan eksikler (5 Aralık)

Sahibi: "Gerçek dünyaya uygulayınca ne gibi eksiklerini ortaya çıktı onu bul araştır." Model değişmedi; bu belge yalnız
ölçüm ve tanı. Ekin modeli (`uretim/tarim/ekin.py`) Dünyam ile gerçek Dünya'da aynı; aşağıdaki kusurların çoğu Dünyam'da da var,
yalnız orada sınayacak gözlem yok. Her maddenin sonunda Dünyam'ı etkileyip etkilemediği yazılı.

## Yöntem

- **Örneklem.** Gerçek Dünya girdileri (`gercek/uret/tarim_ekin.py` girdiler: WorldClim, SoilGrids, ETOPO) ile z3 ızgarasının
  her 3. satır ve sütunu, buzsuz kara: 839.829 hücre. 22 ekinin hepsi için puan ve etkenler, **yalnız yağmur** (karşılaştırılan
  GAEZ katmanları da yağmurla). Bütün oranlar alan ağırlıklı (cos enlem).
- **GAEZ v4 düşük girdi, ekin bazında** (FAO ve IIASA; Fischer vd. 2021): `sxLr_<ekin>` uygunluk indeksi, 1981-2010, yağmurla,
  5′. Adres `https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/res05/CRUTS32/Hist/8110L/sxLr_<kod>.tif` (yüksek girdi
  `8110H`'de; Gerçek Dünya'nın GAEZ katmanı yüksek girdili). Düşük girdi "gübre yok, ilaç yok, en az koruma önlemi, geçimlik"
  demek: 16-17. yüzyıla en yakın GAEZ düzeyi. 20 ekin eşleşti (üzüm ve hurma GAEZ'de yok).
- **Gerçek ekin dağılımı:** GAEZ v4 Tema 6, 2010 hasat alanı (SPAM tabanlı), 15 ekin grubu,
  `res06/T/2010/<kod>_2010_har.tif`. Moderndir (mısır ve şeker kamışı 1600'den çok yaygın); ekin kimliğini sınamak için
  kullanıldı, hasat alanı hücrenin %10'unu geçen 152.625 hücre.
- **Gözlenen tarım alanı:** Potapov vd. 2021 (Gerçek Dünya'nın "Tarım alanı" katmanı).

## Özet sayılar

| ölçüt | değer |
|-|-|
| bizim en iyi puan vs GAEZ düşük girdi en iyi | Pearson 0,74, Spearman 0,79; ortalama 26 / 32 |
| bizim puan vs gözlenen tarım alanı | Pearson 0,46 (GAEZ düşük girdi 0,39) |
| en uygun ekin GAEZ düşük girdiyle aynı | %22 |
| gözlenen baskın ekin (2010) bizim birincimiz | %23 |
| gözlenen baskın ekin bizim ilk üçümüzde | %49 |
| ilk iki ekin arasında fark 3 puandan az | ekilebilir alanın %73'ü |

Toplam elverişlilik iyi: GAEZ ile ve gözlemle uyum, ayarlı eski modelle aynı düzeyde. **Zayıf olan ekin kimliği.**

## Eksikler (etkiye göre)

### 1. "En uygun ekin" verime değil uygunluğa göre seçiliyor; çoğu yerde ilk ekinler berabere

Puan, ekinin en iyi koşuldaki durumuna oranı (× ürün ağırlığı). İki ekin de "tam uygun" olunca hangisinin daha çok yiyecek
verdiği bilinmiyor. Ekilebilir alanın %73'ünde ilk iki ekin 3 puan, %87'sinde 5 puan içinde; seçimi küçük sayısal farklar
belirliyor. Sonuç: gözlenen baskın ekin bizim birincimiz yalnız %23. Mısırın baskın olduğu hücrelerde (Amerika, Afrika) bizim
birincimiz mısır %6 (Iowa: buğday 95, mısır 87; ikisi de tam uygun sayılır). Çeltiğin baskın olduğu hücrelerde %20.

GAEZ en uygun ekini uygunlukla değil **ulaşılabilir verimle** karşılaştırır. Çare: sıralamayı düşük girdili ulaşılabilir verim ×
enerji (kcal/ha) ile yapmak; uygunluk puanı haritası olduğu gibi kalır. GAEZ v4 düşük girdi potansiyel verimleri aynı
klasörde (`ylLr_*`) ekin başına; kalori yoğunlukları FAO besin tablolarından. Ürün ağırlıkları (tahıl 1, kök 0,95...) bu işi
kaba yapıyordu. *Dünyam'da da aynı.*

### 2. Toprak puanı ekinden bağımsız: tropik asitli toprakta manyok, yam ve kum toprağında darı yanlış cezalanıyor

`toprak_puani`'nin besin terimi (`sq1`) toprak türüne bağlı, ekine değil; pH, derinlik, drenaj ve tuz ekine göre değişiyor ama
asit ve kum toleransı yok. GAEZ düşük girdinin ≥ 50 bulduğu, bizim < 30 bulduğumuz yerlerde sınırlayan etken çoğunlukla toprak:
muz (Ferralsol %53, Acrisol %24; toprak etkeni ort. 0,37), şeker kamışı (0,44), pamuk (0,40), darı (Arenosol %38; 0,29),
sorgum (0,36). Batı Afrika yam kuşağında (Nijerya 7,4°K) Acrisol üstünde yam 0,27, manyok 0,34, patates 0,39 toprak alıyor;
patates birinci çıkıyor. Gerçekte manyok asitli, alüminyumlu topraklara en dayanıklı ekinlerden: Porto Riko denemelerinde pH 4,5
ve %60 alüminyum doygunluğunda yüksek verim verdi, yam aynı toprakta kireçleme istedi
([Abruña-Rodríguez vd., FAO AGRIS](https://agris.fao.org/search/en/records/65e014130f3e94b9e5df0791));
manyok ve börülce asitli topraklarda fasulye, pirinç, mısır ve sorgumdan dayanıklı
([CIAT/CGIAR](https://cgspace.cgiar.org/server/api/core/bitstreams/8aa0d0b8-57ee-4758-9dd6-47afebeb5b63/content)).
GAEZ toprak puanını ekin ekin verir (model belgesi, edafik uygunluk bölümü).

Kurak tarafta da aynı: Konya (Calcisol) buğday 31, Suriye Cezire (Regosol) 37; toprak etkeni 0,35-0,48. Bereketli Hilal tahılın
anavatanı. Calcisol ve Regosol'ün tablo değerleri (`sq1` 0,45-0,50, derinlik) düşük girdili tahıl için sert.

Çare: ekin grubuna göre toprak toleransı (asit: manyok, börülce, çay; kum: darı, yerfıstığı, börülce; kireç: arpa, nohut) ya da
GAEZ'in ekin başına toprak puan tablolarını almak. *Dünyam'da da aynı.*

### 3. Gece sıcaklığı yalnız don için kullanılıyor: tropik ovada patates

Tropik (A) iklimlerde ekilebilir alanın %14'ünde en uygun ekin patates. Bunun üçte biri 500 m altında, ayların ortalaması
22-27 °C. GAEZ düşük girdinin < 20, bizim ≥ 50 bulduğumuz patates alanının yarısı Aw. Patates gece 18-22 °C'yi aşınca yumru bağlamayı
büyük ölçüde keser, 25 °C'de hiç bağlamayabilir; en uygun aralık 15-20 °C
([Anupma vd., ICAR](https://krishi.icar.gov.in/jspui/bitstream/123456789/8184/1/3%20Anupma.pdf);
[Rykaczewska 2015](https://link.springer.com/article/10.1007/s12230-015-9436-x);
[Kim ve Lee 2019](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2019.00300/full)).
Bizim ısı etkeni yalnız dönemin ortalamasına bakıyor (EcoCrop patates en uygun üst sınırı 25 °C) ve geceyi yalnız don için
kullanıyor. Aynı tür sorun serin mevsim ekinlerinde: nohut ve mercimeğin ≥ 40 alanı bizde %21,6, GAEZ düşük girdide %7,3;
bezelye %20 / %13, keten %18 / %12; fark savanada (Aw) ve Dfb'de. Gözlenen baklagil alanıyla bizim baklagil puanı ilişkisiz
(Spearman -0,02). Hindistan'ın kışlık (rabi) nohudu gerçek; savananın geri kalanı değil.

Çare: patates için gece sıcaklığı sınırı (yumru döneminde gece ort. 18-22 °C üstünde azalan), serin mevsim ekinlerine aynı tür
gündüz ve gece sınırı. Gece sıcaklığı zaten `gunluk_aralik`'tan geliyor. *Dünyam'da da aynı.*

### 4. Çeltik muson Asya'sında az çıkıyor

Çeltiğin baskın olduğu hücrelerde bizim ilk üçümüzde çeltik %30. Üç nedeni var:
(a) Yağmurla çeltiğin su etkeni yalnız yerinde yağan yağmuru sayıyor; ova çeltiği seddeli tarlada akış ve taşkın suyunu da tutar
(Chao Phraya ovası: yağış 896 mm, su etkeni 0,59, sorgum ve mısırın gerisinde). (b) Eğim: Cava'nın kuzey ovasında 4,9 km'lik
ETOPO eğimi çeltiği sıfırlıyor (arazi etkeni 0); teraslar modelde yok. Teras için küresel bir harita yok, yalnız bölgesel
(Çin) ve parsel örnekleri var ([ESSD 2025](https://essd.copernicus.org/articles/17/6315/2025/),
[GTPBD](https://arxiv.org/pdf/2507.14697)). (c) Madde 1: sorgum ve mısır çeltiğe birkaç puan yakın, verim sayılmıyor.
Bangladeş (87) ve Mekong (79) doğru.

Çare: ova çeltiğine yükseltiden türetilen akış toplama (düşük ve düz yerde su etkenine katkı); kurak olmayan dağlık tropikte
çeltik için teras seçeneği (eğim cezasını yumuşatmak) sahibinin kararı. *Dünyam'da (a) ve (c) aynı; (b) Dünyam'ın arazisinde de.*

### 5. Sulama yalnız Natural Earth'ün ana nehirleri

Yoğun tarım yapılan (≥ %40) yerlerin bir kısmı nehirle sulamalı seçenekte de < 20: gözlenen tarım alanının %4,3'ü. Bölge:
Kuzey Afrika ve Orta Doğu %28, Güney Asya %23, Orta Asya %17. Kanallar (Pencap: yağmurla buğday 6), deltalar (Nil Deltası'nın
ortası 0), kehriz ve kuyular yok. Natural Earth bazı kanalları içeriyor bazılarını içermiyor
([Natural Earth](https://www.naturalearthdata.com/?p=466)); küresel nehir verileri delta ve çatallanmaları çoğunlukla
kaçırıyor ([Eos](https://eos.org/research-spotlights/new-global-river-map-is-the-first-to-include-river-bifurcations-and-canals)).

Çare: Tarihsel Sulama Verisi (HID; [Siebert vd. 2015](https://hess.copernicus.org/articles/19/1521/2015/), 5′, 1900-2005;
1900'de 63 milyon ha). 1900 katmanı 1600'den geniş ama modern sulamadan çok daha yakın; "sulanabilir" maskesini nehir
koridoruna ek olarak oradan almak. *Yalnız gerçek Dünya.*

### 6. Ekin coğrafyası 1600'e göre değil

Amerika dışında en uygun ekinin %29'u Yeni Dünya ekini (mısır, patates, tatlı patates, manyok); Amerika'da %53'ü Eski Dünya ekini.
1600 civarında manyok Afrika'ya 16. yüzyılda yeni gelmişti, mısır Afrika'da 17. yüzyılda yayıldı, patates Avrupa'da 1530'lardan
beri vardı ama asıl etkisi 1700-1900 arası ([Britannica](https://www.britannica.com/event/Columbian-exchange)). Model
"16-17. yüzyıl teknolojisi" diyor, ekinlerin o dönemdeki yayılışını değil. Seçenek: kıtaya göre ekin listesi (1600 civarı) ya da
böyle bırakmak. Sahibinin kararı. *Dünyam'da anlamsız (kurgu).*

### 7. Serin uçta cömertlik (boreal)

Puanı ≥ 60 olup tarım yapılmayan alanların %70'inde GAEZ düşük girdi de ≥ 40: farkın çoğu arazi kullanımı (orman, nüfus), model
hatası değil. Ama Dfc'de böyle hücrelerde bizim ortalama 68, GAEZ 39; Dfc'de bizim ≥ 50, GAEZ < 20 bulduğumuz hücreler 62°K'de,
Temmuz 14 °C, en uygun bakla ve bezelye ya da buğday (ısı 0,91). Kanada Kalkanı'nda buğday 67, Moskova'da yulaf 41 (fark yalnız
SoilGrids toprağı). GAEZ serin uçta büyüme mevsimi sıcaklık toplamı (TS) ve LGPt5 eşikleriyle sınırlar; bizim dönem ortalaması
sınırı daha gevşek. Çare: ısı etkenine dönem sıcaklık toplamı alt sınırı (ekin başına, GAEZ). *Dünyam'da da aynı.*

### 8. Çok yıllıklar ve tropik ekinler düşük ölçekli

Muz ve şeker kamışında yer doğru (GAEZ ile Spearman 0,81 ve 0,85) ama düzey düşük: ≥ 40 alan bizde %1,3, GAEZ'de %8-11. Etkenler:
toprak (madde 2), ısı 0,73-0,83, su 0,62-0,79. Pamuğun baskın olduğu hücrelerde pamuk hiç ilk üçte değil (GAEZ ≥ 50, bizim < 30
olan yerlerde ıslaklık 0,58, toprak 0,40); yamın baskın olduğu hücrelerde yam ilk üçte %7.
*Dünyam'da da aynı.*

### 9. Ölçek ve veri

- 4,9 km'lik piksel dar vadi, teras ve kıyı şeridini kaçırıyor (Nil vadisi için kurak koridor kuralı eklendi; başka yerde yok).
- SoilGrids "en olası sınıf" karışık pikselde tek tür veriyor; WRB sınıf haritasının sınıf düzeyinde doğruluğu yayımlanmış değil
  (SoilGrids 2.0 makalesi sayısal özellikler için; [Poggio vd. 2021](https://soil.copernicus.org/articles/7/217/2021/)).
  Kanada Kalkanı ile Moskova arasındaki 26 puanlık fark yalnız bu sınıftan.
- Kartta gösterilen toprak dokunulan z4 pikseli, hesap z3 çoğunluğu.

## Öncelik önerisi

| sıra | iş | beklenen etki | zahmet |
|-|-|-|-|
| 1 | sıralama verimle (madde 1) | ekin kimliği; mısır, çeltik, manyok | orta: GAEZ düşük girdi verimleri ve kalori tablosu |
| 2 | ekine göre toprak toleransı (madde 2) | tropik kökler, darı, Bereketli Hilal | orta |
| 3 | gece sıcaklığı sınırı (madde 3) | tropik patates, serin mevsim ekinleri | küçük |
| 4 | ova çeltiğine akış suyu (madde 4a) | muson Asya'sı | orta |
| 5 | HID sulama maskesi (madde 5) | Mısır, Mezopotamya, İndus, Orta Asya | küçük (yalnız gerçek Dünya) |
| 6 | serin uçta sıcaklık toplamı (madde 7) | boreal | küçük |
| 7 | 1600 ekin coğrafyası (madde 6) | Amerika ve Eski Dünya | sahibinin kararı |

1-4 ve 6 Dünyam'ı da değiştirir; her biri Dünyam haritasında ayrıca gösterilmeli.

## Düzeltmeler (6 Aralık; sahibi: "Tamam düzeltmeleri yap")

Yapılanlar (`uretim/tarim/ekin.py`, `uretim/tarim/ekinler.py`, `gercek/uret/tarim_ekin.py`; Dünyam ve gerçek Dünya yeniden üretildi):

1. **Sıralama (madde 1).** Puan artık ekinin kendi uygunluğu (ürün ağırlığı kalktı); "en uygun ekin" = en büyük
   uygunluk × değer × yılda hasat. Yılda hasat: aynı ekinin yıl içinde örtüşmeyen ikinci döngüsü ilkinin %80'i sayılır,
   hücrenin çoklu ekim sınırını (GAEZ Tablo 3-6, 3-7) aşamaz.
   *Denenip elenen:* kalori verimi (GAEZ v4 düşük girdi ulaşılabilir verimi `yxLr` × kalori; `ekinler.VERIM` bilgi olarak
   duruyor). Gözlenen baskın ekini birinci bulma %12'ye düştü: kök ekinler ve mısır her yerde öne geçti (Ukrayna'da tatlı
   patates). Hektar başına kalori çiftçinin tek ölçütü değil.
   *Seçilen:* ekin grubu değeri gözlenen tercihten. Koşullu logit, P(grup) ∝ (uygunluk × hasat)^β × değer, 2010 hasat
   alanında 15 grubun baskın olduğu hücrelerde (hasat ≥ hücrenin %10'u). 20°'lik bloklar dama tahtasıyla iki yarı, her
   yarıda ayrı kestirilip öbüründe sınandı: dışarıdaki yarıda birinci %40 ve %48; değerler iki yarıda yakın. Tam logit
   değerleri dağılımı büyük üç ekine yığıyordu (2010'un modern tercihi), karekökü seçildi:

   | değer takımı | birinci | ilk üç | pay sapması |
   |-|-|-|-|
   | eski ürün ağırlıkları | %22 | %46 | 0,40 |
   | kalori verimi | %12 | | |
   | tam logit | %45 | %74 | 0,24 |
   | **logit karekökü (seçilen)** | **%44** | **%68** | **0,15** |

   Değerler (buğday 1): mısır 1,22, çeltik 1,72, yam 0,89, muz 0,83, sorgum 0,79, darı 0,77, zeytin-üzüm-hurma 0,76,
   manyok 0,71, arpa 0,66, pamuk-keten 0,65, baklagiller 0,63, çavdar-yulaf 0,62, patates-tatlı patates 0,54. Şeker kamışı
   veride ~1 çıktı (modern plantasyon), 16-17. yüzyıl geçim tarımı varsayımıyla lif ekinlerinin değeri verildi.
   Bilinen sapma: 2010 modern tercihtir. Arpa ve çavdar 1600'e göre geride, mısır Eski Dünya'da ileride. "Sınıf dengeli"
   kestirim (her grup eşit ağırlık) de denendi: dengeli isabet yalnız 0,17'ye çıktı, mısır haritadan silindi; elendi.
   Gruplar içinde (patates ve tatlı patates, üç baklagil, çavdar ve yulaf) gözlem ayrım yapamadığından değer aynı.
2. **Ekine göre toprak (madde 2).** Besin terimi ekin toleransıyla düzelir: toprağın asit, kum, kireç derecesi
   (`TOPRAK_OZ`, gerçek Dünya'da `OZ_AD`) × ekinin toleransı (`ekinler.TOL`; manyok asitte 0,9, darı kumda 0,9, arpa
   kireçte 0,9...) × 0,8 kadar kayıp geri alınır; kireçli toprakta alkali pH cezası toleransla azalır. Çeltikte su altındaki
   toprağın pH'ı nötre %70 yaklaşır (Ponnamperuma 1972).
3. **Gece sıcaklığı (madde 3).** Patateste döngünün gece ortalaması 18'den 24 °C'ye uygunluğu 1'den 0'a indirir.
4. **Çeltik (madde 4).** Eğim eşiği tahılla aynı (teras); sızma kaybı 4 mm/gün (FAO sulama kılavuzu varsayılanı 2-8);
   set içi birikim 150 mm; 10 °C tabanlı 1500 derece-gün.
5. **Sulama (madde 5, yalnız gerçek Dünya).** HID 1900 (Siebert vd. 2015; Zenodo 6886564 `G_AEI_1900`): sulamaya donatılmış
   alan payı %2'den %20'ye çıkan hücre tam sulanabilir; `gercek/uret/sulama1900.png` (151 KB). Nil Deltası sulamalı 0 → 70.
6. **Serin uç (madde 7).** Sıcak mevsimin derece-günü: buğday 1175, arpa 850, yulaf 960 (taban 5 °C; Prairie çalışması),
   çavdar, bezelye, keten, patates 1000-1100 (vr); mısır 1100, sorgum ve tatlı patates 1200, pamuk 1600 (taban 10, vr).

Yapılmayan: madde 6 (1600 ekin coğrafyası) sahibinin kararı; teraslar ayrı bir veri olarak yok (eşik gevşetildi).

**Sonuç (gerçek Dünya, z3, kara, alan ağırlıklı):**

| ölçüt | önce | sonra |
|-|-|-|
| harita (sulamalı) en uygun ekin = gözlenen baskın grup (2010) | %23 | %45 |
| örneklemde gözlenen baskın grup ilk üçte | %49 | %68 |
| yağmurla puan vs GAEZ düşük girdi en iyi, Spearman | 0,79 | 0,75 |
| sulamalı puan vs gözlenen tarım alanı, Pearson | 0,46 | 0,43 |
| gözlenen tarımın modelin en elverişli %20 alanındaki payı | %59 | %55 |
| 33 tarihsel nokta (`dunya_sina.py`) | 31 | 31 |

Ekin kimliği iki katına çıktı; toplam elverişlilikte küçük bir gerileme var (gözlenen tarım alanıyla Pearson 0,46 → 0,43).
Tutmayan iki nokta Wuhan (yağmurla; gerçekte sulanıyor) ve Titikaka (yayla patatesi yok). Kongo'da manyok uygunlukta en
yüksek (64) ama mısır (21, yılda iki hasatla) sırada az farkla önde.
