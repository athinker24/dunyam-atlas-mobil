# Sınıflı katmanların tasarımı: araştırma (9 Aralık)

Sahibi, telefon görüntüleri ve iki sadeleştirme turundan sonra: "Bu katmanları Tamâmen sıfırdan yapalım. Tamamen. En
baştan. Hiç biri güzel gözükmüyor. Okunabilir de değil bence. Önce araştırma yap. Detaylı şekilde. Aynı Arayüzü sıfırdan
yaptığımızda olduğu gibi." Arayüz yenilemesinde olduğu gibi bu belge yalnız araştırma ve plan önerisidir; kod yok.
Plan sahibinin onayından sonra aşama aşama uygulanır, her aşamada seçenekler görselle sunulur.

Kapsam: haritada sınıflarla boyanan altı katman: **Görünüm, Kaya (ana ve yüzey), Bitki (biyom ve örtü yapısı), Toprak,
Tarım (en uygun ekin), Hayvan (topluluk ve zenginlik).** Köppen, sıcaklık, yağış, kar, levhalar ve su kapsam dışı
(Köppen paleti sahibinin kararı).

## 1. Bugünkü durumun teşhisi

Ölçümler `data/*.png` üzerinden (9 Aralık, renk tonu 2 ile). "Uzak ölçekte parça": haritanın kıtaya sığdırıldığı
görünümdeki çözünürlükte (ince ızgaranın altıda biri, telefonda ~1 piksel) birbirinden kopuk renkli lekelerin sayısı.

| katman | sınıf (pay ≥ %0,5) | uzak ölçekte parça | sınır pikseli | komşu sınırlarda ΔE < 12 |
|---|---|---|---|---|
| Görünüm | 67 (51) | 7.089 | %5,8 | %22 |
| Kaya, yüzey | 44 (18) | 8.267 | %7,7 | %0 |
| Kaya, ana | 30 (13) | 5.064 | %5,7 | %0 |
| Toprak | 21 (20) | 7.980 | %7,8 | %11 |
| Tarım, ekin | 22 (15) | 5.633 | %6,6 | %0 |
| Bitki, biyom | 17 (16) | 2.930 | %3,7 | %1 |
| Hayvan, topluluk | 11 (11) | 2.923 | %3,6 | %0 |
| Bitki, örtü yapısı | 7 (7) | 2.201 | %3,2 | %0 |
| Hayvan, zenginlik | 6 (6) | 1.228 | %1,8 | %0 |

Bu sayılardan ve kodun okunmasından çıkan sorunlar:

1. **Sınıf sayısı okunabilirlik sınırının çok üstünde.** Aşağıdaki kaynaklar bir haritada ayırt edilebilir nitel renk için
   ~7 (rahat) ile 12 (tavan) arasını verir. Görünüm 51, toprak 20, kaya yüzeyi 18, biyom 16, ekin 15. Bu, iki
   sadeleştirme turunun (renk ve yumuşatma) çözemediği şeydir: renk ne olursa olsun 20 sınıf 20 renk ister.
2. **Parçalılık.** Uzak ölçekte 3.000-8.000 ayrı leke. Model piksel piksel sınıflandırıyor; her eşik geçişi bir sınır
   çiziyor. Görünüm ve toprakta komşu sınırların %22 ve %11'i birbirine çok yakın iki renk arasında: göz bunları "aynı
   şeyin kirli hâli" diye okur (fotoğraflardaki "elle kabaca boyanmış" görüntünün bir nedeni).
3. **Görsel hiyerarşi ters.** Örnek: tarımda "Ekilmez" (anlamı: burada bir şey yok) haritanın en koyu rengi (78, 70, 64),
   yani en çok göze batan sınıf. Kaynaklar (Dent) boş ya da arka plan anlamındaki sınıfın en sakin tonda olmasını ister.
4. **Kabartma dağlarda rengi bozuyor.** Uygulama katman rengini kabartmayla `renk × 2 × (gölge/2 + 0,5)` biçiminde çarpıyor
   (`uygulama/app.js`, katman çizimi): aydınlık yamaçta renk iki katına kadar çıkıp beyaza ve sarıya kaçıyor, gölgede
   siyaha iniyor. Düzlükte kabartma değeri nötr (128; karanın yarısında 113-144 arası), yani etki dağlarda yoğun.
   Kabartma 16k haritadan, uzak ölçekte de tam ayrıntıyla. Patterson ve Kelso'nun iki uyarısına ters düşüyor (aşağıda
   §3.4): kabartma uzakta genelleştirilmeli, gölge ve ışık rengin tonunu korumalı.
5. **Katmanlar arası ortak dil yok.** Her üreticinin renkleri ayrı ayrı, farklı zamanlarda seçildi (biyom, toprak,
   kaya, ekin, topluluk). Aynı orman bitki katmanında bir yeşil, görünümde başka, hayvanda üçüncü bir yeşil.
6. **Haritanın sorusu belirsiz.** Görünüm 70 türle "her şeyi" söylemeye çalışıyor; tarım 22 ekinden "en uygunu"
   gösteriyor ama yaygın tek bir ekin (buğday %34) haritanın çoğunu tek renge boyuyor, geri kalanı küçük lekeler.

## 2. Araştırma soruları

1. Bir haritada kaç nitel sınıf okunur; fazlası nasıl gösterilir?
2. "Bir yerin nasıl göründüğü" haritası (Görünüm) profesyonel atlaslarda nasıl yapılır?
3. Sınıf rengiyle kabartma nasıl birleştirilir ki renk çamurlaşmasın?
4. Kaya, toprak, bitki, tarım, hayvan haritalarının yerleşik renk ve sınıf gelenekleri neler?
5. Yakınlaştırılabilir haritada sınıflar ve ayrıntı ölçekle nasıl değişir?
6. Lejant nasıl olmalı?

## 3. Bulgular

### 3.1 Kaç sınıf

- ColorBrewer'ın nitel paletleri 12 renkte durur; Brewer paletleri özellikle büyük alanların yan yana boyandığı haritalar
  için tasarlandı (ColorBrewer). NASA'nın renk kılavuzu: gösterilebilecek kategori "yaklaşık 12, pratikte muhtemelen daha
  az", eşzamanlı karşıtlık gibi algı sınırları yüzünden (NASA Earth Observatory, "Subtleties of Color"). AB veri
  görselleştirme kılavuzu nitel renk için 7'yi iyi bir üst sınır sayar.
- 22 renklik en bilinen "en yüksek karşıtlık" listesi (Kelly 1965) bile ayrımı ancak sıralı seçimle sağlar ve
  eleştirileri var: turuncular fazla, morlar seçilmiyor (Polychrome ve pals belgeleri).
- Patterson ve Kelso (2004), ABD'nin 21 sınıflı arazi örtüsü verisini doğal renk haritası için **15'e indirdi**:
  birleştirme ("ekim alanı" = sıra ekinleri + küçük taneliler + nadas: "küçük ölçekli haritada coğrafi anlayışımıza
  katkı yapmaz"), yeniden sınıflama ve gerektiğinde **anlamlı yeni sınıf** (alpin: orman sınırının üstü; sıcak çöl
  çalılığı). 15 renk sorun olmadı, çünkü fazladan renkler birbirine çok yakın kategorilerdi; ayırt edilmeleri
  beklenmedi: "yer yer birbirine karışırlarsa, kartografik sanatın ödenecek küçük bedeli".

**Sonuç:** Uzak ölçekte okunması beklenen sınıf sayısı 7-12. Bundan fazlası ya birbirine bilerek yakın renklerle
(okuyucudan ayırt etmesi beklenmeyen alt türler) ya da yakın ölçekte gösterilmeli. 9 Aralık'taki ilk sadeleştirme
(aileler) bu yüzden doğru yöndeydi ama kötü kuruldu: aileler model sınıflarından mekanik toplandı (tarımda bütün tahıllar
tek sarı oldu ve harita boşaldı), renkleri soluktu. Sahibinin "Bütün türler" seçimi o kötü aile tasarımına karşıydı;
araştırma 51 türün uzakta okunamayacağını söylüyor. Bu çelişkiyi sahibine açıkça soruyorum (§6).

### 3.2 Görsel hiyerarşi

Dent (1972, "Visual organization and thematic map design"; ders kitabı Dent, Torguson, Hodler 2009): harita katmanları
görsel önemlerine göre sıralanır; tema en üstte, taban bilgisi en alttadır. Esri'nin özetlediği kural: taban "düşük
karşıtlıkta" tutulur ki tema öne çıksın. Patterson ve Kelso aynı şeyi sınıflar içinde söyler: "Bütün kategoriler doğal
renk haritasında eşit güç hak etmez"; ağaçlar en göze çarpan bitki olduğu için orman yeşili otlak ve çalıdan daha güçlü,
insanın yaşadığı yerler de vurgulu; "vurgulanan renkler ölçeğin iki ucunda, sakin arka plan renkleri arada."

**Sonuç:** Her katmanda sınıflar önem sırasına konur. "Yok", "elverişsiz", "çıplak" gibi boşluk anlamındaki sınıflar en
sakin, açık ton olur; katmanın anlatmak istediği sınıflar doygun.

### 3.3 Doğal renkli harita (Görünüm için)

**Hal Shelton** (USGS, 1950-60'lar, Jeppesen doğal renk serisi; Patterson ve Kelso 2004'te anlatılır):
- Renkler insan algısına göre: yeşil orman, bej çöl, beyaz buz ve kar. Doğal renkler yanlış okunmaya daha az açıktır;
  klasik yükseklik renkleri (alçak yeşil) kurak havzaları yeşile, ormanlı dağları kırmızıya boyayıp okuru yanıltır.
- On renkli standart palet; düz renk geniş bantlar halinde birbirine karışacak biçimde boyanır, bitki örtüsü doğada
  keskin değişmediği için **sınırlar yumuşak**. Seyrek ağaç ve çalılık (Colorado Platosu ardıç ormanı) ayrı renk değil,
  zemine serpilmiş küçük yeşil noktalarla. Volkanik kayalar pürüzlü koyu tonla.
- Kabartma, renkli zemin bittikten sonra her rengin kendi açık ve koyu tonlarıyla boyanır.

**Patterson ve Kelso 2004** ("Hal Shelton Revisited", Cartographic Perspectives 47), dijital yöntem:
- Uydu görüntüsü harita değildir: "Yoğun, ayrıntılı, renkli ve karşıtlıklı" olduğu için her şeyi bastırır. Sınıflı
  arazi örtüsü verisi ise "uydu görüntüsünün tonal anarşisine düzen getirir".
- Sınıftan palete: 21 → 15 sınıf (§3.1). Renk seçimi "inceliklerle ilgili bir alıştırma": USGS sınıfları ayırt etmek
  için parlak renk verir, doğal renk paleti ise "birbirini tamamlayan" ve doğaya en yakın renkleri; tek istisna insan
  yapısı alanlar ("doğal olmayan bilgi için doğal olmayan renk", soluk mor). Amaç: "yumuşak, izlenimci bir arazi örtüsü
  portresi".
- **Görünmez renk grupları:** palet, okura gösterilmeyen üst gruplara ayrılır (doğal ve insan; su grubu: ağaçlı sulak
  alan, otlu sulak alan, açık su, hepsinde değişen miktarda mavi). Ortak renk bileşeni sınıflar arası ilişkiyi sezdirir
  ve "daha uyumlu renkler" verir.
- Genelleştirme: son adımda 0,5 piksel Gauss bulanıklığı "sert, kumlu görünümü yumuşatır" (açık su hariç); dağınık
  piksel ve küçük lekeler için Photoshop medyan süzgeci.
- Sürekli veriyle ikinci yol: MODIS VCF ağaç, ot ve çıplak toprak yüzdelerinin her biri bir renge karşılık gelir ve
  pikselin rengi bu yüzdelerin karışımıdır (Doğu Afrika savanı %38 orman, %62 ot; Sahra %100 çıplak). Bu "kategorik
  arazi örtüsü verisine göre doğayı daha iyi temsil eder": savandan ormana geçiş kendiliğinden yumuşak.

**Natural Earth II** (Patterson, naturalearthdata.com): "dünya ortamını az insan etkisiyle, idealize biçimde" gösterir;
parçalı arazi örtüsünü genelleştirilmiş çevre kuşaklarına çevirir, "arazi örtüsü desenlerinin karşıtlığını ve
gürültüsünü yumuşakça karışan doğal renklerle değiştirir". Esin kaynağı National Geographic'in fizik haritaları;
oradaki elle boyanmış haritalar Küchler'in potansiyel bitki örtüsü haritalarını izliyordu. Dünyam'ın bitki katmanı da
potansiyel bitki örtüsüdür: bu gelenek doğrudan uygulanabilir.

**Çapraz karışımlı yükselti renkleri** (Patterson ve Jenny 2011, Cartographic Perspectives 69): alçak yerler her bölgede
yeşil değil, o bölgenin ortamına uygun renktir (iç Avustralya tozlu kahve, Batı Sibirya tayga yeşili, Amazon orman
yeşili, Grönland buzlu mavi gri) ve renkler hem yatayda bölgeden bölgeye hem dikeyde alçaktan yükseğe karışır. Yükselti
rengini iklim ya da bitki sanan okurun yanılgısını azaltmak için geliştirildi.

**Sonuç (Görünüm için):** Görünüm bir sınıf haritası olarak değil, Shelton ve Natural Earth II gibi **doğal renk
portresi** olarak yapılırsa 70 tür sorunu ortadan kalkar: renk birkaç sürekli büyüklükten (ağaç örtüsü, ot, çıplak
zemin, kar ve buz, kuraklık, kaya rengi, su) karıştırılır, sınırlar kendiliğinden yumuşak olur. 70 tür kartta, tarif ve
Dünya örneğiyle kalır. Dünyam'da bu girdilerin hepsi zaten var (örtü yapısı, biyom, kar ayları, yüzey çökeli, kaya,
nehir ve sulak alan).

### 3.4 Kabartmayla birleştirme

Patterson ve Kelso 2004, "Kabartma ile arazi örtüsünü birleştirme" bölümü:
- Kabartma ve renk "kabaca eşit vurguyla"; ikisi de çok koyu basılmamalı. Yakından kabartma, uzaktan renk kuşakları
  öne çıkar.
- **Küçük ölçekte kabartma genelleştirilir:** "Küçük ölçekte aşırı topoğrafik ayrıntı yalnız arka plandaki arazi örtüsü
  renklerini kirletir." Kural: kabartmanın üretildiği yükseklik verisinin çözünürlüğü arazi örtüsününkine eşit ya da
  daha düşük.
- **Düzlükten ton kaldırılır:** sıradan kabartmada düz alanlar %10-20 gri taşır; renkle birleşince "bütün görüntü fazla
  koyulaşır". Daha temiz yol: düzlükte rengin kendisi zemin olur, kabartma yalnız yamaçta.
- **Aydınlatma da gösterilir:** aydınlık yamaçlar gölgeler kadar önemlidir, görüntüyü kabartır ve açar.
- **Gölge rengin tonunu korur:** gölge, alttaki rengin açıklığını düşürerek verilir; "orman yeşili daha koyu yeşil,
  çöl bejı daha koyu bej olur", gri çarpma gibi her rengi aynı griye çekmez (açıklık −30 ile −55 arası başlangıç).

Esri: kabartmayı haritaya çarpmak klasik yoldur ama çarpma her zaman koyulaştırır ("koyu × koyu = çok koyu"); renk
yanması, ışıklık (luminosity) ve yumuşak ışık gibi karışımlar alternatif. Imhof (1982): yüksek karşıtlıklı renk
düzenlerinde "arazinin sürekliliği kaybolur ve başka harita öğeleriyle birleşmesi zorlaşır"; açık ve doğal renkler,
"yüksek olan daha açık". İsviçre Atlası'nın 2026 taban harita biçimi: orman, buzul ve su doğal renkte, genel ton açık
tutulur ki tema katmanı daha karşıtlıklı renk kullanabilsin.

**Sonuç:** Bugünkü `renk × 2 × kabartma` formülü düzlükte nötr ama dağda rengi beyaza ve siyaha çekiyor, uzakta da tam ayrıntılı (§1.4). Yeni çizimde kabartma
açıklık ekseninde, rengin tonunu koruyarak; düzlükte sıfır; uzakta genelleştirilmiş.

### 3.5 Katmanların gelenekleri

**Kaya.** Renkli jeoloji haritası 1768'de başlar; Werner'in kaya sınıflaması ve renk düzeni Keferstein'ın 1821 atlasıyla
yayıldı. Bugün de süren gelenekler: magmatik kayalar kırmızı, kireçtaşı mavi (Scientific American, jeoloji haritacılığı
tarihi). USGS'ye bağlı bir raporda: gevşek çökel çeşitli sarılar, granitik kayalar pembe, ultramafik mor, karbonatlı
tortullar mavi; magmatik birimlerde "kırmızılar genelde tercih edilir". USGS'nin litoloji için renk standardı yok, yalnız
jeolojik zaman için var; FGDC sembol standardı (FGDC-STD-013-2006) volkanik ve plütonik kayalar için önerilen renk
aralıkları ve litoloji desenleri verir. Küresel litoloji haritası GLiM'in birinci düzeyi 16 sınıftır (Hartmann ve
Moosdorf 2012). **Sonuç:** Kaya renkleri bu geleneğe oturtulursa okuyucu (ve jeoloji haritası görmüş sahibi) renkten
kaya türünü tanır. 16 grup uzakta fazla; GLiM'in üst düzeyi gibi 6-8 litoloji ailesi uzakta, gruplar yakında.

**Toprak.** WRB 2022, Ek 6, toprak gruplarının harita renklerini önerir; renkler kabaca Avrupa Komisyonu Ortak Araştırma
Merkezi'nin toprak atlaslarını izler. Renk yalnız baskın toprağı gösterir; ölçek düzeylerinde birinci düzey yalnız grup.
Örnekler (RGB): Ferralsol (255, 135, 33), Luvisol (250, 132, 132), Cambisol (254, 190, 0), Chernozem (145, 77, 53),
Kastanozem (202, 147, 127), Podzol (12, 217, 0), Cryosol (75, 61, 172), Gleysol (128, 131, 217), Fluvisol (0, 254, 253),
Leptosol (209, 209, 209), Histosol (112, 107, 102), Arenosol (245, 212, 161), Calcisol (254, 244, 0), Solonchak
(254, 0, 250), Vertisol (197, 0, 255), Regosol (254, 227, 164), Lixisol (255, 190, 190), Andosol (254, 0, 0), Umbrisol
(115, 142, 127), Phaeozem (189, 100, 70), Gypsisol (254, 246, 164). Tabloda kendiliğinden aileler var (benim okumam):
kızıl ve pembeler yıkanmış ve kil birikmiş topraklar, sarı ve turuncular genç ve kurak, kahveler kara topraklar, gri
taşlı ve organik, mavi ve morlar ıslak ve donmuş. Bu renkler basılı atlas için doygun; ekranda kabartmayla birlikte
sakinleştirilmesi gerekir. **Sonuç:** Toprak paleti uydurma değil, WRB'nin renklerinden türetilir; okuyucu başka toprak
haritalarında gördüğü rengi tanır.

**Bitki.** Doğal renk geleneği (Shelton, Tóth, Natural Earth II): orman koyu yeşil, otlak sarımsı yeşil, çalı ve kurak
alan zeytin ve bej, çöl açık bej, tundra gri yeşil, buz beyaz. Dinerstein vd. 2017'nin 14 biyomlu ekolojik bölge
haritasının da biyom düzeyinde ayrı bir renk alanı var (RESOLVE Ecoregions, `COLOR_BIO`; değerlerine ulaşamadım).
**Sonuç:** Biyom haritası Görünüm'ün doğal renk paletinin "düz" hâli olabilir: aynı yeşiller, aynı bejler. 16 biyom
uzakta okunabilir sınırda; yakın renkli alt biyomlar (dört ılıman orman) bilerek birbirine yakın tonlarda.

**Tarım.** Atlaslarda tarım haritası çoğu zaman tek tek ekinlerin değil **tarım sistemlerinin** haritasıdır. Whittlesey
(1936, "Major Agricultural Regions of the Earth") beş ölçütle (ekin ve hayvan bileşimi, emek ve sermaye yoğunluğu,
verim, ürünün tüketimi, yöntem) 13 tip tanımladı: göçebe hayvancılık, gezici tarım, ilkel yerleşik tarım, çeltik
ağırlıklı yoğun geçim tarımı, çeltiksiz yoğun geçim tarımı, Akdeniz tarımı, büyükbaş çiftliği ve diğerleri (ikincil
kaynaktan; özgün listeyle doğrulanmalı). Diercke'nin dünya haritası 13 arazi örtüsü ve kullanım tipini üç ana gruba
ayırır: orman, açık arazi, işlenen arazi. NASA'nın küresel ekin baskınlığı ürünü (GFSAD 2010) yalnız beş ana ekinle
(buğday, çeltik, mısır, arpa, soya; ekili alanın ~%60'ı) dokuz sınıf yapar. Patterson ve Kelso ekin türlerini tek "ekim
alanı"nda birleştirir. **Sonuç:** 22 ekinin "en uygunu" haritası tek ekinin (buğday) baskınlığında boşalıyor, geri
kalanı lekeleniyor. Dünyam 16-17. yüzyıl için tarım yapıyor: Whittlesey tipi bir **tarım sistemi** haritası (çeltik
tarımı, kuru tahıl tarımı, Akdeniz tarımı, kök ve yumru tarımı, göçebe hayvancılık, ...) hem okunur hem dönemin
dünyasını anlatır; ekin sıralaması kartta kalır. Bu, ekin modelinin çıktısından türetilebilir (yeni hesap gerekmez,
yeni sınıflama gerekir).

**Hayvan.** Holt vd. 2013 (Science), Wallace'ın 1876 zoocoğrafya bölgelerini 21.037 türle güncelledi: 20 bölge, 11 alem;
bölgeler kesikli çizgi, alemler kalın çizgi; **renkler alemin hayvan topluluğunun ne kadar ayrık olduğunu yansıtır**.
Tür zenginliği haritalarında yerleşik gelenek soğuktan sıcağa sıralı renk: az tür soğuk, çok tür sıcak (USGS tür
zenginliği ısı haritası). **Sonuç:** Topluluk haritası bitki ile aynı doğal renk ailesini paylaşmalı (topluluklar zaten
biyomdan türüyor); zenginlik sıralı tek rampa, bugünkü altı ayrı renk yerine.

### 3.6 Ölçek

Brewer ve Buttenfield (2007, "Framing guidelines for multi-scale map design using databases at multiple resolutions"):
ölçek değişiminde yalnız verinin genelleştirilmesi değil, **gösterimin değişmesi** (sembol tasarımı, sınıf düzeyi)
öne alınmalı; ScaleMaster aracı her ölçek aralığında hangi veri düzeyinin ve sembolün kullanılacağını planlar. Natural
Earth aynı veriyi üç ölçekte üç ayrı genelleştirmeyle verir (1:10m, 1:50m, 1:110m). Penn State'in harita tasarımı
dersi: küçük ölçekli harita "görsel kalabalıktan kaçınmak için daha basit" olmalı. Patterson ve Kelso: uzaktan bakınca
renkler "geniş genelleştirilmiş kuşaklar" olarak okunur, yakından kabartma öne çıkar. WRB'nin ölçek düzeyleri de aynı
mantıkla: birinci düzeyde yalnız grup, ayrıntı nitelik kodlarıyla ikinci ve üçüncü düzeyde.

**Sonuç:** Her katman iki düzeyli tasarlanır: uzakta 7-12 sınıflık birinci düzey, yakında ikinci düzey. 9 Aralık'taki
deneme bunu yaptı ama birinci düzeyi modelin sınıflarından mekanik topladı ve aynı kötü renk ve kabartmayla çizdi.
Doğru yol birinci düzeyi önce tasarlamak (anlamlı aile, renk geleneği, önem sırası), ikinci düzeyi onun içinde açmak
(aile renginin tonları). Böylece yakınlaşınca harita "başka bir haritaya" atlamaz, aynı renklerin içinde ayrıntılanır.

### 3.7 Lejant

Patterson ve Kelso: geleneksel lejantın siyah çerçeveli ayrı kutuları renkleri birbirinden ve haritadan koparır;
öneri: çerçevesiz, bitişik kutular, içinde kabartma, gerekirse birbirine karışan renkler; daha ileri adım "doğal
lejant": etiketleri haritanın küçük bir resmi üstüne koymak. Uygulamada zaten var olan "lejantta sınıfa dokununca
yalnız o kalır" (3 Aralık) bu tasarımla birlikte kalır. **Sonuç:** Lejant ailelere göre gruplanmış (aile başlığı, altında
alt türler aynı ton ailesinde), uzakta yalnız aileler.

## 4. Tasarım ilkeleri (Dünyam için, bulgulardan)

1. **Her katmanın tek bir sorusu var** ve harita o soruya cevap verir; geri kalanı kartta. (Görünüm: burası nasıl
   görünür. Kaya: zeminde hangi kaya var. Toprak: hangi toprak. Bitki: doğal örtü ne. Tarım: dönemin insanı burada nasıl
   tarım yapar. Hayvan: hangi hayvan topluluğu, ne kadar zengin.)
2. **Uzakta en çok 7-12 sınıf**, anlamlı ailelerle; yakında aile içinde alt türler, aile renginin tonlarıyla.
3. **Renkler gelenekten** (doğal renk, WRB, jeoloji renkleri, sıcak-soğuk zenginlik), sonra ekran ve kabartma için
   ayarlanır; katmanlar arası ortak dil (orman her katmanda aynı yeşil ailesinden).
4. **Önem sırası rengin gücüyle:** boşluk anlamındaki sınıflar en sakin; anlatılan sınıflar doygun.
5. **Yumuşak geçiş, az leke:** doğada keskin olmayan sınırlar (bitki, görünüm) yumuşak; uzakta medyan ve en küçük
   leke süzgeci; keskin sınırı gerçekten keskin olan şeyler (kaya ili, su) keskin.
6. **Kabartma rengin tonunu korur,** düzlükte iz bırakmaz, uzakta genelleştirilir.
7. **Lejant haritaya benzer:** aileli, bitişik, kabartmalı.

## 5. Katman katman öneri (karar sahibinin)

| katman | bugün | öneri | uzakta | yakında |
|---|---|---|---|---|
| Görünüm | 70 tür, sınıf haritası | doğal renk portresi: renk ağaç, ot, çıplak zemin, kar ve buz, kuraklık, kaya rengi ve sudan karıştırılır | aynı portre, genelleştirilmiş | aynı portre, ince; türün adı kartta |
| Bitki, biyom | 17 sınıf, ayrı palet | doğal renk geleneğinde 16 biyom, 6-7 aile | aileler | biyomlar (aile tonları) |
| Bitki, örtü yapısı | 7 sınıf | ağaç ve ot yüzdesinin sürekli karışımı (Patterson ve Kelso'nun VCF yolu) | aynı | aynı |
| Toprak | 21 sınıf, ayrı palet | WRB renkleri, 5-6 aile | aileler | gruplar |
| Kaya | 16 grup + 7 örtü türü | jeoloji renk geleneği, 6-8 litoloji ailesi; il sınırı ince çizgi | aileler | gruplar ve iller |
| Tarım | 22 ekinin en uygunu | 16-17. yüzyıl tarım sistemleri (8-10 tip), ekinler kartta; verimlilik ayrı harita olarak kalır | sistemler | sistemler, ince |
| Hayvan, topluluk | 11 sınıf | bitkiyle aynı renk ailesi | 6-7 aile | topluluklar |
| Hayvan, zenginlik | 6 ayrı renk | soğuktan sıcağa tek sıralı rampa | aynı | aynı |

Görünüm ve tarım önerileri yalnız boyama değil, haritanın içeriğini değiştirir (Görünüm sınıftan sürekli renge, tarım
ekinden sisteme). Diğerleri modelin sınıflarını korur, aile ve renk yeniden tasarlanır. Ortak kısım: çizim (kabartma,
yumuşak sınır, ölçek geçişi) ve lejant.

## 6. Sahibine sorulacak kararlar

1. **Kapsam:** yalnız görünüş (renk, aile, çizim, lejant) mi, yoksa Görünüm ve Tarım'da haritanın içeriği de mi (doğal
   renk portresi, tarım sistemleri)?
2. **Uzakta kaç sınıf:** araştırma 7-12 diyor; 9 Aralık'ta "Bütün türler" seçildi. Aileler iyi tasarlanırsa (anlamlı,
   doğru renkli, yakında aynı renklerin tonlarına açılan) uzakta ailelere dönülsün mü?
3. **Sıra:** önce ortak çizim (kabartma ve yumuşak sınır), sonra katmanlar tek tek; her biri görselle seçenekli.

**Sahibinin kararları (9 Aralık):** kapsam "İçerik de" (Görünüm doğal renk portresi, Tarım tarım sistemleri); uzakta
"İyi tasarlanmış aileler"; sıra "Önce ortak çizim".

## 7. Plan önerisi (aşamalar)

1. **Ortak çizim:** kabartma rengin tonunu koruyarak, düzlükte sıfır, uzakta genelleştirilmiş; yumuşak sınır ve leke
   süzgeci; ölçek geçişi aile renginden tonlarına. Seçenekler bugünkü bir katman üstünde görselle.
2. **Görünüm:** doğal renk portresi (seçenekler: Shelton düz renkleri, VCF karışımı, Natural Earth II tonu).
3. **Bitki ve Hayvan:** ortak doğal renk ailesi, biyom ve topluluk aileleri, zenginlik rampası.
4. **Toprak:** WRB renklerinden palet ve aileler.
5. **Kaya:** jeoloji renk geleneğinden palet, litoloji aileleri, il çizgisi.
6. **Tarım:** tarım sistemleri sınıflaması (ekin modelinden), renkleri.
7. **Lejant:** aileli, bitişik, kabartmalı; Gerçek Dünya atlasına aynı tasarım.

Her aşamada: telefon boyutunda görseller, sahibinin seçimi, zincir, test, önizleme dalı.

## 8. Ulaşılamayan ve doğrulanmamış kaynaklar

- USGS TM 11-B1 (jeoloji haritası renk ve desen seçimi): sayfa otomatik erişime kapalı (403); jeoloji renk gelenekleri
  ikincil kaynaklardan.
- Natural Earth II'nin kuşak listesi ve renk değerleri (shadedrelief.com, 403): yalnız genel tarif okundu.
- RESOLVE 2017 biyom renkleri (`COLOR_BIO`): değerlere ulaşılamadı.
- Whittlesey 1936'nın özgün tip listesi: ikincil kaynaktan (13 tip); özgün makaleyle doğrulanmalı.
- Brewer ve Buttenfield 2007'nin tam metni: özetlerden.

## Kaynaklar

- Patterson, T. ve Kelso, N. V. (2004). Hal Shelton Revisited: Designing and Producing Natural-Color Maps with Satellite
  Land Cover Data. Cartographic Perspectives 47. [PDF](https://carto.geogr.msu.ru/cmc/publications/papers/papers_nuria_04/patterson_kelso.pdf)
- Patterson, T. ve Jenny, B. (2011). The Development and Rationale of Cross-blended Hypsometric Tints. Cartographic
  Perspectives 69, 31-46. [makale](https://cartographicperspectives.org/index.php/journal/article/view/cp69-patterson-jenny)
- Natural Earth II. [naturalearthdata.com](https://www.naturalearthdata.com/?p=689)
- Jenny, B. ve Hurni, L. (2006). Swiss-style colour relief shading. [PDF](https://mail.colororacle.org/berniejenny/pdf/2006_JennyHurni_SwissStyleShading.pdf)
- Atlas of Switzerland taban harita biçimleri (2026). [ICA özeti](https://ica-abs.copernicus.org/articles/12/153/2026/ica-abs-12-153-2026.pdf)
- ColorBrewer. [şemalar](https://colorbrewer2.org/learnmore/schemes_full.html); NASA Earth Observatory, Subtleties of Color.
  [yazı](https://science.nasa.gov/blogs/earth-matters/2013/08/12/subtleties-of-color-part-3-of-6/); AB veri görselleştirme
  kılavuzu. [kategoriler için renk](https://data.europa.eu/apps/data-visualisation-guide/colour-for-categories)
- Polychrome (Kelly 1965 paleti üzerine). [JSS](https://doaj.org/article/48d2abb66f034645b227f67826064b4e)
- Dent, B. (1972). Visual organization and thematic map design. Annals of the AAG. Özet: [Figure-ground](https://www.wikipedia.org/wiki/Figure-ground_(cartography));
  Esri, [beş temel tasarım ilkesi](https://www.esri.com/about/newsroom/arcuser/make-maps-people-want-to-look-at-five-primary-design-principles-for-cartography)
- Esri, kabartma karışımları: [Throwing shade in wild color](https://www.esri.com/arcgis-blog/products/arcgis-pro/mapping/throwing-shade-in-wild-color);
  tmap, [karışım modları](https://r-tmap.github.io/tmap/articles/adv_blend.html)
- WRB 2022, Ek 6: RSG haritaları için renkler. [obrl-soil](https://obrl-soil.github.io/wrbsoil2022/annex-06-rsg-colours.html)
- Jeoloji haritası renkleri: [Scientific American](https://www.scientificamerican.com/blog/history-of-geology/how-colors-revolutionized-geological-mapmaking/);
  FGDC-STD-013-2006. [NGMDB](https://ngmdb.usgs.gov/fgdc_gds/geolsymstd.php); USGS TM 11-B1. [kayıt](https://pubs.usgs.gov/publication/tm11B1)
- Hartmann, J. ve Moosdorf, N. (2012). GLiM. [PANGAEA](https://doi.pangaea.de/10.1594/PANGAEA.788537)
- Dinerstein vd. (2017), RESOLVE Ecoregions. [Earth Engine](https://developers.google.com/earth-engine/datasets/catalog/RESOLVE_ECOREGIONS_2017)
- Whittlesey, D. (1936). Major Agricultural Regions of the Earth. Annals of the AAG 26(4). İkincil özet:
  [mappingaround](https://mappingaround.in/?p=5193)
- GFSAD ekin baskınlığı 2010. [NASA Earthdata](https://www.earthdata.nasa.gov/data/catalog/lpcloud-gfsad1kcd-001)
- Diercke, The World: Landscapes and land use. [diercke.com](https://www.diercke.com/node/19468023)
- Holt vd. (2013). An Update of Wallace's Zoogeographic Regions of the World. Science 339. [Smithsonian](https://repository.si.edu/items/c296539c-7984-41c6-9184-a5bfcd42c1d3)
- USGS tür zenginliği ısı haritası. [usgs.gov](https://www.usgs.gov/media/images/species-richness-heat-map)
- Brewer, C. ve Buttenfield, B. (2007). Framing guidelines for multi-scale map design. [Penn State](https://pure.psu.edu/en/publications/framing-guidelines-for-multi-scale-map-design-using-databases-at-/);
  Penn State GEOG 486, [Designing for Multiple Scales](https://courses.ems.psu.edu/geog486/node/639)

## 9. Uygulama günlüğü

**1. aşama, kabartma (9 Aralık):** dört seçenek görselle sunuldu (şimdiki; ton koruyan hafif; hafif ve uzakta
genelleştirilmiş; güçlü ve ton koruyan). Sahibi: "D: güçlü, ton koruyan". `uygulama/app.js` katman çizimi: gölge rengi
kendi tonunda en çok %70 koyulaştırır, ışık beyaza doğru en çok %45 açar, ±0,04'lük nötr bant düzlüğü boş bırakır;
uzakta kabartma altıda bir boy dokudan (`tKabG`), kıtaya sığdırılmış ölçeğin 1,5 ile 4,5 katı arasında tam ayrıntıya
geçer. Köppen ve sürekli katmanların kabartması değişmedi.

**2. aşama, Görünüm (9 Aralık):** doğal renk portresi (`uretim/gorunum/dogal.py`), üç biçim görselle sunuldu (belirgin
kuşaklar σ 0,8; yumuşak karışım σ 1,5; açık ve yumuşak σ 2,5 ve %12 açık). Sahibi: "2: yumuşak karışım". `gorunum.py`
haritayı (data/gorunum.png) portre olarak yazar; türler gorunum_veri.png ve kartta; gorunum.json "dogal" alanı doğal
lejant (10 ana örtü ve alan payları: ılıman orman %27, çöl ve çıplak zemin %22, otlak %15, kuzey ormanı %12). Portre
zaten yumuşak olduğu için uzak ölçeğin genel haritası yok (`sade.py` listesinden çıktı).

**2. aşama, ikinci tur (9 Aralık):** sahibi telefonda: "Bulanık gibi gözüküyor. Ayrıca ayırt edilebilirlik çok düşük.
Genel olarak birkaç şey var gibi görünüyor." Keskin (paylar σ 0,6, renk alanları σ 1), ayırt edilir palet (orman türleri ayrı
tonlarda, ot parlak sarı yeşil, bozkır saman, çöl sarı) ve dağda kaya seçenekleri görselle sunuldu; seçilen: "2: keskin,
ayırt edilir".

**2. aşama, üçüncü tur (9 Aralık):** sahibi yakın ölçekte: "Çok bulanık". Yumuşatma 0,6, 0,3 ve yok görselle sunuldu;
seçilen "Yumuşatma yok": paylar ve renk alanları yumuşatılmaz, sınırları uygulamanın keskin sınır çizimi çizer.

**2. aşama, balon ve kart (9 Aralık):** sahibi: "renkler ile tıklandığında çıkan şeyler birbirine uymuyor". Balon ve
kart artık haritadaki örtüyü ve rengi yazar, tür altında; lejanta savan eklendi; tür ve örtü çelişkisi %17,6 → %5,5.

**3. aşama, Bitki ve Hayvan (9 Aralık):** biyom, örtü yapısı ve hayvan topluluğu için Görünüm'ün doğal renk ailelerinden
palet (aynı ailedeki sınıflar yakın tonlarda: tropik orman mavimsi koyu yeşil, savan ve kuru orman zeytin, ılıman orman
taze yeşiller, kuzey ormanı koyu deniz yeşili, maki ve çalılık zeytin kahve, bozkır saman, tundra gri yeşil, çöl kum, buz
beyaz; topluluk kendi biyomunun rengiyle; en yakın iki biyom arasında ΔE 9). Sahibi: "Yeni paleti al". Tür zenginliği için
üç renk geçişi sunuldu (şimdiki mordan sarıya, soğuktan sıcağa, açık yeşilden koyuya); sahibi: "Şimdiki".

**3. aşama, doygunluk (10 Aralık):** sahibi: "Doygunluğu biraz azaltabiliriz". Biyom, örtü yapısı ve topluluk renklerinin
doygunluğu %20 azaltıldı (`_ton(renk, 0.8, 0)`); Görünüm ve zenginlik değişmedi.

**5. aşama, Kaya (10 Aralık):** jeoloji haritalarının renk geleneği (granit ve gnays pembe-kırmızı, şist leylak, kireçtaşı mavi,
kumtaşı sarı ve bej, volkanik turuncu ve kızıl kahve, ofiyolit yeşil, gevşek çökel açık sarı; geniş bazalt platosu için açık
kızıl gri), tam ve %20 az doygun iki sürüm görselle sunuldu; sahibi: "Jeoloji geleneği". `kaya_taslak.py` `GRUP_RENK`,
`ORTU_RENK`. Paylar değişmedi.

**4. aşama, Toprak (10 Aralık):** WRB 2022 Ek 6 renkleri (aynen, %30 sakin, %55 sakin) görselle sunuldu; sahibi: "2: WRB, %30
sakin". `toprak.py` `TOPRAK_RENK`. Buz ve çıplak kaya beyaz; rendzik Leptosol, Leptosol grisinin mavimsi tonu (VARSAYIM).
Paylar değişmedi.
Sonra sahibi: "Rengi biraz daha soluk olsa daha iyi olur": doygunluk %45 az.

**6. aşama, Tarım (10 Aralık):** tarım sistemleri (`uretim/tarim/sistem.py`; Whittlesey 1936 geleneği): ekin modelinin ilk üç
ekininden, verimlilikten ve sulamadan, ekilmeyen yerler bitki örtüsünden. Taslak (10 sistem) görselle sunuldu; sahibi:
"Kabul, bahçe sınıfı çıksın". 9 sistem: tahıl ve hayvan %40, çeltik %14, avcılık ve ren geyiği %13, mısır ve darı %12, göçebe
hayvancılık %11, Akdeniz %5, tarım yok %3, kök ve yumru %0,7, gezici %0,7. Tarım katmanının varsayılan haritası; en uygun ekin ve
verimlilik yan seçenek; kartın Tarım satırı sistemle başlar.

**7. aşama, Lejant (10 Aralık):** sınıflı katmanların lejantı paya göre sıralı kutucuk ızgarası yerine ailelere ayrıldı
(`uygulama/app.js` `LEJ_AILE`, `lejantAile`): aile başlığı, ailenin renk şeridi ve toplam payı; altında üyeler girintili,
kendi payıyla. Aileler: Bitki 9 (tropik orman, savan ve kuru orman, ılıman orman, kuzey ormanı, maki ve çalılık, bozkır,
tundra, çöl, buz), Toprak 8 (WRB ana gruplarının oluşum ortamına göre), Kaya 5 (kristalin, kireçtaşı, tortul, volkanik ve
bazik, gevşek çökel), Hayvan topluluğu 4, Tarım sistemi 3. Tek üyeli aile başlıksız tek satır. Şimdiki, iki sütun ve tek
sütun görselle sunuldu; sahibi: "2: aileli tek sütun". Hayvan zenginliği sıralı ölçek olduğu için eski düzende kaldı.
