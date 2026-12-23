# Nehir ve göl sistemi baştan: araştırma, teşhis, plan

10 Aralık 2026. Sahibi: "Nehir ve göl sistemini sıfırdan yapalım. Özellikle görsel kısım hâlâ çok sıkıntılı."
Bu belge `KATMAN_TASARIMI.md`'deki gibi önce teşhis ve araştırma, sonra ilkeler ve aşamalı plan. Kararlar sahibinin;
görselle sorulur.

## 1. Şimdiki sistem

| parça | nereden | ızgara |
|---|---|---|
| su dengesi, göllerin yeri ve alanı | `akim.py`, `gol.py` (`uret_su.py`) | kaba, ~0,088° (~10 km) |
| nehir çizgileri, debi, kademe | `ince_ag.py`: ince yükseklikte D8, çizgi Gauss σ 1,2 hücre ile düzlenir, sonra RDP sadeleştirmesi | ince, ~0,033° (~3,7 km) |
| göl kıyısı | `ince_ag.gol_ince`: kaba gölden ince arazide su basmayla | ince |
| deniz kıyısı | sahibin 16k haritasından işaretli uzaklık (`doku.png` R, `uretim/iklim/kiyi.py`; 23 Aralık'a kadar tuvalin kara maskesi) | ince, ~3 km |
| delta | türü kaba ağdan, kolları `ince_ag.deltalar_cizgiden` (10 Aralık) | ikisi |
| taşkın ovası, alüvyon (kaya yüzeyi, görünüm) | `kaya_taslak.py` `alv`: kaba ağdan, 2 kat büyütülür | kaba |
| sulak alan (hayvan, görünüm portresi) | çizilen nehirlerden + kaba eğim | ikisi |
| çizim | Canvas2D, haritanın üstünde ayrı katman; kademe başına sabit kalınlık; göl düz dolgu; kaydırırken CSS ile taşınır | ekran |
| genelleme | "Ana kollar" (yalnız 1. kademe) ya da "Bütün kollar" (dört kademe) düğmesi; göl eşiği ölçekle | |

## 2. Teşhis (ölçülen)

1. **Çizgi vadiyi izlemiyor.** Çizgi noktalarının yalnız %57'si iki yanındaki 2-3 hücreden (7-11 km) alçak; geri kalanı
   yamaçta. Neden: D8 yolu Gauss ile düzlenip RDP ile sadeleşiyor, Catmull-Rom ile çiziliyor; üç adım da çizgiyi
   vadiden kaydırıyor. Yakında kabartmadaki vadi ile çizgi ayrı yerde görünüyor.
2. **Seyrek noktalar.** Noktalar arası medyan 6,9 km, %90'ı 15,7 km'ye kadar, en uzunu 73 km. Yakında nehir uzun düz
   parçalardan oluşuyor.
3. **Dört ayrı geometri.** Nehir ince ağdan, kıyı tuvalden, taşkın ovası ve alüvyon kaba ağdan, göl ikisinin
   karışımından geliyor. Yakında nehir ile çevresindeki ova ve sulak alan şeritleri birbirinden kayıyor, nehir şeridin
   dışına çıkıyor (10 Aralık ekran görüntüleri). Göl kıyısındaki boşluk ve kahverengi kenar aynı kökten (10 Aralık'ta
   yamandı).
4. **Kalınlık debiyi göstermiyor.** Kademe başına sabit çizgi: 50 m³/s ile 2.000 m³/s aynı kademede aynı kalınlıkta;
   kademe sınırında kalınlık sıçrıyor. Kaynakta incelip ağızda kalınlaşma yok.
5. **Çizim haritadan ayrı.** Nehir Canvas2D'de, kara ve kıyı WebGL'de: kıyı bir doku pikseli boyunca yumuşarken nehir
   keskin; kaydırırken nehir CSS ile taşınıp bitince yeniden çiziliyor; "Bütün kollar"da çizim yavaş (bulut
   tarayıcısında ekran görüntüsü zaman aşımına düştü).
6. **Genelleme ikili.** Ya yalnız en büyük 46 kol ya da 1.735 kolun hepsi; ölçeğe göre ara yok.
7. **Delta kıyıda çıkıntı yapmıyor.** Kıyı çizgisi sahibin arazisi; deltanın kolları düz kıyıya karadan ulaşmak
   zorunda (10 Aralık, küçük yelpaze seçildi).

## 3. Araştırma

- **Kalınlık debiden.** Esri'nin "stream tapering" yazısı akış yönünü ve gerçekçiliği aşağı doğru kalınlaşan çizgiyle
  verir; kalınlık ortalama yıllık akış özniteliğinden (NHDPlus) gelir. Aynı kaynak, çizgi boyunca düzgün incelmenin
  (orta noktanın tam yarı kalınlıkta olması) nehirde yanlış olduğunu, kalınlığın yerel debiden gelmesi gerektiğini
  söyler. Kol sırası (Strahler) debinin kaba bir vekilidir, ölçeğe duyarlıdır (USGS). Natural Earth'ün nehir verisi
  (Kelso ve Patterson 2012) ölçek sırası ve incelen çizim için kalınlık özniteliği taşır.
- **Yatak eni ve debi.** Hidrolik geometri (Leopold ve Maddock 1953): akış aşağı yatak eni w = a·Q^b, b ≈ 0,5.
  Çizimde kalınlık √Q ile orantılı alınırsa doğadaki oranı izler; ekranda alt ve üst sınırla.
- **Göller.** HydroLAKES (Messager vd. 2016): göl sayısı her küçük logaritmik alan sınıfında ~10 kat artar; en büyük 10
  göl göl suyunun ~%85'i. Haritada az sayıda büyük göl baskın, küçükler ölçekle açılmalı.
- **Vadi ve yatak tutarlılığı.** Hidrolojide "stream burning" (yatağı yükseklik modelinde oymak; MERIT Hydro, Yamazaki
  vd. 2019) çizgi ile arazinin aynı yerde olmasını sağlar. Prosedürel arazi çalışmaları (Génevaux vd. 2013) ağı ve
  araziyi birlikte kurar.
- **Delta biçimi.** Galloway (1975): nehir baskın deltalar çok kollu ve çıkıntılı (Mississippi), dalga baskınlar düz kıyılı
  ve ~1 kollu (São Francisco), gelgit baskınlar huni biçimli.
- **Çizim tekniği.** WebGL'de yerleşik çizgi kalınlığı pratikte 1 piksel; kalın ve değişken kalınlıklı çizgi üçgen
  şeridi olarak kurulur, kenar yumuşatma kabuk içinde yapılır (Cesium, Kitware GeoJS, MeshLine).

Kaynaklar: [Esri, stream tapering](https://www.esri.com/arcgis-blog/products/product/mapping/stream-tapering-adds-realism-to-your-map),
[Esri, proportional symbols](https://www.esri.com/arcgis-blog/products/product/mapping/symbolizing-rivers-and-streams-with-proportional-symbols),
[USGS, cartographic representation](https://www.usgs.gov/centers/cegis/science/cartographic-representation),
[Natural Earth rivers](https://www.naturalearthdata.com/?p=1578),
[Leopold ve Maddock 1953](https://pubs.usgs.gov/publication/pp252),
[HydroLAKES](https://www.hydrosheds.org/hydrolakes),
[DEM conditioning (MERIT Hydro yöntemi)](https://hydro-topo-features.readthedocs.io/en/latest/usage/dem_conditioning.html),
[Génevaux vd. 2013](https://www.cs.purdue.edu/homes/bbenes/papers/Genevaux13ToG.pdf),
[Delta sınıflaması](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_(Bosboom_and_Stive)/02%3A_Large-scale_geographical_variation_of_coasts/2.07%3A_Process-based_classification/2.7.3%3A_Classification_of_deltas),
[Cesium, WebGL polyline](https://cesium.com/blog/2013/04/22/robust-polyline-rendering-with-webgl/).

## 4. İlkeler

1. **Tek geometri.** Nehir çizgisi, göl kıyısı ve deniz kıyısı tek ince kaynaktan; taşkın ovası, alüvyon, sulak alan ve
   delta alanı bu çizgilerden türetilir, kaba ağdan değil.
2. **Çizgi vadide.** Düzleme ve sadeleştirme çizgiyi D8 yolundan en çok yarım hücre uzaklaştırabilir; noktalar en çok bir
   hücre (~3,7 km) aralıklı.
3. **Kalınlık yerel debiden** (√Q), çizgi boyunca sürekli; ekranda en ince ve en kalın sınırla.
4. **Ölçeğe göre kendiliğinden genelleme**: ölçek arttıkça debi eşiği iner (Natural Earth ölçek sırası gibi).
5. **Su haritanın içinde çizilir**: aynı dönüşüm, aynı kıyı yumuşaması, kaydırırken kopma yok.
6. **Bölgeye özel kural yok**; kurallar mümkünse gerçek Dünya'da (`gercek/`) sınanır.

## 5. Aşamalı plan

1. **Yatak ve çizgi** (`ince_ag.py`): vadiyi izleyen, sık noktalı çizgi; ağız kıyıda; gerekirse yatak kabartmaya hafifçe
   oyulur (kabartma görseli, girdi değil). Ölçüt: vadi tabanı payı %57 → %90 üstü, nokta aralığı ≤ 3,7 km.
2. **Tutarlılık**: kaya alüvyonu, taşkın ovası, sulak alan, görünüm nehir ovası ve delta alanı aynı çizgilerden; kaya,
   bitki, toprak, tarım, hayvan, görünüm yeniden.
3. **Çizim** (`uygulama/app.js`): WebGL'de üçgen şeridi, debiyle kalınlık, ölçekle genelleme; göller ve kıyı aynı
   yumuşamayla. Telefonda hız ölçülür.
4. **Göller**: kıyı ince arazinin eş yükselti çizgisi (bugünkü gibi), çizimde deniz rengiyle uyumlu; küçük göller ölçekle.
5. **Ağız ve delta**: ağız kıyıya oturur; delta küçük yelpaze (seçildi) yeni çizgiyle yeniden.
6. **Gerçek Dünya atlası**: aynı çizim gerçek veriyle (Natural Earth ya da HydroRIVERS), karşılaştırma için. YAPILDI (11 Aralık): HydroRIVERS, Dünyam'ın kol ve kademe kuralları, debiyle kalınlık (`gercek/README.md` "Nehirler debiyle"); Gerçek Dünya atlası Canvas 2D ile çizer, WebGL değil.

## 6. Sahibinin kararları

10 Aralık: kapsam "Çizgi verisi ve çizim"; kalınlık "Debiyle, sürekli"; genelleme "Düğme kalsın" (Ana kollar / Bütün
kollar seçimi kalır); yatak "Evet, hafifçe" (kabartma görseline oyulur, girdi değişmez).

## 7. Uygulama günlüğü

**1-3. aşama (10 Aralık).**
- Çizgi (`ince_ag.yatakta`): D8 yolu σ 1,2 hücreyle düzlenir, her nokta kendi hücresinden en çok yarım hücre ayrılır;
  RDP yalnız neredeyse doğrusal noktaları atar (0,06 hücre). Noktalar arası medyan 6,9 → 3,8 km, %90'ı 15,7 → 9,0 km.
  Vadi tabanı payı (1 km örnekle, 10 m toleransla) %68 → %69: D8 hücrelerinin kendisi %85'te; ızgaranın (~3,7 km) verdiği
  sınır bu. Yakında görülen ince oluklar büyük ölçüde "arazi ayrıntısı" süzgecinin ürettiği görüntü, veri değil.
- Alüvyon (`kaya_taslak.alv_ince`): çizilen nehirden doğrudan ince ızgarada (önce kaba ızgarada çizilip büyütülüyordu);
  koridor çizginin üstünde ortalanır. Alüvyon %14,3 → %15,1, Fluvisol %5,3 → %6,3, Geniş nehir ovası %2,7 → %3,1; öteki
  paylar 0,3 puandan az; Tuzak Çanağı bozkır %43,4 ve %39,2 (aynı).
- Yatak oyması (`uretim/su/su_doku.py` → `data/su_doku.png` R kanalı; ilk adı yatak.py): uygulama kabartma gölgesine derinliğin eğiminden vadi ekler.
  İlk ayar sahibine göre "çok derin ve kalın"; derinlik 0,2 + 0,15 log10(Q/50), yarı genişlik 0,8 + 0,5 log10(Q/50)
  piksel, gölge katsayısı 0,3.
- Çizim: nehirler WebGL'de üçgen şeridi, kalınlık her noktada √Q'dan (yarı kalınlık 0,2-1,25 css px × yakınlık
  katsayısı), ince kollar saydamlaşarak incelir; göller Canvas'ta, nehirlerin üstünde. Ana kollar / Bütün kollar
  düğmesi kaldı (sahibi: "Düğme kalsın").

**4. aşama, göller (10 Aralık).** Göller haritanın içinde (WebGL) çizilir: `uretim/su/su_doku.py` göl çokgenlerini harita
ızgarasında işaretli uzaklık alanına çevirir (4 kat ince ızgarada ölçülür), `data/su_doku.png` G kanalı; B kanalı gölün
derinliği ya da tuz gölü. Kenar her yakınlıkta keskin; renk denizle aynı derinlik ölçeğinden, kıyıdan ~3 doku pikseli
içeri derinleşir; kıyı köpüğü denizdeki gibi. Tuz gölü su renginde, hafif yeşil turkuaz (ilk denemede tuz düzlüğü
rengi 168 m derin bir tuz gölünde sis gibi duruyordu). Yatak oyması aynı görselin R kanalına taşındı (`yatak.py` →
`su_doku.py`): telefonlarda doku birimi kalmadı (16 birimin hepsi dolu). Canvas'taki göl dolgusu yalnız WebGL
yoksa çizilir.

**5. aşama, ağız ve delta (10 Aralık).** Nehir çizimi haritanın kara maskesi (`doku.png` R) ve göl kıyısıyla (`su_doku.png`
G) parça gölgelendiricisinde kırpılır: veride son nokta ilk su hücresinde olduğu için çizgi tam çizilen kıyıda biter,
denize taşmaz, kıyıdan önce kalmaz. Gölden çıkan kolun başına gölün ona akan hücresi eklenir (`ince_ag.nehirler`,
`gol_cikis`; 49 kol): çizgi göl kıyısından başlar. Deltalar yeni çizgilerle yeniden kuruldu (`deltalar_cizgiden`, küçük
yelpaze, sahibinin seçimi); delta listesi ve göller değişmedi. Aşağı katmanlar yeniden koşulmadı: değişen yalnız 49
kolun göl içindeki ilk parçası, yaşam katmanları göl hücresini dışarıda bırakıyor.

Düzeltme (10 Aralık, sahibi ekran görüntüsüyle: "Sorun var. Buna benzer başka yerlerde var mı ona da bak"): iki delta
yanlış nehre bağlanmıştı (büyük nehrin ağzı kaba ağza 40 km'den uzak kalınca 487 ve 222 m³/s'lik derelere 27.804 ve
9.054 m³/s'lik delta kolları; kalınlık delta debisinden geldiği için kısa, kalın, kopuk bir parça görünüyordu). Ana kol
artık delta debisinin en az %30'unu taşıyan, 80 km içindeki en büyük nehir; kolun debisi çataldaki debinin kol sayısına
bölümü (`su.json` `qk`). Bütün deltalarda tarandı: uyumsuz delta kalmadı; 30 km'den kısa, 1.000 m³/s'den büyük tek başına
nehir parçası yok. Ana kolu bulunamayan delta listede kolsuz kalır (kart); 165 deltanın 29'u kollu. Görünüm'ün Delta
türü %0,20.
