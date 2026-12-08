# Tarım: etkenlerin araştırması (5 Aralık)

Sahibi: "Bizim dünyanın tarım hesaplaması üzerine çalışalım… Tarım için etkilerin tamamını detaylı şekilde araştır,
ilk görev olarak bunu istiyorum." Bu belge yalnız araştırmadır; model değişmedi. Amaç, tarımsal verimliliği belirleyen
etkenlerin tam listesini, her birinin nasıl ölçüldüğünü, eşiklerini ve kaynağını, mevcut modelde (`uretim/tarim/tarim.py`,
`uretim/tarim/README.md`) karşılığı olup olmadığını ve Dünyam'ın verisiyle hesaplanıp hesaplanamayacağını bir yerde toplamak.

Ana kaynak FAO ve IIASA'nın GAEZ v4 yöntem belgesi (Fischer vd. 2021, 310 sayfa; sayfa numaraları ondan). Onu
tamamlayan: Zabel vd. 2014 (16 ekin, bulanık mantık), FAO arazi değerlendirme belgeleri ve tek tek etkenler için
alan çalışmaları. Kaynaklar sonda.

## 0. Mevcut model, kısaca

Dört etken, her biri 0-1, birleşim karekök(en zayıf × geometrik ortalama):

- **Isı:** GDD5 (750-1650), en sıcak ay (38-41 °C), yıllık ortalama (−1..−9 °C, kalıcı donmuş toprak vekili).
- **Su:** yıllık AET/PE (0.16-0.55), kurak ay sayısı (7-12), yıllık yağış (2500-4500 mm, yıkanma).
- **Toprak:** WRB türünün tek bir sıra puanı (`yasam.TOPRAK_VERIM`).
- **Arazi:** eğim (60-300 m/hücre) ve yükseklik (2500-4500 m).
- Sulamalı varyantta nehir ve göl yakınında su eksiği kapanır.

Ekin türü, yılda ürün sayısı, büyüme sezonunun yağış mevsimiyle çakışması, don riski, nem kaynaklı hastalık,
tuzluluk, drenaj ve toprak derinliği yok. Ayar gerçek Dünya'da GAEZ ve gözlenen tarım alanıyla yapıldı
(uretim/tarim/README.md, 3 Aralık).

## 1. Profesyonel modeller nasıl kuruyor

**FAO arazi değerlendirme çerçevesi (1976, rainfed rehberi 1983).** Arazi "nitelikleri" (land qualities) üzerinden:
her nitelik birkaç ölçülebilir arazi özelliğinin bileşkesi (ör. erozyon tehlikesi = yağış aşındırıcılığı, örtü, eğim
açısı ve uzunluğu, geçirgenlik). Bütün sonraki modellerin dili bu.

**GAEZ v4 (FAO/IIASA).** Yedi modül; tarım uygunluğu için ilk beşi:
1. Agro-klimatik çözümleme: ısı rejimi, toprak suyu dengesi, büyüme sezonu (LGP), çoklu ürün bölgeleri.
2. Kısıtsız biyokütle ve verim: ışınım ve sıcaklıktan (Kassam'ın ekofizyolojik modeli), sonra su stresi.
3. Agro-klimatik kısıtlar: zararlı, hastalık, yabani ot, işlenebilirlik, don.
4. Toprak ve arazi uygunluğu: yedi toprak niteliği ve eğim derecelendirmesi.
5. Birleştirme: verim = kısıtsız verim × fc1 × fc2 × fc3 × toprak puanı × eğim puanı.

Her ekin ayrı (~50 ekin, 300'den fazla üretim tipi; s. 1), üç girdi düzeyi (düşük: geleneksel, gübresiz,
ilaçsız; orta; yüksek: makineli, gübreli), dört su sistemi (yağmur, cazibeli, yağmurlama, damla). Hesap günlük ve
1961'den bu yana yıl yıl yapılır; yağış değişkenliği bu yüzden ayrıca bir kısıt olarak girmez (s. 71).

**Zabel, Putzenlechner ve Mauser 2014.** 16 ekin, ~1 km. Her parametre için 0-1 bulanık üyelik fonksiyonu (üç
biçim: "çok iyi", "az iyi", "optimum"), toplama kuralı **en düşük üyelik** (Liebig). Yer için uygunluk, ekinlerin en
iyisi. İklim: her olası ekim günü için büyüme döngüsü boyunca ortalama sıcaklık ve toplam yağış; en iyi ekim günü
seçilir. Kurallar: döngüde hiçbir gün 5 °C altına düşmez (kışlık ekinde 1 °C); kışlıkta vernalizasyon için ekimden
önceki 150 günde en az 20 gün 5 °C altı, en çok 3 gün −30 °C altı; ilk iki haftada en az 20 mm yağış; yıllık ortalama
en az 0 °C (kalıcı donmuş toprak); günlük ortalama ışınım 60 W/m² üstü. Toprak: sekiz özellik (doku, iri taneler,
alçıtaşı, baz doygunluğu, pH, organik karbon, tuzluluk, sodyumluluk); toprak derinliği listede yok. Eğim: pirinç
ve yağ palmiyesi dışında %16 üstü uygun değil. Sınıflar: >0 marjinal, >0.33 orta, >0.75 yüksek. Sonuç (1981-2010,
yağmur): 127.5 milyon km²'nin 77.7'si bir ölçüde uygun, yalnız 5.8'i yüksek; korunan alan ve sık orman çıkınca 54.1,
bugün kullanılan tarım alanı 49.1 (uygun alanın %91'i).

**Ramankutty vd. 2002.** Gözlenen tarım alanına uydurulmuş dört değişken: büyüme derece günü, nem indeksi
(AET/PET), toprak karbonu, toprak pH'ı; çarpımla birleşir. Mevcut modelimizin ısı ve su etkenleri bu ailedendir.
Fonksiyon biçimlerini ve katsayıları doğrulayamadım: makaleye açık erişim bulamadım.

**Ortak ders.** Hepsi Liebig'e (en zayıf halka) dayanır; GAEZ ve Zabel ekine göre ayrı hesaplar ve iklimi yıllık
ortalamayla değil, **ekinin büyüdüğü dönemle** eşler. Mevcut modelin en büyük yapısal farkı bu ikisi.

## 2. Etkenler, tek tek

Her etken için: ne yapar, sayısal eşik ve kaynağı, GAEZ'deki karşılığı, mevcut modelde durumu, Dünyam'da girdi.
"Girdi var" = motor ya da ara dosyalar zaten üretiyor; "türetilir" = mevcut alanlardan hesaplanabilir; "yok" =
motorun üretmediği bir şey.

### A. Sıcaklık

**A1. Büyüme sezonu ve ısı birikimi.** GAEZ ısı rejimini altı göstergeyle tanımlar: ısı iklimi, ısı bölgesi,
sıcaklık büyüme dönemi (LGPt0, LGPt5, LGPt10: günlük ortalamanın 0, 5, 10 °C üstünde olduğu gün sayısı), sıcaklık
toplamı (TS0, TS5, TS10), sıcaklık profili (5 °C'lik dokuz sınıf × artan/azalan eğilim) ve kalıcı donmuş toprak
(s. 29-36). LGPt5 "bitkinin büyüdüğü dönem", LGPt10 "donsuz dönem" vekili. Ekin isteği ile yerin değeri arasında
eşleşme "optimum / alt optimum / uygun değil"; alt optimum eşiğinde %25 kayıp, aradaki değerler doğrusal ara değer,
en sert kısıt alınır (fc1 = min). Örnek: şeker kamışı optimum için TS ≥ 6750, alt optimum 6000, uygun değil < 5700
°C·gün (s. 57). Dünya'da çoğu tarım en az ~90 günlük donsuz dönem ister (Britannica, "growing season").
*Mevcut model:* yalnız GDD5. *Dünyam:* aylık T var (12 ay, `uretim/buzul/_iklim_bugun025.npz`), LGPt ve TS türetilir.

**A2. Ekinin sıcaklık aralığı (kardinal sıcaklıklar).** Taban / optimum / üst sınır, °C: mısır 8 / 30 / 38, sorgum
8 / 34 / 40, pirinç 20 / 28 / 35, buğday 0 / ~13-20 / 35 (Ramirez-Villegas'tan derlenmiş tablo; buğday optimumu
kaynaklar arasında tutarsız). C4 ekinlerde (mısır, sorgum) fotosentez optimumu ~33-38 °C, serin mevsim C3
ekinlerinden (buğday, arpa) belirgin yüksek. GAEZ bunu ekin uyum grupları ve ısı iklimiyle işler. *Mevcut model:*
ekin ayrımı yok; tek "ekin" var. Tropik ovada buğday kötü, pirinç ve mısır iyi olur; tek ekinli model bu farkı
göremez. *Dünyam:* aylık T var.

**A3. Aşırı sıcak.** Schlenker ve Roberts (2009, ABD, 1950-2005): verim sıcaklıkla bir eşiğe kadar artar, sonra
dik düşer; eşik mısırda 29, soyada 30, pamukta 32 °C (günlük sıcaklık, derece gün olarak). Çiçeklenme en hassas
evre: buğdayda çiçeklenmeden önceki beş günde en yüksek 31 °C üstü tane bağlamayı düşürür (Wheeler vd. 1996);
pirinçte 35 °C'nin bir saatten uzun aşılması başakçık kısırlığını artırır (Yoshida 1981); mısırda polen 35 °C
üstünde zarar görür. GAEZ sıcak gün (Tmax > 35) ve çok sıcak gün (Tmax > 40) sayar (s. 34). *Mevcut model:* en
sıcak ayın ortalaması 38-41 °C; günlük en yüksek kullanılmıyor. *Dünyam:* günlük en yüksek motordan gelmez, ama
uygulamanın `gunlukHazirla`'sı (209 ABD istasyonundan istatistiksel, gündüz-gece farkı hatası 1.9 °C) aylık
ortalamadan ayın tipik en yükseğini tahmin ediyor; Python'a taşınabilir.

**A4. Gece sıcaklığı.** Peng vd. (2004, IRRI, sulamalı pirinç, kurak mevsim): büyüme sezonu en düşük sıcaklığındaki
her 1 °C artış verimi %10 düşürdü; en yüksek sıcaklığın etkisi anlamsızdı. GAEZ "yüksek gece sıcaklığı ya da düşük
gündüz-gece farkı nedeniyle aşırı vejetatif büyüme" diye agro-klimatik kısıtlara koyar (s. 71). *Mevcut model:*
yok. *Dünyam:* türetilir (A3'teki gibi).

**A4b. Don.** GAEZ geç ve erken don riskini LGPt10 ile ekin döngüsü uzunluğunun karşılaştırmasıyla ölçer; kışlık
buğday için LGPt10 60-89 gün → %100, 90-119 → %50, 120-149 → %25 kayıp, 150 ve üstü kayıp yok (Tablo 5-1, s. 73).
*Mevcut model:* doğrudan yok (GDD5 dolaylı tutar). *Dünyam:* türetilir.

**A5. Kış ve kışlık ekinler.** Kışlık buğday, arpa, çavdar ve kolza 5 °C altında dinlenmeye girer; dinlenme 200
günden uzunsa ya da sıcaklık ekine özgü kritik değerin altına düşerse uygun değil (GAEZ s. 55-56). Vernalizasyon
(çiçeklenme için soğuk ihtiyacı) 4-8 hafta, laboratuvarda 2-6 °C'de 6-10 hafta. Kar örtüsü kökü korur: Lethbridge'de
hava −20 °C iken kar altında 5 cm toprak donma noktasının hemen üstündeydi; Montana çalışması kök derinliğinde
−16 °C sınırı kullandı ve ~7 cm karın −40 °C havada bile öldürücü soğuğu önlediğini buldu. Kışlık ekin, kısa ve
sıcak yazlı karasal iklimde tek ürünlük sezonu uzatır (Kansas, Ukrayna, Orta Anadolu buğdayı kışlıktır). *Mevcut
model:* yok. *Dünyam:* aylık T var; kar örtüsü aylık (`karHesapla`, `data/kar_*.png`).

**A6. Kalıcı donmuş toprak.** GAEZ, Nelson ve Outcalt'ın (1987) don indeksini kullanır: FI = √DDF / (√DDF + √DDT),
DDF ve DDT aylık ortalamaların 0 °C altı ve üstü derece-ay toplamları. FI > 0.625 sürekli, 0.570-0.625 süreksiz
(ikisi de tarıma uygun değil), 0.495-0.570 seyrek, altı yok (Tablo 3-3, s. 36). *Mevcut model:* yıllık ortalama
−1..−9 °C (Yakutsk düzeltmesi). FI yaz ve kış sıcaklığının dengesini tuttuğu için daha doğru. *Dünyam:* türetilir.

### B. Su

**B1. Büyüme sezonu uzunluğu (LGP).** Tarımın su ekseninde temel ölçü. GAEZ v4 tanımı: günlük ortalama 5 °C
üstünde ve referans bitkinin gerçek buharlaşması en az 0.4 × gereksiniminde olan günler; 1 m toprak, 100 mm su
tutma kapasitesi, günlük su dengesi, kar birikimi ve erimesi dahil (s. 38). Eski FAO tanımı: yağışın potansiyel
buharlaşmanın yarısını aştığı günden, yarısının altına düştüğü güne ve sonra toprakta saklı 100 mm'nin buharlaşması
için gereken süreye kadar. Nem rejimleri: 0 gün aşırı kurak, <60 kurak, 60-119 kuru yarı kurak, 120-179 nemli yarı
kurak, 180-269 yarı nemli, 270-364 nemli, 365 sürekli (Tablo 3-5, s. 40). *Mevcut model:* yıllık AET/PE ve kurak ay
sayısı; ikisi de LGP'nin kaba vekili. *Dünyam:* aylık T ve P var; aylık PE motor içinde hesaplanıyor
(`uretim/su/akim.py` `PEay`) ama kaydedilmiyor. Aylık su dengesi kurulabilir; günlük değil, ama aylıktan günlüğe ara değer
GAEZ'in de yaptığı şey (aylık iklim verisini günlüğe çevirir).

**B2. Yağış mevsimi ile sıcaklık mevsiminin çakışması.** Akdeniz ikliminde yağış kışın, sıcaklık yazın; ekin
ancak ikisinin örtüştüğü dönemde büyür (kışlık tahıl, ilkbahar hasadı). GAEZ bunu LGP'nin tanımıyla (hem sıcaklık
hem nem) ve ekim tarihini LGP içinde en iyi yerden seçerek yakalar; Zabel her ekim gününü dener. *Mevcut model:*
yıllık oranlar mevsimi görmez; 600 mm'si kışa düşen yer ile yaza düşen yer aynı puanı alır. Dünyam'ın yağışı
"iki kat fazla mevsimsel" (CLAUDE.md §8) olduğu için bu fark burada Dünya'dan da büyük. *Dünyam:* türetilir.

**B3. Yıllar arası değişkenlik ve kuraklık riski.** Yarı kurak tarımda ortalamadan çok riski belirler: Sahel'de
ekim tarihine ve kurak aralıklara göre ürün kaybı riski değişir; yağışın yıllar arası değişim katsayısı küresel
ortalamada ~0.21 (meralarda 0.27). GAEZ yıl yıl hesapladığı için değişkenlik kısıtını (eski 'a' kısıtı) artık
uygulamıyor, ama yalnız ortalama iklimle çalışan uygulamalar için tablolarda tutuyor (s. 71). *Mevcut model:* yok.
*Dünyam:* **yok.** Motor belirlenimci bir iklim ortalaması üretir, yıl yok. Vekil gerekir (ör. kuru bölgelerde
ortalamanın düşüklüğüyle artan bir ceza, GAEZ'in eski 'a' tabloları gibi). Değişim katsayısının yıllık yağışla
küresel ilişkisini sayıyla doğrulayamadım.

**B4. Aşırı ıslaklık.** Uzun ve nemli büyüme sezonu zararlı, hastalık ve yabani otu artırır ('b' büyümeye, 'c'
tane oluşumuna etki), toprağın işlenmesini ve hasadı zorlaştırır ('d' işlenebilirlik). GAEZ bu kayıpları LGP ve
eşdeğer LGP'ye bağlı tablolarla verir (s. 70-75). Örnek, yağmurla pamuk, tropik, düşük girdi: LGP 90-269 günde 'b' ve
'c' %25'er; 270-299'da 'c' %50; 300 ve üstünde 'b' %50, 'd' %10-30. Kışlık buğdayda 330 günü aşınca 'c' ve 'd' %30.
Tanzanya örneğinde düşük girdili pamuk için toplam %43.6 kayıp (0.75 × 0.75). Eşdeğer LGP, yıl boyu büyüyen yerlerde
ıslaklığı ayırmak için P/ETo'dan: LGPeq = 14.0 + 293.66·x − 61.25·x², x = P/ETo ≤ 2.4 (s. 48). *Mevcut model:*
yalnız 2500-4500 mm yağışta yıkanma cezası. *Dünyam:* türetilir.

**B5. Toprağın su tutması.** LGP'nin uzunluğu toprağın su tutma kapasitesine bağlıdır (Wx = Sa × D; GAEZ toprak
grubuna ve dokuya göre AWC tablosu, Ek 6-7). Kumlu toprak kurak dönemi kısaltır, kil uzatır. *Mevcut model:* yok.
*Dünyam:* WRB türünden tablo değeri türetilir.

**B6. Sulama.** Üç bileşen: su kaynağı (nehir debisi, göl, yeraltı suyu), suyun araziye ulaşması (eğim, uzaklık)
ve tuzlanma riski. GAEZ sulamalı uygunlukta suyun yeterli olduğunu varsayar ve yalnız bugün sulanan hücrelerde
gösterir; Zabel de yağışı yok sayar, sulamanın yıl boyu olduğunu varsayar. Sulamanın bedeli tuz: dünyada ~1.1 milyar
ha tuzlu ya da sodik toprak, sulanan arazinin %25-30'u tuzdan etkilenmiş (derlemeler; kaynaklar arası tutarsız).
Güney Mezopotamya'da verimin tuzlanmayla düştüğü tezi (Jacobsen ve Adams 1958) hâlâ tartışmalı. *Mevcut model:*
nehir ve göl yakınlığı (`ys.su_agirligi`), debiden bağımsız; tuz yok. *Dünyam:* nehir debisi (`uretim/su/_su.npz` q),
göller, kapalı havzalar var.

**B7. Taşkın ve taşkın ovası.** Çekilme tarımı: su çekilince bırakılan yumuşak, tortulu toprağa ekim; Nil'de
havzalar ~45 gün su altında tutulur, her yıl gelen tortu verimi korur ve tuzu yıkar; Asvan'dan sonra tortu gölde
kalınca bu bitti. Öte yandan taşkın ürünü yok eder ve kötü drenajlı ova su basar (B8). *Mevcut model:* Fluvisol en
yüksek toprak puanı alır, taşkın riski yok. *Dünyam:* nehirler, debi ve aylık akış rejimi (`uretim/su/rejim.py`) var.

### C. Toprak

GAEZ toprağı yedi nitelikle puanlar (s. 97-101); her nitelik birkaç özellikten ve üst toprak (0-30 cm) ile alt toprak
(30-100 cm) ayrı:

| nitelik | neye bakar | girdi düzeyi |
|-|-|-|
| SQ1 besin varlığı | doku, organik karbon, pH, değişebilir bazlar | en çok düşük girdide |
| SQ2 besin tutma | doku, baz doygunluğu, katyon değişim kapasitesi | en çok yüksek girdide (gübre tutulur mu) |
| SQ3 kök ortamı | etkili derinlik, taş, sertleşmiş katman, şişme-büzülme, donmuş katman | hepsi |
| SQ4 oksijen | drenaj sınıfı, su basma | yüksek girdide yapay drenaj varsayılır |
| SQ5 tuz ve sodyum | elektrik iletkenliği, değişebilir sodyum yüzdesi | girdiden bağımsız |
| SQ6 kireç ve alçıtaşı | CaCO3, alçıtaşı, sertleşmiş kireç katmanı | girdiden bağımsız |
| SQ7 işlenebilirlik | doku, taş, kaya, derinlik, şişen kil | elle ve makineyle ayrı |

Bir nitelikte en kötü özellik ile kalanların ortalamasının ortalaması alınır: SQ = (en kötü + diğerlerinin
ortalaması) / 2. Toprak puanı: düşük girdi SQ1 × SQ3 × f(SQ4..SQ7), orta 0.5 × (SQ1 + SQ2) × SQ3 × f(...), yüksek
SQ2 × SQ3 × f(...); f aynı "en kötü ile ortalamanın ortası" kuralı (s. 101-102). Yani besin ve kök ortamı çarpan,
diğer dördü yumuşak birleşir.

Tek tek eşikler:
- **Tuzluluk.** Maas ve Hoffman modeli: göreli verim = 100 − b(ECe − a); a eşik (dS/m), b eğim (% / dS/m). Çeltik
  için a = 3.0, b = 12 (FAO Sulama ve Drenaj Kitabı 29, Ek 1). Başka ekinlerin değerlerini kaynaktan okumadım.
- **Sodyumluluk.** Değişebilir sodyum yüzdesi > 15 sodik (FAO; USDA ayrıca SAR > 13); pH çoğunlukla 8.5 üstü, yapı
  bozulur, su geçmez.
- **Asitlik.** pH düşünce alüminyum çözünür ve köke zehir olur (Batı Avustralya buğday kuşağında alt toprakta pHCa
  4.8 altı); ~5.5 altında fosfor, kalsiyum, magnezyum alınamaz hâle gelir. Oxisol (Ferralsol) ve Ultisol (Acrisol)
  yüksek alüminyum doygunluğu ve fosfor bağlamayla tropik tarımın ana toprak kısıtı.
- **Volkanik toprak.** Andosol fiziksel olarak çok iyi (su tutar, gevşek, işlenmesi kolay) ama fosforu en çok
  bağlayan mineral toprak (ortalama tutma %74; Ferralsol 57, Acrisol 48, Podzol 46): düşük girdide fosfor kısıtı.
  Mevcut sıralama Andosol'a 0.80 veriyor; düşük girdide bu fazla olabilir.
- **Islaklık.** Dünyada her yıl 10-15 milyon ha buğday su basmasından etkilenir, kayıp %20-50; soya 2 günden fazla,
  4 günden uzunsa %50'ye varan kayıp. İç drenaj dokudan daha belirleyici.
- **Nadas.** GAEZ düşük girdide tropik toprakların sürekli ekilemeyeceğini kabul eder ve verimi nadas payıyla
  düşürür (sıcaklık ve LGP sınıfına göre; orta girdide düşük girdinin üçte biri, yüksek girdide %10; Fluvisol ve
  Gleysol'de daha az, s. 118-119).

*Mevcut model:* WRB türüne tek sıra puanı; bu yedi niteliğin hepsini tek sayıda toplar. *Dünyam:* yalnız WRB türü
var (`uretim/toprak/_toprak_ince.npz`), toprak özellikleri yok. Her WRB grubunun tipik özellikleri (pH, doku, drenaj,
derinlik, tuz) tanımdan gelir (ör. Solonchak tuzlu, Gleysol kötü drenajlı, Leptosol sığ, Vertisol şişen kil); bir
tablo ile yedi nitelik türetilebilir. Bu, türü değiştirmeden puanın gerekçesini açık eder.

### D. Arazi

**D1. Eğim.** GAEZ sekiz sınıf kullanır: 0-0.5, 0.5-2, 2-5, 5-8, 8-16, 16-30, 30-45, >45 (%). Yüksek girdide tahıllar
%8'e kadar optimum, 8-16 yarı optimum, 16-30 yarı yarıya uygun değil, 30 üstü uygun değil; çeltik daha hassas (2-5
yarı yarıya, 8 üstü uygun değil olmaya başlar); çay ve mera daha toleranslı (Tablo 6-14, s. 109). Düşük girdide
(elle) sınırlar daha geniş (Ek 6-8). Zabel: %16 üstü uygun değil. *Mevcut model:* 60-300 m/hücre, Dünyam'ın kurgusal
arazisine göre ayarlı; yüzdeye çevrilmemiş. *Dünyam:* ince yükseklik var, yüzde eğim türetilir (çözünürlük tuzağı:
CLAUDE.md §7.2, eşik ızgara boyuna duyarlı).

**D2. Erozyon.** Eğimli arazide uzun vadeli kayıp toprağın yitirilmesidir. GAEZ yağış şiddeti verisi olmadığından
yağışın yıl içindeki yoğunlaşmasını değiştirilmiş Fournier indeksiyle ölçer: Fm = Σ Pi² / Σ Pi (aylık); yağış eşit
dağılırsa yıllık yağışa eşit, tek aya düşerse 12 katı. Altı sınıf (<1300 ... >2700) ve her sınıf için ayrı eğim
tablosu: yağışı yoğun yerde aynı eğim daha cezalı (s. 108). USLE (A = R·K·LS·C·P) tam modeldir; kabul edilebilir
kayıp ~6.7 t/ha/yıl altı (Ontario), kaynağa göre 1-12. *Mevcut model:* yok. *Dünyam:* aylık P var, Fm türetilir;
Dünyam'ın yağışı aşırı mevsimsel olduğundan Fm yüksek çıkar.

**D3. Yükseklik.** GAEZ yükseklik için ayrı sınır koymaz: etkisi sıcaklık üzerinden gelir. Arpa Tibet'te MÖ 1.
binyıldan beri 4000 m üstünde ekiliyor; fizyolojik sınır olarak ~4200 m anılır. *Mevcut model:* 2500-4500 m ayrı
ceza; sıcaklık zaten yükseklikle düştüğü için çift sayıyor olabilir. Bunu ölçmedim.

### E. Işık ve gün uzunluğu

**E1. Işınım.** Verim = yakalanan ışınım × ışınım kullanım verimi × hasat indeksi (Monteith). GAEZ kısıtsız
biyokütleyi ışınım ve sıcaklıktan hesaplar; bulutlu nemli tropiklerde ışınım dış atmosferden belirgin düşüktür,
açık ve kurak mevsimde potansiyel verim daha yüksektir (su sınırlamıyorsa). Zabel ortalama 60 W/m² altını uygun
saymaz. *Mevcut model:* yok. *Dünyam:* tepe ışınımı motorda var (`uretim/iklim/motor/temperature.py` `daily_insolation`), bulut
yok; bulut vekili yağıştan kurulabilir.

**E2. Gün uzunluğu.** Buğday ve arpa uzun gün, pirinç (ve sorgum) kısa gün bitkisidir: çiçeklenme gün uzunluğuyla
tetiklenir; buğdayda tepki ~8-16 saat aralığında. GAEZ bunu ayrıca hesaplamaz, ısı iklimini (enlemle ilişkili) gün
uzunluğu vekili kullanır (s. 29). *Dünyam:* yayındaki veri Dünya'nın gün uzunluğu ve eksen eğikliğiyle üretilmiş
(`data/atlas.json` → `gezegen`: 23.934 saat, 23.44°); gün uzunluğu enlemden kesin hesaplanır.

### F. Canlı etkenler

**F1. Zararlı, hastalık, yabani ot.** Oerke (2006): korumasız potansiyel kayıp buğdayda ~%50, pamukta %80'den fazla;
en büyük pay yabani ot (%34), sonra hayvan zararlılar (%18) ve hastalıklar (%16). Mısırda erişilebilir verimin
Afrika'da %54'ü, Orta ve Güney Amerika'da %48'i, Asya'da %42'si kaybediliyor (eski tahmin). GAEZ bunu iklimin
ıslaklığına bağlar (B4). *Dünyam:* LGP üzerinden türetilir.

**F2. Çeçe sineği.** Afrika'da hayvan tripanozomiyazisi büyükbaş ve dolayısıyla çeki hayvanını sınırlar; sinek
~2000 m üstünde yok, gündüz 17 °C altı ya da 36 °C üstü ve 300 mm altı yağışta yaşamaz, kurak kuzey sınırını kuraklık
belirler. Bu ekin değil, hayvan gücü ve hayvancılık kısıtı. *Mevcut model:* yok (Hayvanlar katmanının konusu
olabilir).

### G. Doğa tehlikeleri

Tropik fırtına, dolu, kuvvetli rüzgâr ve yangın. Kaynak taramamda bunların küresel uygunluk modellerine girdiğini
gösteren bir şey bulmadım; GAEZ'de yoklar. *Dünyam:* tropik fırtına koşulu (deniz suyu ≥ 26.5 °C, enlem 5-30°) deniz
kartında var; karaya etkisi modellenmemiş.

### H. Çoklu ürün

Verimlilik yalnız bir ürünün verimi değil, yılda kaç ürün alındığıdır. GAEZ dokuz bölge tanımlar: A ürün yok, B
tek, C sınırlı çift, D çift, E çeltikli çift, F çift çeltik ya da sınırlı üç, G üç, H üç çeltik. Ölçütler LGP,
LGPt5, LGPt10 ve sıcaklık toplamları; tropik ova dışındaki iklimlerde ör. tek ürün için LGP ≥ 45, LGPt5 ≥ 120,
LGPt10 ≥ 90, TS0 ≥ 1600, TS10 ≥ 1200; çift için LGP ≥ 210, LGPt5 ≥ 240, LGPt10 ≥ 165, TS0 ≥ 4500; üç için LGP ≥ 330,
TS0 ≥ 5700 (Tablo 3-7, s. 46). Sulamada yalnız sıcaklık ölçütleri geçerli. Zabel'de iklim değişikliğiyle üç ürünlü
alan 6.0 milyon km² azalıyor. *Mevcut model:* yok; Ganj ovası ile Paris havzası aynı tavana dayanıyor. *Dünyam:*
türetilir (A1 ve B1'den).

### I. Ekin seçimi ve girdi düzeyi

**I1. En uygun ekin.** Zabel ve GAEZ yer için uygunluğu ekinlerin en iyisinden alır. Dünyam'da ekin listesi
gerekmez, birkaç ekin grubu yeter: serin mevsim tahılı (buğday, arpa), sıcak mevsim C4 tahılı (mısır, sorgum, darı),
çeltik (su basmış, düz, killi), kök ve yumru (patates serinde, manyok sıcakta), çok yıllık (zeytin, hurma, palmiye).
GAEZ eğim tablosunun grupları bu ayrıma yakın. Kartta "en uygun ekin: çeltik" demek de sahibinin dünyası için bilgi
üretir.

**I2. Girdi düzeyi.** GAEZ üç düzey hesaplar ve sonuçlar belirgin farklıdır: düşük girdide besin varlığı (SQ1),
nadas ve zararlı kayıpları ağırdır; yüksek girdide besin tutma (SQ2) ve makineyle işlenebilirlik öne çıkar, eğim
sınırları daralır. Hangi düzeyin Dünyam'ı temsil ettiği teknik değil, **kurgusal bir karar** (sahibinin dünyasının
teknoloji düzeyi). Mevcut model örtük olarak ikisinin arasında; açık değil.

### J. Kapsam dışı ya da sabit

- **CO2:** gezegen çapında sabit; GAEZ yalnız iklim senaryolarında kullanır.
- **Toplum ve ekonomi:** fiyat, mülkiyet, pazar, nüfus. GAEZ de büyük ölçüde dışarıda bırakır (s. 10).
- **Toprak bozulması geçmişi:** erozyon, tuzlanma, besin tükenmesi; GAEZ'in kendi listesinde "kısmen ya da hiç".

## 3. Mevcut modelle karşılaştırma

| etken | mevcut model | Dünyam'da girdi | etkisi (bence) |
|-|-|-|-|
| büyüme sezonu (LGP, sıcaklık ve nem birlikte) | yıllık oranlar | türetilir (aylık T, P, PE) | çok büyük |
| yağış ve sıcaklık mevsiminin çakışması | yok | türetilir | çok büyük (Dünyam'da yağış aşırı mevsimsel) |
| ekin grupları, en uygun ekin | yok | türetilir | büyük |
| çoklu ürün | yok | türetilir | büyük |
| don riski (LGPt10) | dolaylı | türetilir | orta |
| aşırı sıcak (günlük en yüksek) | en sıcak ay ortalaması | türetilir (`gunlukHazirla`) | orta |
| gece sıcaklığı | yok | türetilir | küçük-orta (sıcak nemli ova) |
| kışlık ekin, vernalizasyon, kar | yok | türetilir (kar var) | orta (karasal iklim) |
| kalıcı donmuş toprak | yıllık ortalama | türetilir (don indeksi) | küçük |
| ıslaklık: zararlı, hastalık, işlenebilirlik | yağış > 2500 mm | türetilir (LGP, P/ETo) | orta-büyük (tropik) |
| toprak suyu tutma | yok | WRB tablosu | orta |
| toprak nitelikleri (yedi) | tek sıra puanı | WRB tablosu | orta |
| tuzluluk, sodyum | yok (Solonchak düşük puan) | kapalı havza, WRB | orta (kurak havzalar) |
| drenaj, su basması | yok (Gleysol puanı) | WRB, düzlük, nehir | orta |
| eğim | m/hücre, kurguya ayarlı | türetilir (%) | var, biçimi değişebilir |
| erozyon (Fournier) | yok | türetilir | küçük-orta |
| yükseklik | ayrı ceza | sıcaklıkla zaten var | belki çift sayım |
| ışınım, bulut | yok | tepe ışınımı var, bulut yok | küçük-orta |
| gün uzunluğu | yok | kesin hesaplanır | ekin gruplarıyla anlam kazanır |
| sulama suyu miktarı | uzaklık, debiden bağımsız | debi var | orta |
| sulama tuzlanması | yok | kapalı havza, kuraklık | küçük |
| yıllar arası değişkenlik | yok | yok (yalnız vekil) | orta (yarı kurak) |
| doğa tehlikeleri | yok | fırtına eşiği var | küçük |
| girdi düzeyi | örtük | karar | çok büyük (karar) |

"Etkisi" sütunu benim tahminimdir, ölçülmedi.

## 4. Gelecek adımlar için çıkarımlar (henüz uygulanmadı)

Bu bölüm iş planı değil, araştırmadan çıkan seçeneklerdir:

1. **Aylık su dengesinden LGP** (GAEZ Modül I'in aylık sürümü): aylık T, P ve PE'den günlüğe ara değer, WRB'den su
   tutma, 5 °C ve 0.4 × ETm ölçütü. Yıllık AET/PE'nin ve kurak ay sayısının yerine geçer; mevsim çakışmasını kendiliğinden
   tutar. `uretim/su/akim.py`'nin aylık PE'sini kaydetmesi gerekir.
2. **Sıcaklık göstergeleri:** LGPt5, LGPt10, TS0, TS10, don indeksi; günlük en yüksek ve en düşüğün tahmini için
   `gunlukHazirla`'nın Python'a taşınması.
3. **Beş ya da altı ekin grubu** ve her yer için en uygunu; kartta "en uygun ekin" ve "yılda kaç ürün".
4. **WRB'den toprak nitelikleri tablosu** ve GAEZ'in toprak puanı formülü; sabit sıra puanının yerine.
5. **Islaklık kısıtları** (GAEZ 'b', 'c', 'd' tabloları) ve **don** ('e').
6. **Eğim** yüzdeye ve GAEZ sınıflarına, Fournier ile.
7. **Sulama:** debiye bağlı su miktarı, kurak kapalı havzada tuzlanma cezası.
8. **Doğrulama:** Dünyam için gözlem yok. 3 Aralık'taki yol yine geçerli: aynı kod Gerçek Dünya atlasının verisinde
   (`gercek-dunya` dalı) koşulup GAEZ ve gözlenen tarım alanıyla karşılaştırılır, sonra Dünyam'a uygulanır.

Sahibinin karar vermesi gerekenler:
- **Girdi düzeyi:** Dünyam'ın tarımı geleneksel mi (gübresiz, elle, hayvan gücü), karışık mı, modern mi? Sonucu en
  çok değiştiren tek seçim bu.
- **Gösterim:** tek "verimlilik" puanı mı kalsın, yoksa ekin grubuna göre ayrı haritalar ve "en uygun ekin" de mi olsun?
- **Yıllar arası değişkenlik:** motor yıl üretmediği için ya vekil bir ceza ya da hiç; vekil kurgudur, ölçüm değil.

## Kaynaklar

- Fischer, G. vd. 2021. *Global Agro-Ecological Zones v4: Model documentation.* FAO, Roma.
  [doi:10.4060/cb4744en](https://doi.org/10.4060/cb4744en),
  [FAO deposu](https://openknowledge.fao.org/server/api/core/bitstreams/6b7b9b4a-dbac-4af4-a2cb-26aff33a30e5/content)
- Zabel, F., Putzenlechner, B., Mauser, W. 2014. Global agricultural land resources. *PLOS ONE* 9(9): e107522.
  [PMC4167994](https://pmc.ncbi.nlm.nih.gov/articles/PMC4167994/)
- Ramankutty, N. vd. 2002. The global distribution of cultivable lands. *Global Ecology and Biogeography* 11: 377-392.
  [Wiley](https://onlinelibrary.wiley.com/doi/10.1046/j.1466-822x.2002.00294.x) (tam metni okuyamadım),
  [SAGE veri sayfası](https://sage.nelson.wisc.edu/data-and-models/atlas-of-the-biosphere/mapping-the-biosphere/land-use/suitability-for-agriculture)
- FAO arazi değerlendirme belgeleri: [x5648e](https://www.fao.org/3/x5648e/x5648e05.htm),
  [t0715e](https://www.fao.org/4/t0715e/t0715e06.htm); büyüme sezonu tanımı [t0732e](https://www.fao.org/4/t0732e/T0732E05.htm)
- Schlenker, W., Roberts, M. J. 2009. Nonlinear temperature effects indicate severe damages to U.S. crop yields
  under climate change. *PNAS.* [PMC2747166](https://pmc.ncbi.nlm.nih.gov/articles/PMC2747166)
- Peng, S. vd. 2004. Rice yields decline with higher night temperature from global warming. *PNAS.*
  [PMC454199](https://pmc.ncbi.nlm.nih.gov/articles/PMC454199)
- Çiçeklenmede sıcak stresi: [PMC10721465](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10721465/),
  [PMC9834771](https://pmc.ncbi.nlm.nih.gov/articles/PMC9834771/); kardinal sıcaklıklar
  [PMC7581754 Tablo 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581754/table/Tab3), [FAO w5183e](https://www.fao.org/3/w5183e/w5183e08.htm)
- Vernalizasyon ve gün uzunluğu: [CSIRO CP22213](https://www.publish.csiro.au/CP/fulltext/CP22213),
  [Distelfeld 2009](https://dubcovskylab.ucdavis.edu/sites/default/files/papers_PDFs/Distelfeld_2009_Current-Opinion-in-Plant-Biology_1.pdf)
- Kışlık buğday ve kar: [Tarım ve Gıda Kanada A54-8](https://publications.gc.ca/collections/collection_2021/aac-aafc/A54-8-1984-10-eng.pdf),
  [Aase ve Siddoway](https://agris.fao.org/search/en/records/65dfbe1663b8185d9cae7429),
  [Minnesota Üniversitesi](https://extension.umn.edu/planting-small-grains/plant-winter-hardy-adapted-varieties)
- Büyüme mevsimi: [Britannica](https://www.britannica.com/topic/growing-season)
- Tuzluluk: [FAO Sulama ve Drenaj 29](https://www.fao.org/3/t0234e/T0234E03.htm), [FAO y4263e](https://www.fao.org/3/Y4263E/y4263e0e.htm);
  sodik toprak [FAO x5871e](https://www.fao.org/3/x5871e/x5871e05.htm), [Oregon Eyalet Üniversitesi PNW 601](https://extension.oregonstate.edu/catalog/pnw-601-managing-salt-affected-soils-crop-production);
  küresel kapsam [Dünya Bankası](https://documents1.worldbank.org/curated/en/641121576064837061/pdf/Salt-of-the-Earth-Quantifying-the-Impact-of-Water-Salinity-on-Global-Agricultural-Productivity.pdf),
  [Springer bölümü](https://link.springer.com/chapter/10.1007/978-3-319-96190-3_2)
- Asit toprak: [Batı Avustralya DPIRD](https://agric.wa.gov.au/soil-acidity/effects-soil-acidity?nopaging=1),
  [USAID](https://pdf.usaid.gov/pdf_docs/Pnabm408.pdf); Andosol fosfor tutma [JIRCAS JARQ 47-4](https://www.jircas.go.jp/sites/default/files/publication/jarq/47-04-02_0.pdf),
  [PMC6202954](https://pmc.ncbi.nlm.nih.gov/articles/PMC6202954)
- Su basması: Manik vd. 2019, [Frontiers in Plant Science](https://www.frontiersin.org/articles/10.3389/fpls.2019.00140/full),
  [PMC6379354](https://pmc.ncbi.nlm.nih.gov/articles/PMC6379354)
- Erozyon: [FAO USLE](https://www.fao.org/3/T1765E/T1765E0E.Htm), [Ontario USLE](https://www.ontario.ca/page/universal-soil-loss-equation)
- Yüksek rakım tarımı: [PMC4426421](https://pmc.ncbi.nlm.nih.gov/articles/PMC4426421),
  [ANU](https://openresearch-repository.anu.edu.au/entities/publication/70df2295-90a5-4051-9161-44f04c4f386d/full),
  [Science News](https://www.sciencenews.org/article/barley-elevated-central-asian-farmers-roof-world)
- Işınım ve verim: [Wageningen](https://edepot.wur.nl/218548), [Cambridge, Experimental Agriculture](https://www.cambridge.org/core/journals/experimental-agriculture/article/radiation-and-crops/172A2B6C1ACFD66EA0EBF5EB27596A79)
- Zararlılar: Oerke 2006, [Journal of Agricultural Science](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/AD61661AD6D503577B3E73F2787FE7B2/S0021859605005708a.pdf/crop_losses_to_pests.pdf),
  [IITA](https://biblio.iita.org/documents/S17InbkMahukuIntegratedNothomNodev.pdf-c0865ff5c4e6167b49b3cded94267130.pdf)
- Çeçe sineği: [FAO y5342e](https://www.fao.org/4/y5342e/y5342e06.htm), [PMC7904224](https://pmc.ncbi.nlm.nih.gov/articles/PMC7904224),
  [PMC2910741](https://pmc.ncbi.nlm.nih.gov/articles/PMC2910741)
- Çekilme tarımı ve Nil: [UNESCO](https://unesdoc.unesco.org/ark:/48223/pf0000382778),
  [Penn State](https://courses.ems.psu.edu/earth111/node/823)
- Yağış değişkenliği: [PMC3479692](https://pmc.ncbi.nlm.nih.gov/articles/PMC3479692),
  [Nature Climate Change s41558-018-0081-5](https://doi.org/10.1038/s41558-018-0081-5),
  [Sahel ekim riski arXiv 2106.12571](https://arxiv.org/pdf/2106.12571)

## Sonrası (5 Aralık)

Sahibinin kararları: teknoloji 16-17. yüzyıl, harita ve kartta en uygun ekin (ikinci ve üçüncüsüyle), yıllar arası
değişkenlik yok. Uygulanan model `uretim/tarim/README.md` → "5 Aralık: ekin modeli"; bu belgedeki 1, 2, 3, 4, 5 ve 6. çıkarımlar
uygulandı (sulamanın debiyle sınırlanması ve tuzlanma uygulanmadı). Ek kaynaklar: FAO EcoCrop veritabanı
([openclim/ecocrop](https://github.com/OpenCLIM/ecocrop) kopyası), Recocrop öldürücü sıcaklık rampası
([CRAN](https://cran.r-project.org/web/packages/Recocrop/refman/Recocrop.html)), FAO 29 tuz tablosu, çok yıllıkların
kış dayanımı (zeytin [Plants 2022](https://dx.doi.org/10.3390/plants11101367), üzüm
[Texas A&M](https://aggie-horticulture.tamu.edu/wp-content/uploads/sites/13/2018/06/Grapevine-Cold-Hardiness.pdf), hurma
[FAO Zaid ve de Wet](https://www.fao.org/3/y4360e/y4360e08.htm) ve [NT DAF](https://daf.nt.gov.au/__data/assets/pdf_file/0008/232946/686.pdf),
muz [NSW DPI](https://www.dpi.nsw.gov.au/__data/assets/pdf_file/0006/119751/bananas-temperature-response.pdf)), zeytinin
kış serinliği ([Frontiers 2017](https://www.frontiersin.org/articles/10.3389/fpls.2017.01830)), WorldClim 2.1 (sınama).
