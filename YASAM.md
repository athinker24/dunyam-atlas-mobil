# Yaşanabilirlik

**2 Aralık: katman uygulamadan kaldırıldı** (sahibi: "bunu boşver, bu katmanı tamamen kaldıralım"). Gerçek Dünya'ya uygulanan sürüm (`gercek-yasam` dalı, birleşmedi) GHS-POP 2020 nüfusuyla sınandı: eğim eğrisi (40-300 m / 9.7 km) gerçek arazide 1.2 milyar kişinin yaşadığı hücreyi "yaşanmaz" yapıyordu; düzeltmeden sonra da yaşanmaz sınıfta 514 milyon kişi kaldı (su erişimi yalnız nehirden, en sıcak ay 33-40 °C sınırı). `data/yasam*` silindi. `yasam/yasam.py` duruyor: Tarım ve Hayvanlar üreticileri `ss`, `TOPRAK_VERIM`, `su_agirligi` ve Dünya örneklerini oradan alır. Aşağısı kaldırılmadan önceki belge.

Yerleşik yaşam (bitki, hayvan ve insan) için çok etkenli endeks, 0-100. Üretici
`yasam/yasam.py` (~1 dk), çıktı `data/yasam.png` (geniş, yumuşak nehir çevresi,
varsayılan) ve `yasam_dar.png` (nehrin hemen yanı), her ikisi için `*_veri.png`,
`yasam.json`. Uygulamada Arazi sekmesi → **Yaşanabilirlik**; kartta sınıf, puan,
zayıf ve iyi yönler. Çizim yolu bitki örtüsü ve toprakla aynı (`BITKI.md`).

**Veri iş akışı (veri.yml) bunu üretmez.** Bağımlılıklar: `bitki/_bitki.npz`,
`toprak/_toprak.npz` (`toprak/toprak.py` yazar), `su/_akim.npz`, `su/_su.npz`,
`data/su.json`, `data/tektonik.json`. İklim değişirse sıra: bitki, toprak, yasam.

## Neden baştan (1 Ekim, sahibi)

İlk sürüm yalnız net birincil üretime (Miami/Lieth NPP) bakıyordu. Bu dünya
ılık ve nemli olduğu için NPP tavana yapışıyor, ilk sürümde karanın %52'si en
üst iki sınıftaydı: "sanki bütün dünya mükemmel ötesi yaşanabilir". Sahibi
etken listesini verdi (arazi, iklim, yağış, sıcaklık, suya ve denize erişim,
mevsimsel değişim, insan yaşamı için alan); NPP artık yalnız gıda etkeninin bir
parçası.

## Etkenler (her biri 0-1)

| # | etken | ağırlık | ne bakıyor |
|---|---|---|---|
| 0 | Sıcaklık | 3 | yıllık ortalama (nüfus yoğunluğu ~11-15 °C'de ana tepe, ~20-25 °C'de daha küçük ikinci tepe, çoğunlukla Hint muson bölgesi: Xu vd. 2020, PNAS; Gauss, 13 °C σ 12 ve 0.8 × 22.5 °C σ 5.5), en soğuk ay (0 at −40 °C, 1 at −12 °C), en sıcak ay (1 at 33 °C, 0 at 40 °C); üçünün en zayıfı |
| 1 | Su | 3 | nem oranı AET/PE (0.10 → 0, 0.60 → 1), nehir ve göl erişimi (aşağıda), aşırı yağış (> 2500 mm/yıl yarıya kadar ceza) |
| 2 | Gıda | 2 | Miami NPP (100 → 0, 900 g/m²/yıl → 1) ve büyüme sezonu GDD5 (400 → 0, 1700 → 1); küçük olan, çarpı (0.4 + 0.6 × toprak) |
| 3 | Mevsimsellik | 1.5 | yıllık sıcaklık aralığı (25 K → 1, 60 K → 0), kurak ay sayısı (P < 25 mm ve T > 5 °C; 3 → 1, 10 → 0), yağışın en yağışlı 3 aya yığılması (pay 0.50 → 1, 0.95 → 0, musonu cezalandırır); üçünün geometrik ortalaması. Kurak ay ve yığılma cezası nehir erişimiyle (w) azalır: sulanan yerde yağışın zamanı önemsiz |
| 4 | Arazi | 1.5 | yumuşatılmış eğim (40 m/hücre → 1, 300 → 0, `toprak/toprak.py` ile aynı yöntem) × yükseklik (2000 m → 1, 5000 m → 0; kalıcı yerleşim ~5100 m'de biter, 5400 m üstünde oksijen yetmez) |
| 5 | Toprak | 0 (gıdanın içinde) | WRB türünün tarımsal verimlilik sırası (Chernozem 1.0, Fluvisol 0.95, Kastanozem 0.85, Luvisol ve Andosol 0.8, Cambisol 0.7, Lixisol 0.55, Acrisol 0.45, Ferralsol 0.4, Podzol 0.35, Calcisol 0.3, Leptosol 0.2, Cryosol 0.15, Solonchak 0.1); yargıdır, ölçüm değil |
| 6 | Deniz | 0.5 | kıyıya uzaklık: 0.6 + 0.4 exp(−d/400 km) (balık, ticaret, ılımanlık; zorunlu değil, bonus) |
| 7 | Tehlike | 1 | çarpışma, dalma ve dönüşüm levha sınırı çevresi ~40 km (deprem, −0.15) ve volkan kuşağı (−0.30); en çok 0.6'ya iner |
| 8 | Hastalık | 2 | sivrisinek kaynaklı hastalık (sıtma) mevsimi: aylık ortalama 18-32 °C (18-22 ve 32-40 °C arası geçiş) ve yağış ≥ 80 mm (0-80 arası geçiş) olan bulanık ay sayısı (MARA/ARMA, Craig, Snow ve le Sueur 1999, Parasitology Today); 1 ay → 1, 7 ay → 0.5. Kış minimumu ve ardışıklık koşulu sadeleştirildi |
| 9 | Taşkın | 0.5 | büyük nehrin taşkın ovası: en yakın nehir hücresinden yükseklik (HAND benzeri; 3 m → tam, 25 m → yok), debi sınıfına göre ova genişliği (3, 6, 12 hücre) ve ağırlık (0.4, 0.7, 1), eğim, yağışın en yağışlı 3 aya yığılması; alçak kıyı (denize 2 hücre, 2-15 m: fırtına kabarması, delta). Etken = 1 − 0.35 × risk |
| 10 | Alan | çarpan | çevredeki ~50 km'de elverişli (≥ 0.5) kara payı: dar bir şerit ya da vadi 0.7, geniş ova 1.0 ("insan yaşamı için yeterli alan var mı") |

**Birleşim:** etkenlerin ağırlıklı geometrik ortalaması (bir etken 0 ise sonuç 0:
telafi edilemez), çarpı kritik dört etkenin (sıcaklık, su, gıda, arazi) en
zayıfının karekökü, çarpı alan etkeni. Kritik terim eklendi çünkü ortalama tek
ağır kısıtı söndürüyordu: 3640 m'deki La Paz ilk denemede 82 puan çıkıyordu.

**Sınıflar** (mutlak puan): Yaşanmaz < 25, Çok zor 25-45, Zor 45-62, Orta 62-78,
Elverişli 78-90, Çok elverişli >= 90; kalıcı buz ayrı. Eşikler ve ağırlıklar
seçimdir; aşağıdaki Dünya örnekleriyle sağlandı.

## Nehir ve göl kıyısı

Su etkeninde nem oranı, nehre yakınlık ağırlığı w (0..1) kadar 1'e yaklaşır
(alfa + w (1 − alfa)); gıda etkeninde AET olası buharlaşmaya (PE) yaklaşır.
Nehirler uygulamada çizilen gerçek çizgilerdir (`data/su.json`, bütün kademeler,
ham ızgara yolu değil). İki seçenek (uygulamada "Nehir çevresi" ayarı):
**Geniş, yumuşak** (varsayılan, debiye göre 2.5 / 5 / 8 hücre, ~9.7 km/hücre,
kosinüsle söner, göl kıyısı 3) ve **Nehrin yanı** (1 / 2 / 3 hücre, keskin). Yeni
modelde seçeneğin etkisi küçük (kara ortalaması 55.4 ve 55.3), çünkü yaşanabilir
bölgelerde su zaten sınırlayıcı değil; asıl fark kurak yerlerde.

## Gerçek dünya bölgeleriyle sağlama (1 Ekim, sahibi: "gerçek dünyadan bazı bölgelere de uygula")

Aynı etkenler, bölgelerin yaklaşık iklim normalleri ve arazisiyle (ezbere, kaba; toprak,
kıyı uzaklığı, nehir erişimi, alan elle). `python yasam/yasam.py` her koşuda basar.
Ölçüt: puan sırası gerçek nüfus yoğunluğu sırasına benziyor mu.

| bölge | puan | sınıf | zayıf yön | gerçek yoğunluk (kişi/km², kaba) |
|---|---|---|---|---|
| Po ovası | 96 | Çok elverişli | | ~250 |
| Kuzey Çin ovası | 96 | Çok elverişli | deniz | ~700 |
| Paris havzası | 91 | Çok elverişli | | ~200 |
| Ukrayna bozkırı | 85 | Elverişli | deniz | ~60 |
| Nil vadisi | 83 | Elverişli | sıcaklık | ~1500 (vadide) |
| Mezopotamya | 82 | Elverişli | sıcaklık | ~150 (nehirde) |
| Etiyopya yaylası | 80 | Elverişli | tehlike (yarık), deniz | ~150 |
| Yunnan yaylası | 72 | Orta | toprak (Acrisol) | ~120 |
| Ganj ovası (Lucknow-Varanasi) | 67 | Orta | sıcaklık (25.5 °C, nişin kenarı) | ~1000+ |
| Amazon ormanı | 42 | Çok zor | sıcaklık, toprak | ~2 |
| Kanada kalkanı | 21 | Yaşanmaz | sıcaklık, gıda | ~0.5 |
| Sibirya taygası | 2 | Yaşanmaz | sıcaklık | ~0.3 |
| Sahra içi | 0 | Yaşanmaz | su | ~0 |
| Tibet platosu (4500 m) | 0 | Yaşanmaz | gıda, arazi | ~2 |

**Sağlamanın bulduğu üç kusur, düzeltildi:**
1. Nil vadisi önce 28 ("çok zor") çıktı: 12 kurak ay cezalanıyordu, oysa nehirden
   sulanan yerde yağışın zamanı önemsiz. Kurak ay ve yığılma cezası artık nehir
   erişimiyle (w) azalıyor.
2. Ganj ovası 56 ("zor"), Mezopotamya 9 ("yaşanmaz") çıktı: en sıcak ay sınırı (28-36
   °C) fazla sertti; ikisi de binlerce yıllık yoğun tarım merkezi ve Xu vd.'nin ikinci
   nüfus tepesi tam bu sıcak ovalarda. Sınır 33-40 °C'ye çekildi.
3. İkinci sıcaklık tepesi yanlış yerdeydi: 27 °C kullanmıştım, Xu vd. ~20-25 °C diyor
   (kaynaktan doğrulandı, 1 Ekim). Düzeltince Nil 65 → 83, Mezopotamya 58 → 82 (ikinci
   nişin içindeler), Amazon 67 → 42 (gerçekte neredeyse boş). Dünyam'da güneydeki sıcak
   ovalar "zor"dan "orta / elverişli"ye çıktı.

**Kalan bilinen sapmalar (düzeltilmedi):** Ganj ovası dünyanın en yoğun yerlerinden ama
67 ("orta"): yıllık ~25.5 °C ile Xu'nun ikinci nişinin üst kenarında; yoğunluğunu muson
pirinç tarımı (yılda iki ürün) açıklıyor, modelde ürün türü yok. Ukrayna elverişli ama
seyrek: yoğunluğu tarih ve siyaset de belirler, endeks yalnız doğal koşullara bakar.
Bunları tek tek sabitlemek ölçütü bölgelere uydurmak olurdu, yapılmadı.

## Toprak gıdanın içinde (1 Ekim, sahibi: "bayağı verimli işaretlenmiş, öyle mi gerçekte de")

İlk dokuz etkenli sürümde toprak ayrı etkendi, ağırlığı 14.5'te 1.5. Güneybatıdaki
1500-2000 m Cwb yaylası (alanın %72'si Acrisol, toprak 0.51) bu yüzden 90 puanla
"çok elverişli" çıkıyordu: toprak puanı toplamı yalnız ~%6 düşürüyordu. Dünya'daki
subtropikal yaylalardan verimli olanlar (Kenya, Etiyopya) volkanik ya da besince
zengin topraklı; Acrisol'lü olanlar (Yunnan'ın kırmızı toprakları) teraslama ve
gübreyle ayakta. Şimdi toprak gıda etkeninin çarpanı: gıda × (0.4 + 0.6 × toprak);
en fakir toprakta bile %40 kalır (otlatma, ormancılık). Ayrı ağırlığı 0 (çift sayım
olmasın), kartta yine görünür. Gıda kritik dört etkenden biri olduğu için etkisi
belirgin. O yaylada medyan puan 90 → 76 ("orta"); içinden geçen nehir vadileri
(Fluvisol) 96 ile öne çıkıyor.

## Hastalık ve taşkın (2 Ekim, sahibi: "bunları da ekle")

İki etken eklendi (yukarıdaki tablo, 8 ve 9). Hastalık önce ağırlık 1 ve tam yükte 0.6
ile denendi: geometrik ortalamada eriyordu, Amazon yalnız 42.0 → 41.7. Ağırlık 2 ve
0.5 ile Amazon 40 (çok zor), Ganj 65 (4 uygun ay), Kuzey Çin 94.7; ılıman bölgeler değişmedi.
Taşkın ağırlığı bilerek küçük (0.5): Dünya'da taşkın ovaları en yoğun yerleşilen yerlerdir,
taşkın bir bedel ama yerleşimi engellemez.

Haritada hastalık tropik güneyde ve Duvar'ın güneyindeki sıcak, nemli ovada (yaz aylarında
4-6 uygun ay) çıkıyor; karanın %35'inde etken 0.9'un altında. Alüvyon ovasının (Fluvisol)
hücre ortalaması 79.2 → 76.6. Taşkın büyük nehirler boyunca ve Duvar eteğinde şeritler hâlinde;
karanın %14'ünde 0.9'un altında.

## Sonuç (kara alanına göre, 2 Ekim, son)

Yaşanmaz %22.7, çok zor %4.3, zor %6.0, orta %42.2, elverişli %15.9, çok elverişli %7.1,
buz %1.9. Kara ortalaması 56.0 puan (1 Ekim'de, iki etken yokken: %23.3, 4.3, 5.9, 37.8,
18.4, 8.4; 56.5). En iyi bölge ~13 °C ılıman ova kuşağı ile Duvar'ın
güneyindeki alüvyon ovası (önülke, `TOPRAK.md`); sıcak güney ovaları "orta / elverişli",
kurak plato "orta / zor", dağlar ve kuzey yaşanmaz.

## Sınırlar ve eksikler

- Yağış bu motorda iki kat fazla mevsimsel (CLAUDE.md §8); kurak ay ve yığılma
  cezaları bunu Dünya'dan fazla vurur.
- Su etkeni neredeyse hiçbir yerde sınırlayıcı değil (0.97): motorun yağışı Dünya'dan
  fazla. Gerçek kurak kuşak az.
- Eksik: kış yağışının kar olarak düşmesi, rüzgâr ve yangın, mineral kaynaklar,
  sıtma dışı hastalıklar (uyku hastalığı, şistozomiyaz). Taşkın yıllık debi sınıfından;
  aylık akış rejimi gelince taşkın mevsimi de ona bağlanabilir.
- Kıyıya uzaklık ızgara hücresiyle (~9.8 km, boylam yönünde 0.8 çarpanı) hesaplanıyor,
  yüksek enlemde kaba.
- Tarımsal verimlilik ayrı katman: `TARIM.md`.
