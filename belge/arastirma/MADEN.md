# Maden yatakları: araştırma (17 Aralık)

Sahibi: "Mineral ve maden katmanı yapmayı düşünüyorum. İkisini ayrı mı yapsak birlikte mi yapsak? Olsa nasıl olur?
Öncelikle gerçek dünya madenlerinin nasıl oluştuğunu öğrenmek istiyorum", sonra "Araştırmanı yap o zaman. Detaylı, her
zamanki gibi detaylı, farklı kaynaklardan, karşılaştırmalı, gerekecek her konuyu, sonra da dokümanli olacak şekilde."

Bu belge yalnız araştırmadır; kod ve veri değişmedi. Amacı dört soruyu bir yerde cevaplamak: gerçek Dünya'da maden
yatakları nasıl ve nerede oluşur; kaynaklar nerede ayrışır; Dünyam'ın mevcut katmanlarından hangileri bu koşulları
taşıyor, hangileri eksik; katman nasıl kurulur ve gerçek Dünya'da nasıl sınanır. Kaynaklar sonda numaralı; metinde
[n] diye anılır. Bu oturumda kaynakla doğrulanmayan, genel bilgiye dayanan cümleler **(doğrulanmadı)** diye işaretli.

## 0. Özet

- **Tek katman: "Maden yatakları".** Mineral ayrı katman olursa Kaya katmanını tekrar eder (kaya zaten mineral
  topluluğudur). Mineraller yatağın kartında yazar (örnek: "kalkopirit, molibdenit; yan kayada serisit, kil").
- **Yatak bir süreç zincirinin ürünüdür:** kaynak (metal nereden), taşıyıcı (magma, sıcak su, tuzlu su, nehir, yeraltı
  suyu), yol (fay, geçirgen katman), tuzak (kimyasal ya da fiziksel çökelme yeri) ve korunma (sonra aşınmadan kurtulmak)
  [3][4][22]. Dünyam'da kaynak ve yolu tektonik hikâye, tuzağın bir kısmını kaya, yüzey süreçlerini iklim, su, buzul verir.
- **Dünyam'ın elindeki ve elinde olmayan:** il bazında tektonik ortam ve yaş (hikâyeden, `data/kaya.json`), kaya grubu,
  bugünkü iklim, nehir ağı, buzul örtüsü var. Eksik olanlar: illerin yapılandırılmış ortam ve yaş alanı (şimdi düz metin),
  aşınma derinliği, geçmiş iklim (laterit ve kömür için), fay ağı.
- **Yöntem:** Dünyam'da bilinen yatak yok. Bu durumda literatürün önerdiği yol bilgiye dayalı (uzman kuralı, bulanık
  mantık) olasılık haritasıdır, veriye dayalı (ağırlıklı kanıt, makine öğrenmesi) değil [44][45]. Kurallar gerçek
  Dünya'da (USGS MRDS noktaları ve GLiM) sınanabilir.
- **Kesinlik sınırı:** hangi ilde hangi yatak türünün olası olduğu kuralla çıkar. Tek tek yatakların yeri ise ancak
  olasılıktan örneklenir, yani VARSAYIMdır. Bunu göstermek ya da göstermemek sahibinin kararıdır (§10).

## 1. Kavramlar

**Mineral:** belirli kimyası ve kristal yapısı olan doğal katı (kuvars, kalkopirit, kasiterit). Her kaya mineral
topluluğudur. **Cevher:** bir metali ya da maddeyi o çağın tekniğiyle ve kârla çıkarılabilecek kadar yoğun taşıyan
kaya. Cevherlik ekonomik bir tanımdır: aynı kaya 1600'de cevher değil, 1950'de cevher olabilir (porfiri bakır, §8).
**Yatak:** cevherin sınırlı bir kütlesi. **Maden ili / kuşağı:** aynı süreçle oluşmuş yatak kümesi. **Zuhur:** ekonomik
olduğu bilinmeyen belirti.

**Yoğunlaşma katsayısı:** işletilebilir tenör ÷ kabuktaki ortalama bolluk. Kaynaklar sayıda ayrışıyor: bir ders kitabı
bakırda kabuk 40 ppm, işletilebilir %1 (10.000 ppm), katsayı 250; altında kabuk 0,003 ppm, işletilebilir 6 ppm, katsayı
2.000 veriyor [27]; bir başka ders notu bakırda %0,006 kabuk, %0,5 asgari tenör, katsayı 80 diyor [28]. Fark hem kabuk
değerinden hem "işletilebilir" eşiğinden; sonuç değişmiyor: yatak, bir elementin kabuk ortalamasının yüzlerce ile
binlerce katına toplandığı nadir bir yerdir ve bu toplanma ancak belirli süreçlerle olur. Bu yüzden yatak haritası
kaya haritasının bir türevi değil, süreç haritasıdır.

**Ayrı katman mı birlikte mi:** Önerim birlikte, tek katman. Gerekçe: (1) "mineral" katmanı ya kayanın mineral bileşimini
gösterir (Kaya katmanının tekrarı) ya da cevher minerallerini gösterir (o da yatağın kendisi). (2) Gerçek Dünya'daki
ulusal haritalar da ayrımı böyle yapar: jeoloji haritası ve maden (metalojeni) haritası (doğrulanmadı: genel uygulama).
Endüstriyel mineraller (tuz, alçı, kaolen, fosfat) ve enerji (kömür) aynı katmanda ayrı aile olarak durabilir.

## 2. Süreç aileleri

Ders kitapları ve USGS model dizisi aynı dört aileyi ayırır [1][5][6]; Groves ve Bierlein 2007 bunu "maden sistemleri"
hiyerarşisine bağlar [3]. Tabloda her aile, Dünyam'da hangi bilgiyle kurulabileceğiyle birlikte:

| aile | süreç | başlıca türler | belirleyen | Dünyam'da girdi |
|---|---|---|---|---|
| Magmatik | metal magma içinde ayrışır: sülfür sıvısı, kromit katmanı, kristallenme kalıntısı | Ni-Cu-PGE (Norilsk), kromit (ofiyolit, katmanlı sokulum), karbonatit NTE, kimberlit elmas, pegmatit | manto erimesi, sokulum türü, kabuk kirlenmesi | tektonik olay (tuzak, ofiyolit, yarık, granit), kaya grubu |
| Hidrotermal | sıcak su metali çözer, fay ya da tepkimeli kayada bırakır | porfiri, epitermal, skarn, VMS, orojenik altın, granit Sn-W, IOCG | magma ya da metamorfizma, geçirgen yol, kimyasal tuzak | yay, ofiyolit, granit, orojen yaşı, kireçtaşı varlığı |
| Tortul (havza) | deniz ya da havza suyu metali taşır, tortulda bırakır | SEDEX ve MVT kurşun-çinko, tortul bakır (Kupferschiefer), BIF demir, evaporit, fosforit, kömür | havza türü, iklim (kurak, nemli), redoks sınırı | hikâyedeki havza ve tuz olayları, ön ülke havzaları |
| Yüzey (artık ve plaser) | ayrışma çözünenleri götürür, kalanı yoğunlaşır; ya da su ağır taneyi ayıklar | boksit, nikel lateriti, süperjen bakır zenginleşmesi, plaser altın ve kalay, ağır mineral kumu, bataklık demiri | bugünkü (ve geçmiş) iklim, rölyef, drenaj, akış | Köppen, yağış, eğim, nehir ağı, buzul örtüsü, kaynak kaya |

Ailelerin birbirine bağlı olduğunu unutmamak gerek: plaserin kaynağı bir hidrotermal yataktır, süperjen zenginleşme bir
porfiriyi işler, Norilsk'in sülfürü kısmen havzadaki evaporitten gelir [11]. Katmanın kuralları da zincirlenmeli.

## 3. Yatak türleri, tek tek

Her tür için: nerede oluşur, neye bağlıdır, kaynaklar nerede ayrışır, Dünyam'daki karşılığı. Tenör ve tonaj aralıkları
Cox ve Singer 1986'nın modellerinden ve güncel USGS modellerinden gelir [1][2].

### 3.1 Dalma ve volkan yayı sistemleri

**Porfiri Cu-Mo-Au.** Dalma zonları üstündeki magmatik yayların imzası; azınlığı çarpışma sonrası [7]. Bakırın dünya
arzının ~%75'i (Sillitoe [7]'den aktaran bir özet) ya da ~%60'ı (USGS [8]); kaynaklar ayrışıyor, ikisi de en büyük
bakır kaynağı diyor. Ömür 100 bin yıl ile birkaç milyon yıl; kuşaklar 10 milyon yıl ve üstü etkin kalabilir [7].
Birkaç km derinlikte oluşur (Yanites ve Kesler: ~2 km [17]); bu yüzden **korunma** ana denetimdir: Kesler ve Wilkinson
porfiri yaşlarının gençlere yığıldığını ve bunun oluşum değil korunma etkisi olduğunu gösterir [16]; Yanites ve Kesler
iklimin aşınma hızıyla bu korunmayı yönettiğini savunur (hızlı aşınan nemli yaylarda yatak daha az kalır) [17].
Dünyam: **Doğu Yay Dağları** (60 MYÖ'den beri, il 20), **Sarı yayı** (14 MYÖ, il 29), **Ada yayı** volkanları (10 MYÖ,
il 32'nin güneyi), Mor dalmalarının yay kalıntısı Şerit Yaylası (240 ve 170 MYÖ, il 14; yaşlı, korunma düşük), Orta yay
kökü (380 MYÖ, il 4; porfiri büyük olasılıkla aşınmış, kökte skarn ve granit ilişkili damar kalır).

**Epitermal Au-Ag (yüksek ve düşük sülfidasyon).** Porfirinin sığ (yüzeye yakın) uç üyesi [10]. Çok sığ oluştuğu için
yaşlı olanlar aşınır; yüksek sülfidasyon yataklarının genç volkanik alanlarda toplanması büyük ölçüde korunmadır
(Arribas 1995, [10]'da aktarılan). Dünyam: genç yaylar (Ada, Sarı, Doğu Yay). 60 MYÖ'lik Doğu Yay'da yalnız genç
kesimler. Tarihsel önemi yüksek: gümüş ve altın damarları yüzeyde görünür ve 16. yüzyılda işlenebilirdi (§8).

**Skarn.** Magma kireçtaşına (karbonata) sokulduğunda temas zonunda oluşur; baskın metale göre yedi tür: Fe, Au, Cu, Zn,
W, Sn, Mo [9]. Türü sokulumun kimyası belirler [9]. Kural basit ve Dünyam'da kurulabilir: **granit ya da yay sokulumu +
kireçtaşı ya da mermer bitişikliği**. Dünyam'da adaylar: Mavi Dağlar (420 MYÖ granitleri, varsayılan kireçtaşı; kaya
README'deki VARSAYIM'a bağlı), Mor Sıradağları (155 MYÖ kireçtaşı + yay), Ata kenarı tortulları (600 MYÖ kireçtaşı +
1750 MYÖ granitler: yaş sırası ters, granit kireçtaşından yaşlı, skarn olmaz), Köz kıvrım kuşağı ile Köz Masifleri
sınırı (300 MYÖ granit, kireçtaşı varsa).

**VMS (volkanojenik masif sülfür) Cu-Zn-Pb-Au-Ag.** Deniz tabanında, volkanik kayada sıcak su çıkışlarından. Eski ad
dizisi Cyprus (bazik, ofiyolit), Besshi (bazik + kırıntılı), Kuroko (felsik yay); USGS 2009 bunu yan kaya litolojisine
dayalı şemaya çevirdi (felsik, bimodal bazik, bazik), beşli şema da var (Cyprus, Besshi, Noranda, Kuroko, Bathurst)
[12][13]. Ayrışma terminolojide, süreçte değil. Dünyam: **ofiyolitler** (Ata 490 MYÖ Mavi batı yamacı; Köz 335 MYÖ;
Yeni Mor 70 MYÖ Mor güney yamacı) Cyprus türü; **Yeşiltaş kuşakları** (3000 MYÖ, kalkanların içinde) Noranda türü;
yay volkanları Kuroko türü. Kıbrıs'ın kendisi, bakırın adını aldığı yer, ofiyolit VMS'idir (doğrulanmadı: etimoloji
genel bilgi).

### 3.2 Orojen (dağ kuşağı) sistemleri

**Orojenik altın.** Yığışım ve çarpışma orojenlerinde, sıkışma ya da yanal sıkışma sırasında, kuvars damarlarında;
15-20 km'den yüzeye kadar geniş derinlik aralığı; en sık düşük-orta yeşil şist fasiyesinde; 3 milyar yılı aşkın süre
boyunca oluşmuş; ana yan kayalar Prekambriyen yeşiltaş kuşakları ve yığışım tortul kuşakları [14][15]. **Ayrışma:**
altının kaynağı tartışmalı: metamorfik (çoğunluk), magmatik, hatta manto [15]. Dünyam'ın kuralı için fark etmez: ortam
ve fasiyes tutarlı. Dünyam: **Yeşiltaş kuşakları** (hikâye açıkça "altın ve demir yatakları" diyor), **yeşil şist**
kaya grubu (14) ve ikinci kayası, Köz kıvrım kuşağı (320 MYÖ), Mavi Dağlar, Ulu Dağlar (1100 MYÖ, derin aşınmış:
yüksek fasiyes, daha az). Orojenik altın büyük plaser alanlarının kaynağıdır (§3.5).

**Granit ilişkili Sn-W.** Peralüminli (tortul kökenli) granitlerin tepesinde, greisen ve damarlarda; Cornwall'ın Variscan
(Erken Permiyen, ~280 MYÖ) Cornubian batolitinde tungsten daha yaşlı muskovitli granitlere, kalay daha genç turmalinli
granitlere bağlı [29]. "S tipi" adlandırması bu kaynaklarda geçmiyor; peralüminli ve tortul yan kaya tutarlı ama bu
benim çıkarımım. Dünyam: **Köz Masifleri** (300 MYÖ Köz granitleri, il 26) Cornwall'ın neredeyse aynı yaşta ve aynı
orojen türündeki karşılığı (Köz orojeni 320 MYÖ, Variscan analoğu). Mavi granitleri (420 MYÖ) ve Ulu granitleri
(1080 MYÖ) ikinci derecede. Kalay tarihsel önemde büyük: tunç için gerekli ve plaser olarak (dere kalayı) yüzeyde toplanır.

**Nadir element pegmatitleri (LCT: Li, Cs, Ta).** Sıkışma (orojen) ortamında, çoğu kez dalmış kıta kabuğunun
erimesiyle; NYF ailesi alkali A tipi granitlerden [33]. Černý sınıflaması en yaygını ama derinlik bilgisi istediği için
eleştiriliyor [33]. Dünyam: Köz Masifleri, Mavi ve Ulu granitleri. 16-17. yüzyılda lityumun değeri yok; mika ve değerli
taş (beril, turmalin) için önemli.

**Orojen kenarı MVT Pb-Zn.** §3.3'te.

### 3.3 Havza sistemleri

**Tortul barındırılan Pb-Zn: SEDEX (kırıntılı baskın) ve MVT.** Leach vd. 2010 ikiye ayırır: kırıntılı baskın (eski
SEDEX) edilgen kenar, yay ardı, kıta yarığı ve çökme havzalarında; MVT platform karbonatlarında, çoğu edilgen kenar
dizisinde [18]. MVT'ler havza kenarında, orojenik ön ülkelerde ya da bindirme kuşaklarında yer alır; cevher sıvısı
buharlaşmış deniz suyu, büyük tektonik olaylarla sürülür [19]. En bol olduğu dönem Pangea'nın son birleşmesi (Devoniyen
ile Karbonifer) [18]; Groves vd. 2005 de MVT'yi süper kıta toplanmasına bağlar [4]. **Ayrışma:** iki türün sınırı bazı
yataklarda "oldukça öznel" [20]. Dünyam: MVT için **kireçtaşı + yakın orojen + tuz** üçlüsü: Mor Ön Ovası ve Mor
Sıradağları'nın 155 MYÖ kireçtaşı platformu (Mor çarpışması sürüyor), Sarı Ön Havzası (Zagros benzeri, tuzlu), Ata
kenarı kireçtaşları (Mavi orojeni 430 MYÖ önünde). SEDEX için yarık ve çökme havzaları: Batı kıyısı (195 MYÖ yarık,
180 MYÖ organik çamur), Kum Havzası.

**Tortul bakır (Kupferschiefer, Afrika Bakır Kuşağı).** Bakırın ikinci büyük kaynağı; bakırlarının ~%73'ü iki havzada
(Orta Afrika ve Permiyen Kupferschiefer) [21]. Reçete: kızıl kumtaşı (oksitli, bakır taşıyan su) + üstünde organikçe
zengin indirgen şeyl ya da karbonat (redoks sınırı) + evaporit (tuzlu sıvı, tuz kubbeleri) [21][23][24]. Dünyam'da
reçetenin üç parçası da hikâyede yan yana var: **280 MYÖ kızıl kumtaşı ve tuz gölleri** (Şerit Yaylası ve Köz ön ülke
havzası çevresi), **205 MYÖ kalın tuz**, **180 MYÖ tuz ve organik çamur** (Batı kıyısı). Kaya grubu 10 "Kızıl kumtaşı
ve kaya tuzu" doğrudan bu reçetenin yan kayası. Mansfeld (Kupferschiefer) 16. yüzyıl Avrupa'sının ana bakır kaynağıydı
[39]; bu yüzden tarihsel önemi de yüksek.

**Bantlı demir oluşumu (BIF).** Üç tür: Algoma (çoğu Arkeen, etkin tektonik ortam, volkanik kuşaklarla), Superior
(Arkeen ile Paleoproterozoyik, duraylı platform), Rapitan (Neoproterozoyik, Kartopu Dünya buzullaşmalarıyla birlikte,
çoğu Sturtian) [25][26]. Rapitan'ın oluşumu tartışmalı: tamamen buzla kaplı mı kısmen mi (2024 çalışması kısmen
kaplı okyanusun da aynı dağılımı verdiğini savunuyor) [26]. Dünyam: hikâye **3000 MYÖ Yeşiltaş "altın ve demir
yatakları"** diyor: Algoma türü, doğrudan hikâyeden. **700 ve 640 MYÖ buzullaşmaları** Rapitan türü için zemin; ama
Superior türü (büyük demir havzaları: Hamersley, Lake Superior) için oksijenlenme tarihi gerekir ve bu hikâyede yok.
Sahibinin kararı (§10).

**Evaporit (kaya tuzu, potas, alçı).** Kapalı ya da kısıtlı havzada buharlaşma girdiyi aşınca; sıra alçı, halit, en son
potas [30]. Kurak iklim kuşağında (Köppen BW) kıyıda ve iç havzada; büyük eski tuz havzaları için ya iç denizler (sera
iklimi) ya da kıtaların yakınlaşması, yani çarpışma dikişinin ya da açılan yarığın deniz seviyesinin altına düşüp
yalıtılması gerekir [31]. Evaporit için belirli bir enlem kuşağı veren kaynak bulamadım; kurak kuşakla ilişkisi genel
bilgi. Dünyam'da iki ayrı tuz kaynağı var: **(a) eski tuz**: hikâyedeki 280, 205, 180, 125 MYÖ olayları, kaya grubu 10
ve "Batı Körfezi tuzları" (il 23); Sarı Sıradağları'nda Zagros gibi tuz domları; **(b) bugünkü tuz**: kurak iklimde tuz
gölleri ve kapalı çukurlar (`su.json` `tuz`, kaya yüzey türü "Göl ve tuzla çökeli"). İkisi de tarihsel olarak çok
değerli (Wieliczka [39]).

**Fosforit.** Güçlü kıyı yükselimi (upwelling) olan kıta kenarlarında; bugünkü örnekler Peru-Şili ve Namibya, doğu sınır
akıntısıyla; Geç Kretase-Eosen Tetis fosforit kuşağı Doğu Akdeniz'den Kuzey Afrika'ya [34]. Dünyam: **bugünkü** yükselim
akıntı alanından hesaplanabilir (`uretim/iklim/akinti_alan.py`, Ekman); ama fosforit eski bir kenarda oluşup sonra
karaya çıkar, bugünkü akıntı yalnız bugünkü kıyı için doğrudur. Hikâyede fosfat olayı yok. Düşük öncelik.

**Kömür.** Turba bataklığı; denetimler iklim (yağış, akış, buharlaşma dengesi; nemli tropik), havza çökmesi (ön ülke
havzaları) ve yerel su düzeni; tek baskın etken yok [32]. Kurak geçiş (mevsimsellik) iç bataklıklarda kömür kalitesini
değiştirir [32]. Dünyam: hikâye açık: **305 MYÖ Köz ön ülke havzasında kömür bataklıkları** (il 25, grup 8 "kumtaşı,
şeyl, kömür"). Bu Avrupa ve Kuzey Amerika'nın Pennsylvaniyen kömür havzalarının tam karşılığı (aynı yaş, aynı ortam).
Başka kömür olayı yok; genç linyit (çarpışma önü havzaları, göl havzaları) varsayım olur.

**Petrol ve gaz.** Kaynak kaya (organik çamur), olgunlaşma (gömülme), rezervuar, örtü (tuz ideal) gerekir (doğrulanmadı:
petrol sistemi genel bilgi). Dünyam: **180 MYÖ Batı kıyı havzalarında tuz ve organik çamur** hikâyede kaynak ve örtüyü
birlikte veriyor; Sarı Ön Havzası (Zagros benzeri) ikinci aday. 16-17. yüzyılda yalnız yüzey sızıntısı (zift, katran)
olarak işlenirdi. Sahibinin kararı (§10).

### 3.4 Manto ve sıcak nokta sistemleri

**Magmatik Ni-Cu-PGE.** Norilsk Sibirya Tuzakları içinde bir paleo yarıkta; cevherli sokulumlar argilit, evaporit ve
kömür dizilerine, büyük bir kabuk ötesi fayın yakınında sokulmuş [11]. 5-7 km kalınlığındaki tortul örtüdeki evaporit
ve bakır, magmaya kükürt ve metal katmış olabilir [11]. **Ayrışma:** kapalı sistem (sülfür ara haznede birikir) ile açık
sistem (magma akarken kükürt alır) modelleri yarışıyor; bir görüş tuzak magmasının kendisinin büyük yatak üretmediğini,
önceki sülfürleri harekete geçirdiğini savunur [11]. Kural için ortak payda: **taşkın bazaltı + altta kükürtlü tortul
(evaporit, kömür) + derin fay**. Dünyam: **Tuzak Çanağı** (252 MYÖ Kuzey Tuzakları, Kır Çekirdeği üstünde, il 10)
Norilsk'in yaşta da (Sibirya Tuzakları ~252 MYÖ, doğrulanmadı: genel bilgi) tam karşılığı. Ama alttaki tortul
reçetenin parçası; hikâye Kır Çekirdeği'nin üstünde tuz ya da kömür anmıyor. VARSAYIM ya da sahibinin kararı.
**Kızıl Basamaklar** (66 MYÖ, Deccan benzeri, il 19) altında Kızıl Kalkan var, tortul yok: düşük olasılık.

**Kromit.** İki tür: tabakalı (katmanlı sokulumlarda, Bushveld; kabuk magma odası) ve podiform (ofiyolitlerde, manto
kanallarında, eriyik ile kaya tepkimesi) [35]. Dünyam'da katmanlı sokulum olayı yok; **ofiyolitler** (Ata, Köz, Yeni Mor;
kaya grubu 15 serpantinit ve peridotit) podiform kromit verir. Türkiye'nin kromiti de ofiyolitlerde (doğrulanmadı).

**Karbonatit NTE ve alkali sokulumlar.** Neredeyse yalnız kıta içi yarıklarda; kalkan, kraton ve kristalin bloklarda;
ayrıca çarpışma sırası ve sonrası ortamlarda [36]. Dünyam: Derin Göl Yarığı (30 MYÖ, kalkanlar arasında, il 13),
Güneydoğu Kanalı yarığı (22 MYÖ), Ata yarığı (800-720 MYÖ). 16-17. yüzyılda değeri yok.

**Kimberlit ve elmas.** Clifford kuralı: elmaslı kimberlitler Arkeen (2,5 milyar yıldan yaşlı) kratonların en yaşlı
kesimlerinde; açıklaması 200 km'ye inen kraton kökü (elmas kararlılık alanı) [37]. İstisnalar var (1-2,5 milyar yıllık
bazı alanlar, kraton kenarındaki lamproitler) [37]. Dünyam: **Ak Kalkan** (3400 MYÖ), **Boz Kalkan** (3100 MYÖ), **Kızıl
Kalkan** (2900 MYÖ), **Kır Çekirdeği**. Kimberlitin kendisi küçük boru, haritada nokta; ama aşınınca elmas nehirle
taşınır (plaser elmas, §3.5), tarihsel olarak işlenen de buydu (Hindistan, Brezilya; doğrulanmadı).

**IOCG (demir oksit bakır altın).** Olympic Dam; sıkışmadan genişlemeye dönen rejim, iki modlu magmatizma; Olympic Dam
orojen sonrası genişleme (eski adıyla "anorojenik") ya da yay ardı (tartışmalı) [38]. Dünyam'da karşılığı belirsiz:
1750 MYÖ Kaynak granit sokulumları ya da 1950 MYÖ Boz yayı ardı. Düşük güven; atlanabilir.

### 3.5 Yüzey sistemleri (bugünkü iklim ve yer şekliyle hesaplanabilen)

Bu aile Dünyam için en sağlam olanı: girdileri (iklim, eğim, su ağı, buzul) atlasın içinde ve gerçek Dünya'da aynı
kuralla sınanabilir.

**Boksit (alüminyum).** Uzun süreli kimyasal ayrışma; yüksek sıcaklık, yoğun ve kurak dönemle değişen yağış [41];
yüksek drenaj, az fiziksel aşınma, düşük rölyef [42]. Drenaj belirleyici: zayıf drenaj kalın saprolit, iyi drenaj kalın
boksit verir (Valeton 1994) [40]; rölyef çok yarılmışsa boksit katmanı neredeyse oluşmaz (Fouta Djallon) [43]. Bárdossy
ve Aleva 1990'ın yağış eşiğini kaynakla doğrulayamadım; sık geçen "yıllık 1200 mm üstü" sayısı **doğrulanmadı**.
Dünyam: Köppen Aw/Am/Af + düşük eğim + iyi drenaj (yüksek düzlük, plato kenarı) + alüminyumca zengin ana kaya (bazalt,
granit, gnays; kireçtaşı üstündeki karst boksiti ayrı tür). **Güney kubbesi** (15 MYÖ tropik plato) ve **Kızıl
Basamaklar** (66 MYÖ taşkın bazaltı, Deccan benzeri) doğrudan hikâyede. Tarihsel değeri yok (alüminyum 19. yüzyıl;
doğrulanmadı) ama laterit demiri olarak kullanılırdı (Hindistan'da laterit yapı taşı; doğrulanmadı).

**Nikel lateriti.** Ultrabazik (çoğu serpantinleşmiş) kayanın sıcak nemli iklimde yerinde ayrışması; profil üstte limonit
(Ni goethitte, %0,5-2), altta saprolit (Ni hidrus Mg silikatlarda, %2-4) [46][47]. Denetimler: ana kaya, tektonik ortam,
ayrışmanın tektonik etkinliğe göre yaşı, iklim, topografya; aşınmaya çok duyarlı olduğu için korunanlar genç [46].
Dünyam: **ofiyolit (grup 15) × tropik iklim × düşük-orta eğim**. Ofiyolitlerin çoğu (Mavi, Köz, Mor güney yamacı)
tropikte mi, hesapla bakılmalı.

**Süperjen bakır zenginleşmesi.** Yüzeye yakın sülfür yükseltgenir, bakır aşağı taşınır, yeraltı su tablasında kalkosin
örtüsü olarak çöker; üstte demirli "yıkanmış şapka" (gossan) kalır [48]. Su tablası alçaldıkça örtü aşağı iner
(Escondida) [48]. Yağış gerekir ama aşırı yağış örtüyü aşındırır; Atacama'da zenginleşmenin hiper kuraklıkla
(~14 MYÖ) durduğu görüşü ile 240-80 bin yıl öncesine kadar sürdüğü görüşü tartışmalı [48][49]. Dünyam: **porfiri
olasılığı × yarı kurak ve kurak iklim (BS, BW) × düşük aşınma**. Tarihsel önemi büyük: Avrupa ve Anadolu'da önce
yükseltgenmiş ve zenginleşmiş üst zon işlenirdi (doğrulanmadı: genel bilgi).

**Plaser (altın, kalay, elmas, ağır mineral).** Ayrışma gangı çözüp uzaklaştırır, ağır tane yerinde kalır ya da
nehirle taşınıp yatak pürüzlülüğü olan yerlerde birikir [50]. Klondike plaserleri büyük ölçüde örgülü dere çakılları;
güney Yukon'u kazıyan buz örtüsünden korunmuş oldukları için zengin [50]. Buzun ilerlediği yerde buzullaşma plaseri
gömer, aşındırır ya da buz çökeline katar; buzlar arası dönemlerde nehir yarılması yeniden yoğunlaştırır [50].
Dünyam: **kaynak (orojenik altın, granit Sn, kimberlit olasılığı yukarı havzada) × nehir ağı (`su.json`, akım) ×
eğimin azaldığı yer (dağdan ovaya çıkış, iç büküm) × son buzul örtüsünün DIŞI** (`uretim/buzul/_izler.npz`). Kıyı
ağır mineral kumu (ilmenit, zirkon, monazit) için dalga enerjisi ve kumsal gerekir; düşük öncelik.

**Bataklık demiri.** Demirli yeraltı suyu yüzeyde (kaynak, bataklık) yükseltgenip demir hidroksit bırakır; limonit,
%62'ye kadar demir; İskandinavya'da MS 500-1300 demirin baskın kaynağı, orta İsveç'te 600'den fazla işletme yeri geç
Orta Çağ'dan 18. yüzyıla kadar [51]. Kolay işlenir: düşük teknikle eritilir [51]. Dünyam: **boreal ve ılıman nemli iklim
(Dfb, Dfc, Cfb) × sulak alan (su katmanının sulak alanı) × buzul çökeli ya da kumlu örtü**. 16-17. yüzyıl köylü demiri
için gerçekçi ve hesaplanabilir.

## 4. Tektonik ortam matrisi

Sawkins'in (1984, 1990) ve Groves vd. 2005'in [4] ortam sınıflamalarını birleştiren, Dünyam ilinin hangi yatak ailesini
açtığını gösteren tablo. Hücre: güçlü (●), olası (○), yok (boş).

| ortam (Dünyam ili) | porfiri / epitermal | VMS | skarn | orojenik Au | Sn-W / pegmatit | MVT / SEDEX | tortul Cu | Ni-Cu-PGE | kromit | evaporit / kömür |
|---|---|---|---|---|---|---|---|---|---|---|
| genç yay (Doğu Yay, Sarı yayı, Ada) | ● | ○ | ○ (kireçtaşı varsa) | | | | | | | |
| yaşlı yay kökü (Orta yay kökü, Şerit Yaylası) | ○ (aşınmış) | ○ | ○ | ○ | | | | | | |
| ofiyolit (Ata, Köz, Yeni Mor) | | ● (Cyprus) | | ○ | | | | | ● (podiform) | |
| yeşiltaş kuşağı (kalkan içi, 3000 MYÖ) | | ● (Noranda) | | ● | | | | | | (BIF Algoma) |
| çarpışma orojeni ve granitleri (Mavi, Köz, Mor, Ulu) | | | ● (kireçtaşı varsa) | ● | ● (Köz) | | | | | |
| ön ülke havzası (Köz, Mor, Sarı) | | | | | | ● (MVT) | ○ | | | ● (kömür: Köz) |
| yarık ve edilgen kenar (Batı, Ata, Güneydoğu Kanalı, Derin Göl) | | ○ (Kanal: Kızıldeniz tuzlu suları) | | | | ● (SEDEX) | ● (Batı) | | | ● (tuz) |
| taşkın bazaltı (Tuzak Çanağı, Kızıl Basamaklar) | | | | | | | | ● (Tuzak, altta tortul varsa) | | |
| kalkan / kraton (Ak, Boz, Kızıl, Kır) | | | | ○ | ○ | | | | | (kimberlit ●) |

Groves vd. 2005'in [4] gözlemi Dünyam için önemli: dalma kenarı yatakları (orojenik altın, VMS, epitermal, porfiri)
süper kıta toplanması sırasında, MVT ve uyumsuzluk uranyumu kıta içinde yine toplanmaya bağlı oluşur; Ni-Cu-PGE (sıcak
nokta, kıta içi) süper kıta döngüsüne zayıf bağlı ya da bağsızdır. Dünyam'ın hikâyesinde toplanma evreleri (1100 Ulu,
430 Mavi, 320 Köz, 50-25 Mor, 8 Sarı) bu yüzden yatak dönemleridir.

## 5. İklim ve yüzey denetimleri

İki farklı zaman ölçeği var ve karıştırılmamalı:

**Bugünkü iklim** yalnız genç yüzey yataklarını belirler: plaser (akış), bataklık demiri, tuz gölü evaporiti, süperjen
zenginleşmenin bugünkü kesimi, genç laterit. Dünyam bunları doğrudan hesaplayabilir; gerçek Dünya'da aynı kuralla
sınanabilir (WorldClim ve gerçek Dünya atlasının iklimi zaten repoda kullanılıyor).

**Geçmiş iklim** eski tortul yatakları belirler: Karbonifer kömürü nemli tropikte oluştu ve bugün ılıman kuşakta (Avrupa)
duruyor; Permiyen tuzları kurak kuşakta oluştu. Dünyam'da geçmiş iklim modeli yok; ama hikâye bu olayları adıyla
veriyor (305 kömür, 280 kızıl kumtaşı ve tuz, 205 tuz, 180 tuz ve organik çamur, 125 tuz). Önerim: eski tortul yatakları
**hikâyeden** kur, bugünkü iklimden çıkarmaya çalışma. Bu "bölgeye özel kural" değil: kural gezegen çapında ("hikâyede
tuz olayı olan il evaporit taşır"), yer seçimini hikâye yapıyor; kaya katmanı da aynı biçimde çalışıyor.

**Buzul** iki yönde etkili: buzun kazıdığı kalkanlarda (Kanada, İskandinavya) ayrışma örtüsü ve plaser silinir, ana kaya
açığa çıkar (yatak bulmayı kolaylaştırır); buzun dışında kalan yerler (Klondike) plaseri korur [50]. Dünyam'da 40°K
kuzeyi 2,6 MYÖ'den beri buzullaşmış (HIKAYE), son buzul örtüsü `uretim/buzul/` katmanında.

**Aşınma ve korunma:** porfiri ve epitermal genç olmalı ya da yavaş aşınmış olmalı [16][17]; laterit aşınmaya duyarlı
[46]; plaser kaynağın aşınmasını ister. Dünyam'da aşınma hızı için vekil: eğim ve rölyef (mevcut), tektonik yükselmenin
yaşı (hikâye), yağış.

## 6. Yaş ve korunma

Kesler ve Wilkinson'a göre porfiri yaşları birkaç dönemde yığılır (~3-4, 13-14, 32-36, 55-64, 289-315, 439-447 MYÖ) ve
genç yataklar baskındır; bu oluşumdan çok korunma etkisidir [16]. Hadler Boggiani vd. 2025 aynı soruyu yer şekli
modeliyle ele alır [17b]. Kural: bir yay ne kadar yaşlıysa porfiri ve epitermal o kadar az; derin aşınmış yay kökünde
skarn, granit ilişkili damar ve orojenik altın kalır. Dünyam'ın yaşları hikâyede: Ada (10), Sarı (14), Doğu Yay (60'tan
beri, etkin), Mor yayları (240, 170), Orta yay (380), Ata dalması (500). Kalkanların yeşiltaş kuşakları (3000) ise orojenik
altın ve VMS için tersine iyi korunur (derin kök, düşük aşınma; Kanada ve Batı Avustralya'nın altın kuşakları gibi).

## 7. Kaynakların ayrıştığı yerler (karşılaştırmalı)

| konu | görüş A | görüş B | katmana etkisi |
|---|---|---|---|
| porfirinin bakır payı | ~%75 (Sillitoe 2010 özeti) [7] | ~%60 üretim, ~%65 kaynak (USGS) [8] | yok (ikisi de en büyük) |
| VMS sınıflaması | ortam adları: Cyprus, Besshi, Kuroko (Cox ve Singer 1986) | yan kaya litolojisi: bazik, bimodal, felsik (USGS 2009); beşli şema [12][13] | litolojik şema Dünyam'a uygun (kaya grubu var) |
| orojenik altının kaynağı | metamorfik sıvı (çoğunluk) | magmatik ya da manto [15] | yok (ortam aynı) |
| MVT ile SEDEX sınırı | ortam farklı: platform karbonatı ile kırıntılı havza [18] | bazı yataklarda "oldukça öznel" [20] | iki ayrı sınıf yerine "tortul Pb-Zn" tek sınıf olabilir |
| Norilsk sülfürünün kökeni | kapalı sistem, ara hazne | açık sistem, akarken kabuktan kükürt [11] | ikisinde de altta kükürtlü tortul ya da derin fay şart |
| Rapitan BIF | tam Kartopu (sert) | kısmi buz (yumuşak) [26] | yok; buzullaşma hikâyede var |
| süperjen zenginleşmenin bitişi | ~14 MYÖ hiper kuraklıkla durdu (alünit yaşları) | Pleistosen'e kadar sürdü (U serisi) [48][49] | kurak iklimde zenginleşme hâlâ sürebilir |
| boksit yağış eşiği | belirli bir eşik (Bárdossy ve Aleva) | drenaj ve rölyef daha belirleyici [40][43] | eşik gerçek Dünya'da ayarlanmalı |
| olasılık yöntemi | bilgiye dayalı (bulanık) | veriye dayalı (ağırlıklı kanıt) [44][45] | Dünyam'da yatak yok: bilgiye dayalı; ayar gerçek Dünya'da |
| patio yönteminin tarihi | 1554 [53] | 1557 [53] | yok |
| Ergani'de üretimin başlangıcı | 17. yüzyıl sonu ile 18. yüzyıl başı | daha eski (tartışmalı) [56] | 16-17. yy listesinde Ergani dikkatle |

## 8. 16-17. yüzyılda madencilik (çağ süzgeci için)

Tarım katmanı 16-17. yüzyıl ekinleriyle kuruldu; maden katmanı da aynı çağa süzülebilir. Çağın sınırları:

**Derinlik ve su:** Agricola'nın De re metallica'sı (1556) yazıldığında demir dışı madenlerde derin madencilik ilerlemişti;
derinliği sınırlayan su baskınıydı; su çarkıyla dönen pistonlu pompalar ve körüklerle havalandırma kullanılıyordu [52].
Bir ikincil kaynak Agricola'nın tamamlanmış kuyuları genellikle ~13-14 kulaç (~25 m) diye verdiğini, çok daha derinlerin
de kaydı olduğunu aktarıyor; Agricola'nın metninde doğrulamadım [52]. Sonuç: işlenen yataklar yüzeye çıkan damarlar,
yükseltgenmiş ve zenginleşmiş üst zon, plaser, sığ tortul katmanlardı.

**Cevher işleme:** Bartolomé de Medina'nın civalı amalgam (patio) yöntemi 1554 (bazı kaynaklarda 1557); Huancavelica civası
1563-64'te bulundu; Potosí'de 1570'lerin başında uygulanınca Peru'nun gümüş üretimi 1571-1575 arasında beş katına çıktı;
cıva Almadén, Huancavelica ve İdrija'dan [53]. Yani 16. yüzyılın ikinci yarısında düşük tenörlü gümüş cevheri bile
işlenebilir hâle geldi; bu, çağ süzgecinde **gümüş için eşiği düşürür, ama cıva yatağı (zinober) gerektirir**. Dünyam'da
cıva epitermal sistemlerin sığ ucunda (doğrulanmadı: genel bilgi), yani genç yaylarda.

**Avrupa'nın ana madenleri:** Falun bakırı 1650'de Avrupa'nın en büyüğü, 17. yüzyılda yılda ~2.000 ton, 1730'lardan
~640 ton [39]; Mansfeld (Kupferschiefer) bakırı; Cornwall kalayı (serbest kalaycılar, kalay vergisi 1838'e kadar) [39];
Wieliczka tuzu [39]; Tirol, Harz, Saksonya, Bohemya, Macaristan gümüşü ve bakırı erken modern Avrupa ekonomisinin
ana sürükleyicilerinden [39]. Alman madenciliğinin gerilemesi Agricola'nın kitabıyla aşağı yukarı aynı zamanda başladı
[52] (Amerika gümüşünün rekabeti; aşağıda Osmanlı'da da aynı etki).

**Osmanlı:** Novo Brdo, Kratovo, Srebrenica 16. yüzyılın ilk yarısında yeniden tam kapasite çalıştırıldı (İnalcık 2005'ten
aktaran) [54]; Novo Brdo gümüşü Gümüşhane ve Sidrekapsa ile birlikte Osmanlı ekonomisinde büyük rol oynadı [54]; maden
kanunnameleri ve Alman kökenli "şafar" görevlisi [54]; Bosna'da Kamengrad demiri 16. yüzyıl sonunda [54]. Anadolu'da
Darphane'yi besleyen başlıca madenler Keban, Ergani, Gümüşhane; bakırda Küre, Keban-Ergani, Gümüşhane; Gümüşhane'nin
hazineye katkısı %5'in üstünde; 16. yüzyıl ortasından Amerika'nın ucuz gümüşü Osmanlı gümüş üretimini olumsuz
etkiledi [55][56]. Ergani'de üretimin 17. yüzyıl sonu ile 18. yüzyıl başında başladığını söyleyen kaynak var [56];
bu yüzden 16-17. yüzyıl listesine dikkatle girmeli. Karahisar şapı için kaynak bulamadım.

**İskandinavya:** bataklık demiri köylü demirinin kaynağı olarak 18. yüzyıla kadar [51].

**Süzgeç önerisi.** Çağda işlenebilir: plaser altın, kalay, elmas; yüzeye çıkan damar (orojenik altın, epitermal gümüş,
granit kalayı); yükseltgenmiş ve zenginleşmiş bakır üst zonu; masif sülfürün gossanı ve üst kısmı (Kıbrıs ve Rio Tinto
gibi, doğrulanmadı); tortul bakır şeyli (Mansfeld); sığ kömür; kaya tuzu ve tuz gölü; bataklık demiri ve sığ demir;
kromit ve nikel lateriti yok (metaller bilinmiyor ya da kullanılmıyor; doğrulanmadı); boksit yok; petrol yalnız sızıntı.
Porfiri bakırın kendisi (%0,5 tenör, büyük açık ocak) çağda işlenemez; açık ocak toplu madenciliği 20. yüzyıl başında
başladı (doğrulanmadı: Bingham Canyon, 1906).

## 9. Gerçek Dünya verisi ve yöntemler

**Veri kaynakları (kalibrasyon için):**
- **USGS MRDS** (Mineral Resources Data System): dünya çapında nokta kayıtları, emtia ve gelişme durumu; ABD dışında
  kapsamı zayıf ama USGS'nin elindeki en iyi derleme; tam ve sadeleştirilmiş sürümleri indirilebilir [57].
- **USGS VMS dünya veri tabanı** ve tenör-tonaj modelleri (Mosier vd. 2009) [13].
- **USGS dünya porfiri bakır veri tabanı** (Singer, Berger ve Moring 2008) (doğrulanmadı: künye bu oturumda bulunamadı).
- **Cox ve Singer 1986**: 85 tanımsal, 60 tenör-tonaj modeli, 3.900'den fazla yataktan [1]; güncel USGS model dizisi
  (SIR 2010-5070) [2][8][19][36].
- **GLiM**: kaya katmanı zaten kullanıyor (`uretim/kaya/README.md`). Yatak noktalarını GLiM sınıfıyla ve WorldClim
  iklimiyle kesiştirmek kuralların ilk sınavı olur.

**Olasılık (prospektivite) yöntemleri:**
- *Maden sistemleri yaklaşımı* (Wyborn vd. 1994; McCuaig, Beresford ve Hronsky 2010): yatağı oluşturan kritik süreçler →
  onları oluşturan süreçler → jeolojide görünen hedefleme öğeleri → veride ölçülen ölçütler; ölçek bağımlılığı ve
  belirsizlik açıkça hesaba katılır [22]. Dünyam'ın katmanları "ölçüt" düzeyinde; yaklaşım doğrudan uygulanabilir.
- *Bilgiye dayalı (bulanık mantık):* uzman, kanıt katmanlarını ve ağırlıklarını seçer; az ya da hiç yatak bilinmeyen
  bölgelerde önerilir [44][45].
- *Veriye dayalı (ağırlıklı kanıt, Bonham-Carter):* bilinen yataklardan katsayı öğrenir; koşullu bağımsızlık varsayımı
  başlıca eleştirisi [44]. Karşılaştırmada ağırlıklı kanıt daha küçük ama daha yanlı olasılıklı alanlar verdi (de Quadros
  vd. 2006) [44].
- *Karma:* bulanık üyelik + veriden koşullu olasılık (Porwal, Carranza ve Hale 2006); karma modeller genelde tek başına
  ikisinden iyi [44].

Dünyam için önerim karma bir yol: kurallar bilgiye dayalı (her yatak türü için §3'teki reçete, 0-1 üyelik), eşikler ve
ağırlıklar gerçek Dünya'da MRDS noktalarıyla ayarlı (kaya katmanının gevşek örtü ayarındaki gibi). Sınav ölçütü:
yakalama verimi (olasılığın en yüksek %X alanı yatakların yüzde kaçını içeriyor) ya da ROC eğrisinin altındaki alan.

## 10. Dünyam'a uygulama: katman tasarımı

**Girdiler (mevcut):**

| girdi | dosya | ne verir |
|---|---|---|
| il, kaya grubu, ikinci kaya, yüzey örtüsü | `uretim/kaya/kaya_veri.npz`, `data/kaya.json` | tektonik ortam (düz metin), yan kaya, ofiyolit, kireçtaşı, tuz, granit |
| levhalar, sınırlar, volkan kuşağı | `uretim/tektonik/` | dalma, çarpışma, yarık; etkin yay |
| iklim (Köppen, yağış, sıcaklık) | `data/atlas.json`, `uretim/buzul/_iklim_bugun025.npz` | laterit, boksit, süperjen, bataklık demiri, tuz gölü |
| yükseklik, eğim, rölyef | iklim ve görünüm üreticileri | drenaj, aşınma vekili, plaser yeri |
| nehir ağı, göl, tuz gölü, sulak alan | `data/su.json`, su önbellekleri | plaser, bataklık demiri, evaporit |
| son buzul örtüsü | `uretim/buzul/_izler.npz` | plaser silinmesi ve korunması |
| toprak | `uretim/toprak/` | laterit profilinin denetimi (Ferralsol, Plinthosol) |

**Eksik girdiler:**
1. **İllerin yapılandırılmış alanları:** her il için ortam türü (yay, ofiyolit, yeşiltaş, orojen, ön ülke, yarık, taşkın
   bazaltı, kalkan) ve olay yaşları. Şimdi `ne` düz metinde. `kaya_taslak.py`'deki il tanımına alan eklemek gerekir
   (kaya kuralları değişmez, yalnız yeni alan).
2. **Aşınma derinliği:** yay ve orojen için "ne kadar aşındı". Vekil: olayın yaşı + bugünkü rölyef + yağış.
3. **Fay ağı:** hikâyede birkaç fay adıyla var (Kaçış Fayı, Kaynak dikişi), haritada yok. İl sınırları ve levha sınırları
   kaba vekil.

**Kural iskeleti:** her yatak türü T için olasılık P_T(x) = süreç × tuzak × korunma, üçü de 0-1 bulanık üyelik:
- süreç: ilin ortamı ve yaşı T'yi açıyor mu (§4 matrisi).
- tuzak: yan kaya (kireçtaşı bitişikliği skarn için, ofiyolit kromit için, kızıl kumtaşı ile tuz tortul bakır için).
- korunma: yaş ve aşınma (porfiri, epitermal, laterit için), buzul (plaser için).
Yüzey türleri (plaser, laterit, süperjen, bataklık demiri) kaynak türün olasılığını ve iklim, su, eğim girdilerini zincirle
okur.

**Çıktı ve gösterim (seçenekler, görselle sorulacak):**
- *A. Olasılık alanları:* her ailenin "maden ili" alanları renkli (Kaya katmanının il gösterimi gibi). Kesin; varsayım yok.
- *B. Simgeli yataklar:* olasılıktan belirlenimci tohumla örneklenen tek tek yataklar, büyüklüğü tenör-tonaj dağılımından
  (Cox ve Singer modelleri [1]). Haritada güzel ama her nokta VARSAYIM.
- *C. İkisi:* uzakta il alanları, yakında simgeler.
Kart: yatak türü, süreç (Türkçe tek cümle), başlıca metaller ve cevher mineralleri, yan kaya, oluşum yaşı (hikâyeden),
gerçek Dünya örneği (`KREF` gibi Türkiye önce: Küre, Ergani, Gümüşhane, Murgul, Kemaliye...; doğrulanmadı), 16-17.
yüzyılda işlenebilir mi.

**Doğrulama planı:** (1) Gerçek Dünya: aynı kurallar GLiM + WorldClim + gerçek arazi üzerinde, MRDS noktalarıyla
yakalama verimi; (2) Dünyam iç tutarlılık: her hikâye olayının beklenen yatağı çıkıyor mu (Köz kalayı, Köz kömürü, Tuzak
nikeli, Yeşiltaş altını, ofiyolit kromiti); (3) paylar alan ağırlıklı.

**Zincirdeki yeri:** kaya, buzul, su, iklim ve topraktan sonra; tarım ve hayvandan bağımsız. `uretim/maden/` (yeni katman
klasörü, `yollar.py` `KATMANLAR`'a eklenir), çıktı `data/maden.png` + `data/maden.json`.

## 11. Sahibinin kararları (17 Aralık)

Sorular seçenekli soruldu; gösterim üç görselle (A alanlar, B simgeler, C ikisi; ön hesap, repoya girmedi).

1. **Çağ süzgeci: iki görünüm.** Sahibi önce çağların madencilik tarihini sordu (ilk kullanımlar; MÖ 2000 ile 17.
   yüzyıl arası), sonra: "İki şekilde olsun o zaman. Biri 17.yy diğeri de tamamı olacak şekilde." Katmanda iki seçenek:
   **17. yüzyıl** (işlenen ve bilinen) ve **Tümü** (jeolojinin verdiği her yatak). Süzgecin kuralı §12'de.
2. **Gösterim: C, ikisi ölçeğe göre.** Uzakta maden ili alanları; yakınlaşınca alan soluklaşır, tek tek yatak simgeleri
   çıkar (büyüklük tenör-tonaj dağılımından). Simgelerin yeri olasılıktan belirlenimci tohumla çekilir: her simge VARSAYIM,
   kartta böyle yazar.
3. **Tuzak Çanağı'nın altı: sahibi "Sen karar ver, VARSAYIM yaz".** VARSAYIM: Kır Çekirdeği ile 252 MYÖ bazaltı arasında
   ince bir platform örtüsü (Neoproterozoyik ve Paleozoyik sığ deniz tortulu, yer yer alçı ve tuz) vardır; Norilsk'in
   altındaki 5-7 km'lik dizinin [11] çok daha incesi. Hikâyede dayanağı yok; Kır Çekirdeği kalkanı Sibirya Kratonu gibi
   düşünülürse makul. Sonucu: nikel, bakır, platin olasılığı yalnız örtünün yarıldığı derin faylarda, yani Çanak
   Sıraları'nın eski dikişlerine yakın Tuzak Çanağı kenarında (kural gezegen çapında: taşkın bazaltı + eski dikiş).
   Çanağın içi düşük olasılıklı. Kaya katmanına yeni grup eklemez (örtü bazaltın altında, yüzeyde görünmez).
4. **Petrol ve gaz: girer.** Kaynak 180 MYÖ Batı kıyı havzalarının organik çamuru ve örtü tuzu (hikâye), ikinci aday Sarı Ön
   Havzası (Zagros benzeri) ve Batı Körfezi tuzları. 16-17. yüzyıl görünümünde yalnız zift ve katran sızıntısı.
5. **Büyük bantlı demir havzası: girer, Ak Kalkan'ın güney kenarı** (sahibinin seçimi). VARSAYIM (hikâyeye ekleme):
   ~2400-1900 MYÖ, oksijenlenme döneminde Ak Kalkan'ın güney kıyısındaki sığ denizde Superior türü demir oluşumu birikir;
   1850 MYÖ yay kabuğu eklenince kıvrılır ve bugün Ak güney platformunun kuzey kesiminde, genç tortulun altından yer
   yer çıkar. Lake Superior'un Animikie havzası ile Penokean eklenmesinin karşılığı. Hikâyede yeni bir satır gerektirir
   (hikâye sahibindir; eklenmedi. O zaman `girdi/tektonik/HIKAYE.md`, 18 Aralık'tan beri `tarih.json`).
6. **Fosfat, IOCG, karbonatit: girmez** (seçilmedi).
7. **Kaya katmanındaki VARSAYIMlar** yatağı doğrudan etkiler: Mavi Dağlar kireçtaşı (skarn), Derin Göl Yarığı'nın yeri,
   Kaynak dikişi (orojenik altın). Bunlar kaya README'sindeki gibi kalır.

## 12. 17. yüzyıl süzgeci (17 Aralık)

Çağın teknik çerçevesi (§8 ve sahibiyle konuşulan tarih): metallerden altın, gümüş, bakır, kalay, kurşun, demir, cıva
biliniyor; çinko metal olarak Avrupa'da yok ama çinko cevheri (kalamin) pirinç için kullanılıyor; kobalt (1735), platin
(~1741), nikel (1751), tungsten (1783), krom (1797), alüminyum (1825) element olarak tanınmıyor [58]. Derinliği su sınırlıyor (su çarkı, pistonlu pompa); barutla patlatma 1627'de başlıyor;
gümüş amalgamı 1554'ten beri var; kömür yakıt olarak yükseliyor. Toplu açık ocak madenciliği yok.

Her yatak türü 17. yüzyıl görünümünde üç durumdan birini alır: **işlenir**, **kısmen** (yalnız üst zon, yüzey ya da
plaser kısmı; simge küçülür), **bilinmez** (görünmez). Tümü görünümünde hepsi görünür, kartta 17. yüzyıl durumu yazar.

| tür | 17. yüzyıl | gerekçe |
|---|---|---|
| porfiri Cu-Mo-Au | kısmen | yalnız yükseltgenmiş ve süperjen zenginleşmiş üst zon; %0,5'lik ana kütle açık ocak ister |
| epitermal Au-Ag, cıva | işlenir | yüzeye yakın zengin damar; amalgamla düşük tenörlü gümüş de işlenir |
| skarn | işlenir (Fe, Cu, Pb-Zn), bilinmez (W, Mo) | tungsten ve molibden tanınmıyor |
| VMS | kısmen | gossan ve üst kısım (Kıbrıs, Rio Tinto gibi); derin masif sülfür suyun altında |
| orojenik altın | işlenir | kuvars damarı yüzeyde görünür |
| granit Sn-W | işlenir (kalay), bilinmez (tungsten) | Cornwall kalayı; volfram cevheri atılırdı |
| pegmatit | kısmen | mika ve değerli taş; lityum, tantal değersiz |
| MVT, SEDEX Pb-Zn | işlenir | kurşun ve gümüş; çinko yalnız pirinç için kalamin |
| tortul bakır | işlenir | Mansfeld (Kupferschiefer) |
| bantlı demir | işlenir | yüzeydeki zengin demir cevheri |
| evaporit | işlenir | kaya tuzu (Wieliczka, Hallstatt); potas değersiz |
| kömür | işlenir | yüzeye çıkan ve sığ damar |
| petrol ve gaz | kısmen | yalnız zift ve katran sızıntısı |
| Ni-Cu-PGE | kısmen | bakır işlenir; nikel ve platin tanınmıyor |
| kromit | bilinmez | krom 1797 |
| kimberlit elmas | kısmen | yalnız nehir plaserindeki elmas; boru 19. yüzyıl (doğrulanmadı) |
| boksit, nikel lateriti | bilinmez | alüminyum ve nikel tanınmıyor; laterit demiri yerel |
| süperjen bakır | işlenir | |
| plaser altın, kalay | işlenir | |
| bataklık demiri | işlenir | İskandinavya'da 18. yüzyıla kadar |

Bu tablo bir VARSAYIM değil, tarihsel genellemedir; tek tek tarihleri §8'e ve [58]'e dayanır, "kısmen"
sınıfının eşiği ise katman kurulurken (simge büyüklüğü) seçilecek.

## 13. Kurulan katman (17 Aralık)

Sahibi: "Başla". Üretici `uretim/maden/maden.py`, yöntem, kural tablosu, paylar ve varsayımlar `uretim/maden/README.md`'de;
uygulamada Yeryüzü > Maden. §10'daki plandan sapmalar:

- **Alan yerine yalnız simge:** kimberlit (boru küçük) ve bataklık demiri. Bataklık demiri alan olarak kuzey ovalarının
  nehir ağını kaplıyordu (kara alanının %3,7'si) ve düşük tenörlü, dağınık bir kaynak için "maden ili" yanıltıcıydı.
- **"Kısmen" eşiği:** simge 0,62 kat küçük; §12'nin açık bıraktığı nokta.
- **Doğrulama planının (1). maddesi** yalnız laterit için yapılabildi (README "Gerçek Dünya sınaması"): öbür ailelerin
  kuralları hikâyenin kaya illerine dayanıyor; gerçek Dünya'da onların karşılığı (orojen yaşı, yay, ofiyolit) Gerçek
  Dünya atlasının GLiM katmanında ayrılmıyor. İklim terimi laterit boksit ve nikel lateriti noktalarını 2,9 kat
  kaldıraçla yakaladı; ilk taslağın yükseklik terimi isabeti %63'ten %41'e düşürdüğü için gevşetildi.
- **(2). madde, Dünyam iç tutarlılığı** (yatak simgelerinin illere dağılımı): kalayın 152 yatağından 138'i Köz'de (98'i
  Köz Masifleri); kömürün 22'si de Köz ön ülke havzasında; nikelin 16'sı Tuzak Çanağı kenarında; bantlı demirin 14'ü Ak
  güney platformunda; kromit Köz kıvrım kuşağının (335 MYÖ), Mor'un ve Mavi'nin ofiyolitlerinde; porfiri en çok Doğu Yay'da
  (27), epitermal Doğu Yay (21) ve Sarı yayında (20); damar altını Köz kıvrım kuşağı, Kızıl kenar kuşağı ve iki Arkeen
  kalkanın yeşil taşında; petrol Sarı Ön Havzası (27) ve Batı Körfezi tuzlarında (19). Beklenmeyen bir yoğunlaşma yok.

## 14. İkinci sürüm (17 Aralık)

Sahibi ilk sürüme: "Noktaları ayrı bir seçenek olarak ekleyelim, modern-17.yy ayrımına gerek yok. Sadece güncel
bilinenler olsun yeter, 17.yy teknolojisi işini ben kendim ayrı araştırırım." Uygulamada çağ süzgeci kalktı; §12'nin
tablosu araştırma kaydı olarak duruyor. Görünümler "İller | Yataklar | Damarlar"; damar tipi yataklar (orojenik altın,
epitermal, kalay-tungsten, pegmatit) yerel yapı doğrultusunda çizgi olarak. Alanlar düz renk ve şerit yerine kümeli ve
alacalı; nikel ve bantlı demir kuşakları ile plaser koridoru genişledi; renkler maden haritalarının alışılmış
eşleşmesine çekildi; lejantta dokunulan aile haritada yalnız kalır. Ayrıntı `uretim/maden/README.md` "Sahibinin
istekleri" ve "Damarlar".

## Kaynaklar

1. Cox, D.P. ve Singer, D.A. (ed.) 1986. Mineral Deposit Models. USGS Bulletin 1693. https://pubs.usgs.gov/bul/b1693/
2. USGS Mineral Deposit Models dizisi, SIR 2010-5070 (A: MVT, B: porfiri, J: karbonatit NTE). https://pubs.usgs.gov/sir/2010/5070/
3. Groves, D.I. ve Bierlein, F.P. 2007. Geodynamic settings of mineral deposit systems. J. Geol. Soc. London 164:19-30. doi:10.1144/0016-76492006-065
4. Groves, D.I., Vielreicher, R.M., Goldfarb, R.J. ve Condie, K.C. 2005. Controls on the heterogeneous distribution of mineral deposits through time. Geol. Soc. London Spec. Publ. 248.
5. Wikipedia, Ore genesis (genel çerçeve). https://en.wikipedia.org/wiki/Ore_genesis
6. Geoscience Australia, Critical commodities for a high-tech world: mineral systems bölümleri. https://ga.gov.au/data-pubs/data-and-publications-search/publications/critical-commodities-for-a-high-tech-world/orogenic-mineral-systems
7. Sillitoe, R.H. 2010. Porphyry copper systems. Economic Geology 105:3-41. doi:10.2113/gsecongeo.105.1.3. https://pyrite.test.utah.edu/fieldtrips/SEGFperu-2012/Readings/Sillitoe%202010.pdf
8. John, D.A. vd. 2010. Porphyry copper deposit model. USGS SIR 2010-5070-B. https://pubs.usgs.gov/sir/2010/5070/b
9. Meinert, L.D., Dipple, G.M. ve Nicolescu, S. 2005. World skarn deposits. Economic Geology 100th Anniversary Volume. Özet: https://www.science.smith.edu/geosciences/skarn/aboutskarn.html ; https://link.springer.com/article/10.1007/s00126-026-01448-1
10. Hedenquist, J.W. ve Lowenstern, J.B. 1994. The role of magmas in the formation of hydrothermal ore deposits. Nature 370:519-527. https://website.whoi.edu/gfd/wp-content/uploads/sites/14/2018/10/Hedenquist_and_Lowenstern_1994_202624.pdf
11. Norilsk Ni-Cu-PGE: Naldrett 1999, Mineralium Deposita; Cox ve Singer 1986 Noril'sk modeli. https://pages.mtu.edu/~raman/papers2/NaldrettNiCuPGEMD99.pdf ; https://pubs.usgs.gov/bul/b1693/html/bull2g11.htm ; https://www.mdpi.com/2075-163X/9/1/66
12. USGS 1995, VMS bölümü (Cyprus, Besshi). https://webarchive.library.unt.edu/eot2008/20081105215000/http:/pubs.usgs.gov/of/1995/ofr-95-0831/CHAP16.pdf
13. Mosier, D.L., Berger, V.I. ve Singer, D.A. 2009. Volcanogenic massive sulfide deposits of the world: database and grade and tonnage models. USGS OFR 2009-1034. https://pubs.usgs.gov/of/2009/1034/
14. Groves, D.I., Goldfarb, R.J. vd. 1998. Orogenic gold deposits: a proposed classification. https://www.usgs.gov/publications/orogenic-gold-deposits-a-proposed-classification-context-their-crustal-distribution
15. Goldfarb vd. 2001, Orogenic gold and geologic time. https://instruct.uwo.ca/earth-sci/fieldlog/Min_Deposits/2001OGRAu&Time.pdf ; köken tartışması: https://link.springer.com/article/10.1134/S1075701525600574
16. Kesler, S.E. ve Wilkinson, B.H. 2006-2008, porfiri yaş dağılımı ve korunma (GSA). 
17. Yanites, B.J. ve Kesler, S.E. 2015. A climate signal in exhumation patterns revealed by porphyry copper deposits. Nature Geoscience 8.
17b. Hadler Boggiani vd. 2025, porfiri korunmasının yer şekli modeli. Earth Surface Dynamics.
18. Leach, D.L. vd. 2010. Sediment-hosted lead-zinc deposits in Earth history. Economic Geology 105:593-625. https://pubs.usgs.gov/publication/70230192
19. Leach, D.L. vd. 2010. A deposit model for Mississippi Valley-type lead-zinc ores. USGS SIR 2010-5070-A. https://pubs.usgs.gov/sir/2010/5070/a/
20. Leach, D.L. vd. 2005. Sediment-hosted lead-zinc deposits: a global perspective. https://pubs.usgs.gov/publication/70146125
21. Sediment-hosted stratiform copper, Mineralium Deposita 2024. https://link.springer.com/content/pdf/10.1007/s00126-023-01227-2.pdf
22. McCuaig, T.C., Beresford, S. ve Hronsky, J.M.A. 2010. Translating the mineral systems approach into an effective exploration targeting system. Ore Geology Reviews 38(3):128-138. https://researchers.mq.edu.au/en/publications/translating-the-mineral-systems-approach-into-an-effective-explor/ ; https://dmp.wa.gov.au/msa/mineral-systems-816.aspx
23. USGS 2018, Orta Afrika Bakır Kuşağı'nın yapısı ve evaporitlerin rolü. https://www.usgs.gov/publications/chapter-7-structural-configuration-central-african-copperbelt-roles-evaporites
24. Hitzman vd. 2014, GSA sunumu. https://gsa.confex.com/gsa/2014AM/webprogram/Handout/Paper242128/Hitzman%20et%20al.GSA%20pptx.pdf
25. Bekker, A. vd. 2010. Iron formation. Economic Geology. https://people.earth.yale.edu/sites/default/files/files/Planavsky/8_%20Bekker%20et%20al%20Econ%20Geo%202010.pdf
26. Cox vd. 2013 (Neoproterozoik demir oluşumu), Gianchandani vd. 2024 (yumuşak Kartopu). https://dash.harvard.edu/bitstream/1/33717509/2/cox_2013_chemgeo_bifs.pdf ; https://groups.seas.harvard.edu/climate/eli/reprints/Gianchandani-Halevy-Gildor-Ashkenazy-Tziperman-2024.pdf
27. Perkins vd., Mineralogy, 9.1.4 Natural abundances of elements. https://geo.libretexts.org/Bookshelves/Geology/Mineralogy_(Perkins_et_al.)/09%3A_Ore_Deposits_and_Economic_Minerals/9.01%3A_Mineral_Commodities/9.1.04%3A_Natural_Abundances_of_Elements
28. Nelson, S., Tulane EENS 1110, Mineral resources. https://www2.tulane.edu/~sanelson/eens1110/minresources.htm
29. Cornubian batoliti: Simons vd. 2017 (Exeter); USGS U-Pb kasiterit tarihlendirmesi; JNCC GCR cilt 36. https://news-archive.exeter.ac.uk/2017/april/title_576966_en.html ; https://www.usgs.gov/publications/u-pb-geochronology-tin-deposits-associated-cornubian-batholith-southwest-england ; https://data.jncc.gov.uk/data/b007d9e3-a803-4464-bc61-85f4a1d5dd3f/gcr-v36-mineralization-england-wales-c7.pdf
30. Wikipedia, Evaporite; EBSCO, Evaporites. https://en.wikipedia.org/wiki/Evaporite ; https://www.ebsco.com/research-starters/earth-and-atmospheric-sciences/evaporites
31. Warren, J.K. 2010. Evaporites through time: tectonic, climatic and eustatic controls. Earth-Science Reviews 98:217. https://ui.adsabs.harvard.edu/abs/2010ESRv...98..217W
32. Cecil vd. 1985; Phillips ve Peppers 1984 (USGS); Gastaldo vd. 2004; Bohemya 2024. https://www.usgs.gov/node/170853 ; https://www.usgs.gov/publications/changing-patterns-pennsylvanian-coal-swamp-vegetation-and-implications-climatic ; https://personal.colby.edu/%7Eragastal/RAG_reprints/RAG2004d.pdf ; https://link.springer.com/article/10.1007/s00531-024-02438-2
33. Černý 1991; Bradley ve McCauley 2013, LCT pegmatit modeli (USGS OFR 2013-1008). https://msaweb.org/wp-content/uploads/2022/07/Cerny-1991.pdf ; https://pubs.usgs.gov/of/2013/1008/OF13-1008.pdf
34. Fosforit: USGS yükselim türü fosfat modeli; Föllmi 1996; Ürdün 2023. https://pubs.usgs.gov/bul/b1693/html/bull74kl.htm ; https://www.eps.mcgill.ca/~courses/c590/2017/F%c3%b6llmiEarthSciRev(1-2)1996_phosphognesis.pdf ; https://doi.org/10.3390/app13031568
35. Kromit: USGS podiform kromit modeli; stratiform kromit modeli; MDPI Minerals 2021 11(2):209. https://pubs.usgs.gov/bul/b1693/html/bull3lr9.htm ; https://www.usgs.gov/publications/stratiform-chromite-deposit-model-0 ; https://www.mdpi.com/2075-163X/11/2/209
36. Verplanck, P.L. vd. 2014, Carbonatite and peralkaline intrusion-related REE deposit model (USGS SIR 2010-5070-J); Goodenough vd. 2021. https://pubs.usgs.gov/publication/sir20105070J ; https://nora.nerc.ac.uk/id/eprint/530929/1/Goodenough2021_Article_CarbonatitesAndAlkalineIgneous.pdf
37. Shirey ve Shigley 2013, Recent advances in understanding the geology of diamonds (GIA); Stachel 2011. https://www.gia.edu/gems-gemology/wn13-advances-diamond-geology-shirey
38. Skirrow vd., IOCG; Geoscience Australia. https://ga.gov.au/data-pubs/data-and-publications-search/publications/critical-commodities-for-a-high-tech-world/iron-oxide-copper-gold ; https://www.mdpi.com/2075-163X/9/6/371
39. Erken modern Avrupa madenciliği: MPIWG "Subterranean economies"; Copper Development Association; Wikipedia, Mining and metallurgy in medieval Europe. https://mpiwg-berlin.mpg.de/research/projects/subterranean-economies-resource-flows-and-metal-culture-early-modern-mining ; https://archive.copper.org/education/history/60centuries/raw_material/older.php ; https://en.wikipedia.org/wiki/Mining_and_metallurgy_in_medieval_Europe
40. Valeton, I. 1994 (boksit ve drenaj; Bárdossy ve Aleva 1990'ı anar). https://www.scribd.com/document/559863561/Valet-on-1994
41. Wikipedia, Laterite. https://en.wikipedia.org/wiki/Laterite
42. EBSCO, Residual mineral deposits. https://ebsco.com/research-starters/geology/residual-mineral-deposits
43. Fouta Djallon laterit örtüleri, Geology of Ore Deposits 2023. https://link.springer.com/article/10.1134/S1075701523030030
44. De Quadros vd. 2006; Porwal, Carranza ve Hale 2006 (Natural Resources Research). https://www.doi.org/10.1007/S11053-006-9012-7 ; https://link.springer.com/doi/10.1007/s11053-006-9010-9
45. Batı Junggar bulanık mantık çalışması; MDPI Minerals 2020 10(11):970. https://www.mdpi.com/2075-163x/10/11/970
46. Nikel lateriti: Wikipedia, Lateritic nickel ore deposits; Frontiers 2021. https://en.wikipedia.org/wiki/Lateritic_nickel_ore_deposits ; https://www.frontiersin.org/articles/10.3389/feart.2021.761748
47. USGS lateritik Ni modeli (Cox ve Singer 1986). https://pubs.usgs.gov/bul/b1693/html/bull40rt.htm
48. Reich, M. vd. 2009, Supergene enrichment of copper deposits since the onset of modern hyperaridity in the Atacama. https://repositorio.uchile.cl/handle/2250/126164
49. Süperjen zenginleşme, Mineralium Deposita 2022. https://link.springer.com/article/10.1007/s00126-022-01147-7
50. Yukon Jeoloji Araştırması, plaser jeolojisi (Bulletin 14; Klondike). https://ygsftp.gov.yk.ca/ygsftp/publications/bulletin/bulletin14/bulletin14.pdf ; https://open.yukon.ca/information/sedimentology-of-a-high-level-terrace-placer-gold-deposit-klondike-valley-yukon
51. Bataklık demiri: Wikipedia, Bog iron; Pettersson (Stockholm Üniv.); Wagner, Direct iron smelting in Scandinavia. https://en.wikipedia.org/wiki/Bog_iron ; https://www.su.se/polopoly_fs/1.676839.1695389902!/menu/standard/file/pettersson.pdf ; https://donwagner.dk/arch-iron/eu/scandinavia-eu.html
52. Multhauf, Mine pumping in Agricola's time and later (Project Gutenberg 31024); AVEVA, The illustrated guide to sixteenth-century mining. https://www.gutenberg.org/ebooks/31024 ; https://www.aveva.com/en/perspectives/blog/the-illustrated-guide-to-sixteenth-century-mining
53. Patio yöntemi ve Andlar'da cıva: Wikipedia, Patio process; Robins ve Hagan 2012 (PMC3346781). https://en.wikipedia.org/wiki/Patio_process ; https://pmc.ncbi.nlm.nih.gov/articles/PMC3346781
54. Balkan Osmanlı madenleri: Amedoski (TEME, Niş); Kul 2025. https://teme2.junis.ni.ac.rs/index.php/TEME/article/download/814/323 ; https://www.ceeol.com/search/article-detail?id=1307375
55. Osmanlı Darphanesi ve Anadolu madenleri (Belleten). https://belleten.gov.tr/tam-metin/2357/tur
56. Ergani ve Keban madenleri (DergiPark). https://dergipark.org.tr/en/download/article-file/2521804 ; https://dergipark.org.tr/en/download/article-file/755612
57. USGS Mineral Resources Data System (MRDS). https://mrdata.usgs.gov/mrds/ ; https://www.usgs.gov/publications/mineral-resources-data-system-mrds
58. Elementlerin keşif tarihleri: Wikidoc, Discoveries of the chemical elements; Marshall, nikel (UNT). https://wikidoc.org/index.php/Discoveries_of_the_chemical_elements ; https://chemistry.unt.edu/system/files/james-l-marshall-pdfs/nickel.pdf
