# SU — Dünyam'ın gölleri ve nehirleri

Buzul geçmişinden (`uretim/buzul/README.md`) sonraki katman. Sayılar `uretim/su/su.json`'da
(makine için), harita `uretim/su/gorsel/su_haritasi.png`. Hepsi iklim motorunun bugünkü
0.25° ikliminden ve su dengesinden türetildi; göl ve nehir elle konmadı.

## Kararlar (27 Eylül, sahibi: "fırça izlerini görmezden gel, gerçekçi bir sayı belirle")

| ne | değer | neden |
|---|---|---|
| arazi | fırça ölçeği (10-30 km) yumuşatıldı (`uretim/su/duzelt.py`) | çizimdeki fırça darbeleri paralel cetvel nehirler ve binlerce minik göl üretiyordu |
| eşik aşınması | 200 m | taşan gölün çıkışı eşiği zamanla kazar; eşiği 200 m'den sığ çukur boşalmış sayılır. Aşınmasız hâlde göller karanın %7.3'ü (3.248 göl), Duvar'ın güney ovası Hazar büyüklüğünde tuzlu iç deniz oluyordu (seçenek görseli 9 Aralık'ta silindi, git geçmişinde) |
| en küçük göl | 300 km² (buzul gölü 100 km²) | küçük lekeler fırçadan |
| göl payı | karanın **%1.68**'i, 95 göl | Dünya %1.8 (HydroLAKES, Messager vd. 2016) |
| nehir | debi ≥ 50 m³/s veri, ≥ 100 m³/s ve ≥ 120 km haritada | kısa yamaç derecikleri kıta ölçeğinde gürültü |
| adalar | ana kıtaya bağlı olmayan karada nehir eşiği 3 m³/s, denize dökülen kol ≥ 60 km, yan kol ≥ 40 km; paralel dereler adada 3 m³/s'den birleştirilir (ana kıta değişmez) | 50 m³/s eşiği adaların bütün nehirlerini siliyordu (takımadada 781 bin km², akış ~90 mm/yıl, en büyük debi ~100 m³/s). Akdeniz adalarının en büyük nehirleri de eşiğin altında: Simeto ~25, Tirso ~17 m³/s. Atlaslar adada nehri boyla seçer. Adalarda kol 7 → 175 (27 Eylül, sahibi: "adalarda su yok") (görsel 9 Aralık'ta repodan silindi, git geçmişinde) |
| paralel kollar | ~35 km (4 hücre) içinde paralel akan kol büyük komşusuna katılır (`nehir.paralel_birlestir`, 4 tur) | yumuşatılmış dağ eteğinde 200 km boyunca 6-12 km arayla birleşmeyen dere tarakları çıkıyordu; Hack yasasına göre 200 km'lik nehrin havzası ~4.000 km², eni 20-25 km. Sahibi: "olabildiğince az". Kol 1488 → 1217, denize dökülen ≥ 50 m³/s ağız 424 → 287, komşu ağız arası medyan 30 → 81 km; yarıçap 2 ve 3 de denendi, 4 en az tarak bıraktı  (görsel 9 Aralık'ta repodan silindi, git geçmişinde) |

## İnce ağ (3 Aralık, `uretim/su/ince_ag.py`; sahibi: "nehirlerin daha doğal görünümlü olması için çalış, sıfırdan")

`data/su.json`'un nehirleri ve göl kıyıları artık **~0,033°'lik (~3,7 km) ince arazide** kurulur;
göllerin kendisi (hangi çukur, seviye, alan, tuzluluk) ve su dengesi aşağıdaki kaba çözümden
değişmeden gelir. Zincir: `uret_su.py` → `rejim.py` → `delta.py` (kaba; `deltalar.json` ve `_disa.pkl`)
→ **`ince_ag.py`** (su.json'u yazar) → `toprak.py`, `tarim.py`, `hayvan.py` (nehir koridorları).

Neden: kaba ızgarada (~10 km) arazi fırça izlerinden temizlenmek için yumuşatılıp rastgele gürültü
ekleniyordu; nehirlerin yeri o gürültüden, kıvrımları sonradan eklenen rastgele bir kaydırma alanından
geliyordu. Mor'un güney eteği gibi düzgün eğimli ovada 50-80 km arayla denize paralel inen bir "dere
tarağı" kalıyordu ve çizgiler kabartmadaki vadileri izlemiyordu.

- **Yüzey:** ince yükseklik (tuvalin ara değeri + sahibin 16k Merak haritasının ayrıntısı; Bitki,
  Toprak, Tarım ile aynı), yumuşatma ve gürültü yok. Tasarım oyukları (plato kolu boğazı, buzul
  olukları, tatlı ve tuz gölü havzaları, `duzelt.py`) aynen eklenir.
- **Yönlendirme:** öncelikli su basma (Barnes vd. 2014), çukurda dip ve tek çıkış (`nehir.yonlendir`).
  Paralel birleştirme ve yana katma yok: ince arazinin kendi eğimi ağı dallandırıyor. Mor'un önünde
  eteğe paralel bir ana gövde kendiliğinden çıkıyor (Ganj ovası gibi önülke nehri) ve dağdan inen
  kollar ona katılıyor.
- **Çizgi:** D8 basamakları yol boyunca Gauss ile düzlenir (σ 1,2 hücre; büyük nehirde debiyle
  ~2,6'ya), birleşme noktaları ve uçlar sabit, sonra RDP. **Rastgele kıvrım yok**: çizgi arazinin
  yolunu izler. Menderes dalga boyu ~11 × yatak eni (Leopold ve Wolman 1960): 1 km enli nehirde
  ~11 km, bu ızgaranın ancak 3 hücresi; çizilmedi.
- **Göl kıyısı:** her göl kaba gölün en alçak ince hücrelerinden öncelikli su basmayla büyür, su
  dengesinin verdiği alana ulaşınca durur; kıyı ince arazinin eş yükseltisi olur. Çizilen alan su
  dengesi alanının %77-109'u (ortanca %97). Önce seviyeyle kesmek denendi: küçük göller 2-4 kat
  büyüyordu (kaba seviye yumuşatılmış araziye göre).
- **Ada:** 2,5 milyon km²'den küçük kara parçası (3 Aralık; önce "en büyük parça dışı", köprüsüz arazide güney kıtası ada sayılıyordu).
- **Kademe:** aynı eşikler (Q, boy); boy D8 yolundan %8 basamak payı düşülerek. 2.120 kol
  (1: 56, 2: 166, 3: 475, 4: 1.423); kaba ağda 1.387 idi (paralel birleştirme yok). Aylık rejim ve
  delta çatalları ince ağda yeniden; delta türleri kaba ağdan.
- Katman payları (Toprak, Tarım, Hayvanlar) yeniden üretildi, 0,3 puandan fazla değişmedi.

Bu bölümün altındaki "Uygulamada" ve "Yöntem" paragrafları kaba ağı anlatır; çizgi ve kıyı için
geçerli olan bu bölümdür. Dünyam'ın yer adları için bu belgedeki eski hikâye adları (Duvar, Alt Kıta)
geçersiz (`girdi/tektonik/HIKAYE.md`).

```bash
python uretim/su/ince_ag.py          # ~1,5 dk; sonra toprak.py, tarim.py, hayvan.py
```

## Uygulamada

`data/su.json` (`uretim/su/disa.py`, `uretim/su/uret_su.py` sonunda yazar; ~210 KB).
Nehirler kol kol: her ağızdan ana kol kaynağa kadar, ona katılan her kol
ayrı. Kademe: 1 = Q ≥ 2000 m³/s ya da ≥ 1500 km (40 kol), 2 = ≥ 600 ya da
≥ 600 km, 3 = ≥ 200 ya da ≥ 250 km, 4 = ≥ 50 m³/s. Uygulama uzaktan yalnız
1'i çizer, yakınlaştıkça (2.6×, 5×, 10×) diğerleri yumuşakça belirir;
"Bütün kollar" hepsini çizer. Kalınlık debiyle akış yönünde artar. Su
denizin kendi renkleriyle çizilir (sığ ton, kıyı köpüğü; büyük kollarda
kıyıdaki gibi hafif ışıltı); tuz gölü kurumuş kum tonu, noktasız ince kıyı.
Nehir çizgisi: basamaklar silinir, köşeler yuvarlanır, sonra bütün ağa
ortak yumuşak bir kaydırma alanıyla kıvrılır (1.6-24 hücre dalga boyu, ovada
tam, dağda yarı genlik; `disa.KaydirmaAlani`). Alan konumun işlevi olduğu
için ana kol ile ona katılan kol birleşme noktasında aynı kayar, bağ kopmaz. Düz arazide (plato tabanı, kıyı ovası) buna 200-900 km dalga boyunda 1-5 hücrelik büyük salınım eklenir (27 Eylül, sahibi: plato nehri "çok düz"); göl ve kıyıdan ~7 hücre içinde söner, ağızlar yerinde kalır. Alanın kendini katladığı kara payı %0.7'den %1.3'e çıktı (Jacobian < 0), yalnız küçük dalgalarda ve görünmüyor. Göle ya da nehre dokununca
kartta alan/derinlik/yüzey ya da o noktadaki debi. **Veri iş akışı
(veri.yml) bu dosyayı üretmez**: iklim değişirse yukarıdaki komutlar elle
koşulur.

## Su bütçesi (kara, alan ağırlıklı)

Yağış 958 mm/yıl, buharlaşma 652, akış **307** (akış/yağış 0.32; Dünya
karası ~0.35-0.40).

## En büyük nehirler

| debi (m³/s) | boy (km) | havza (km²) | kaynak | ağız |
|---|---|---|---|---|
| 19.510 | 2.064 | 0.56 milyon | 11 (Alt Kıta orta kuşağı) | 3.1°K 18.3°D |
| 14.938 | 3.507 | 2.63 milyon | 7 (Alt Kıta doğu kıyısı sırası) | 26.3°K 4.1°D |
| 14.808 | 2.960 | 2.82 milyon | 10 (Güneybatı platosu) | 18.2°K 20.6°B |
| 13.964 | 1.430 | 0.46 milyon | 10 (Güneybatı platosu) | 2.1°K 28.6°B |
| 12.419 | 1.609 | 0.64 milyon | meseta (İber yaylası) | 37.0°K 11.7°B |
| 11.976 | 4.275 | 2.46 milyon | 5 (İber kuzey sırası) | 26.6°K 32.2°B |
| 10.858 | 1.101 | 0.29 milyon | yarımada (Yarımada omurgası) | 1.6°K 9.7°B |
| 8.196 | 758 | 0.17 milyon | yarımada (Yarımada omurgası) | 4.4°K 2.6°B |

Karşılaştırma: Mississippi ~17.000, Ganj-Brahmaputra ~38.000, Kongo ~41.000 m³/s.
Duvar'ın güneyindeki ova kuru bir ova olarak kaldı: Duvar'dan inen sayısız
dere eteğe paralel akan ova nehrinde birleşip iç denize dökülüyor (Ganj
ovası gibi).

## Plato kolu, tatlı göl ve tuz gölü (sahibin isteği, kurgu)

Sahibi haritaya çizdi: "bozkırda platoya büyük bir kol, o kadar dağ var
oralarda"; sonra "platoya göl", "ikisi birlikte, tatlı göl 10.000 km²",
"küçük tuz gölü". Tasarımlar `uretim/su/duzelt.py`'de (`KURGU_NEHIRLER`,
`TATLI_GOL`, `TUZ_GOLU`); göl seviyeleri ve debiler yine su dengesinden.

- **Plato kolu:** plato doğusundan (49.4°K 17.5°D) batıya plato boyunca
  akar, 1'in güney ucu ile Duvar'ın batı ucu arasındaki ~2.250 m'lik sırtı
  bir boğazla keser, iç denize (36.4°K 8.0°B) dökülür. Yol çizilen hattın
  ~100 km'lik koridorunda en alçak geçitten geçer. Hikâye: öncül nehir;
  sırt yükselirken yatağını kazdı (İndus, Arun, Kolorado gibi), buzul
  erimesinde taşan plato suyu boğazı derinleştirdi.
- **Tatlı göl (10.066 km², 248 m derin, 792 m'de):** boğaz ağzının önünde,
  sert kaya eşiğinin tuttuğu bir çöküntü havzası. Nehir onu besler (yılda
  14.5 km³), yüzeyinden ~6.8 km³ buharlaşır, kalanı eşikten boğaza taşar:
  **~260 m³/s**. Platonun tek büyük tatlı suyu. Balkaş'ın üçte ikisi.
- **Tuz gölü (4.050 km², 102 m derin, 667 m'de, kapalı):** kuzeydeki
  dağlardan (2) inen kolun aşağı ucunda (48.5°K 14.5°D). Kol yılda ~2.6 km³
  getirir, göl bunu buharlaştıracak büyüklükte dengelenir ve taşmaz; kol
  artık plato koluna katılmaz. Büyük Tuz Gölü (Utah) boyutunda.
- **Su bütçesi sınırı:** plato kurak (yağış ~230-290 mm, açık su yılda
  ~970 mm buharlaştırır); nehrin suyu çevre dağlardan. Eski büyük tuz gölü
  (18.500 km²) yılda 12.5 km³ harcardı, tatlı göle yetecek su kalmazdı; bu
  yüzden tuz gölü küçük seçildi. Daha çok su istenirse 9 yarığının kapalı
  tuz gölleri (~46 km³/yıl) plato koluna bağlanabilir; o zaman o göller
  tatlanır ya da kurur.
- Ağızda, boğazdan sonra kıyı ovasının kollarıyla: 8.160 m³/s.

## Göller

- **Köken:** 51 buzul gölü (moren seti; Duvar'ın güney eteğinde dar, uzun,
  Garda/Como türü), 5 yarık gölü, 39 havza gölü. 24 tanesi kapalı ve tuzlu.
- **En büyükler:**
  - Duvar'ın kuzey eteğindeki kapalı havzada (35.7°K 27.4°D, 1.820 m)
    81.900 km², 404 m derin **tuz gölü**: Duvar'ın kuzey yüzünün eriyen
    kar ve buz suyu kurak platoda burada biter (Tarım havzası ve eski Lop
    Nur türü; Aral'ın 1960 öncesi 68.000 km²).
  - Alt Kıta orta kuşağında 78.400 km² tatlı göl (224 m derin, 1.370 m'de;
    Victoria'dan büyük).
  - 9 boyunca 73.800 km² kapalı tuz gölü (44.8°K 28.9°D).
  - 9 yarığının güney ucunda 56.800 km², **557 m derin** yarık gölü (Baykal
    türü, tatlı); kuzey ucunda 42.200 km² kapalı yarık gölü.
  - 2'nin dağlarında 814 m derin bir dağ gölü.
- Buzul çağında buzun kazıdığı yerlere oyulan 84 oluktan 66'sı su tutuyor,
  51'i 100 km² üstünde. Duvar'ın kuzey yüzündekiler (kurak plato) çoğunlukla
  kuru ya da kapalı.

## Deltalar (27 Eylül, `uretim/su/delta.py`)

Nehrin çökel akısı ile ağızdaki dalganın dengesi. Çökel BQART'tan
(Syvitski ve Milliman 2007: debi, havza alanı, en yüksek nokta, havza
sıcaklığı, buzul payı, göllerin tuttuğu pay); dalga ağızdaki yıllık rüzgâr
hızı ve açık su mesafesinden (SPM 1977). Gösterge X = çökel / H^2.4
(Nienhuis vd.); eşikler Dünya örnekleriyle kaba ayarlı (Mississippi ~300,
Nil ~45, açık kıyıda küçük nehir ~1). **Gelgit bilinmiyor** (Dünyam'ın ayı
tanımlı değil): Ganj türü gelgit deltası değerlendirilemez.

- 160 delta (ikisi takımadada): 17 nehir baskın (kuş ayağı / loblu), 62 yay biçimli, 81 küçük;
  30'u göle dökülür (paralel kollar birleşince 132'den arttı: birleşen kolun çökeli eşiği aşıyor). Sayılar `uretim/su/deltalar.json`.
- En büyükler: ova nehri (26.3°K 4.1°D, iç deniz) yılda ~730 milyon ton,
  Ganj-Brahmaputra'nın doğal hâli ~1.000; güneybatı platosu nehri
  (18.2°K 20.6°B) ~720, çok korunaklı kıyı (H ~0.5 m); Alt Kıta'nın büyük
  nehri (3.1°K 18.3°D) ~270.
- İç deniz korunaklı (dalga ~0.5-1 m): büyük deltaların çoğu orada.
  1'den gelen en büyük debili nehir (37.1°K 11.7°B) açık, dalgalı kıyıya
  (~3 m) döküldüğü için yalnız küçük, dalga baskın delta yapar.
- Göl deltaları: plato kolunun tatlı göle girdiği yerde (~30 Mt/yıl,
  Selenga-Baykal türü) en büyüğü; kapalı tuz göllerinde iç deltalar.
- Uygulamada: ağızda yelpaze gibi açılan 2-5 kol (96 delta; tepe ağızdan
  12·Qs^0.45 km yukarıda). **Kolların yeri ve biçimi tasarımdır**: ~10 km'lik
  arazi dağıtıcı kolları çözmez; deltanın varlığı ve büyüklüğü hesaptan.
  Nehir baskın 1., yay biçimli 2., küçük 3. kademede görünür. Dokununca
  kartta Delta satırı. Yeniden üretmek: `python uretim/su/delta.py` (uret_su.py'den sonra).

## Aylık akış rejimi (2 Ekim, `uretim/su/rejim.py`)

Her kolun aşağı ucunda 12 aylık debi, yıllık ortalamanın yüzdesi (`su.json` → `nehirler[].r`).
Nehre dokununca kartta "Akış" satırı: en çok ve en az akan ay, 12 küçük çubuk (seçili ay açık).

    python uretim/su/rejim.py      # ağ _disa.pkl'den, yalnız aylık kaynak yeni; ~30 sn
    python uretim/su/delta.py      # rejim.py su.json'u baştan yazar, deltalar yeniden eklenir

Yöntem: `akim.py`'nin aylık yüzey akışı (kar erimesi; buzul akışı 0 °C üstü aylara sıcaklıkla
dağıtılır; göl yüzeyinde o ayın yağışı eksi göl buharlaşması) her ay ağ boyunca ayrı biriktirilir.
Aşağı uçta iki doğrusal hazne: akışın yarısı yolculuk haznesinden (τ = 0.5 + yol boyu / 2000 km ay;
yukarıda göl varsa göl payına göre +4 aya kadar), yarısı ayrıca 4 aylık yeraltı haznesinden
(taban akışı; küresel taban akışı payı ~%60, Beck vd. 2013, 3394 havza). Hazneler aylık adımla
kararlı döngüye oturtulur, yıllık ortalama korunur (sağlama: bütün kollarda ortalama %99.8-100.2).

| ağızda debi (m³/s) | boy (km) | en çok | en az | oran |
|---|---|---|---|---|
| 19.496 | 2.067 | Ağustos (×2.1) | Nisan (%32) | 6.5 |
| 15.143 | 3.551 | Mayıs (×1.5) | Mart (%71) | 2.1 |
| 14.785 | 3.056 | Eylül (×2.1) | Mayıs (%39) | 5.5 |
| 13.958 | 1.469 | Ağustos (×2.2) | Nisan (%23) | 9.7 |
| 11.976 | 4.341 | Eylül (×1.5) | Nisan (%58) | 2.5 |
| 10.119 | 2.153 | Mayıs (×3.0) | Mart (%30) | 10.0 |

Büyük ve orta kollarda (kademe 1-2) oran ortancası 12.4; Dünya'da Ren ~2, Mississippi ~3, Ganj
ve muson nehirleri ~10-20. Yaz sonu tepeli rejimler muson yağışından, Mayıs-Haziran tepeli
olanlar Duvar'ın kar erimesinden.

Düzeltmeler: tek hazne ile büyük nehirler kurak ayda sıfıra iniyordu (oran 280); taban akışı
eklendi. Hazne önce Fourier ile çözülüyordu; 12 aylık dizide Nyquist bileşeni bozulup tek tek
ayları sıfıra kırpan bir salınım üretiyordu, aylık adıma geçildi.

Sınırlar: taban akışı payı her yerde 0.5 (kireçtaşı, kurak havza ayrımı yok), bu yüzden hiçbir
kol tamamen kurumuyor; gerçek kurak bölge dereleri (vadi) kurur. Göl depolaması ayrıntılı
değil (yalnız τ'ya ekleme). Taşkın riski (`yasam.py`) henüz yıllık debi sınıfından.

## Yöntem ve sınırlar

- **Akış** (`uretim/su/akim.py`): aylık kar kovası (uygulamayla aynı eşikler) ve
  toprak kovası (150 mm); buharlaşma gücü Oudin vd. 2005 (gezegenin
  ışınımı ve sıcaklık); göl buharlaşması tamamlayıcı ilişkiyle
  (E_göl = 2·PE − AET, Bouchet 1963 / Morton 1983): kurak havzada ~1000 mm.
- **Göller** (`uretim/su/gol.py`): taşma ağacı (Fill-Spill-Merge, Barnes vd.
  2021 benzeri). Göl, yatağındaki Σ(E − P + R) gelen akışa eşitlenince
  dengede; fazla eşikten kardeş çukura ya da denize taşar.
- **Nehirler** (`uretim/su/nehir.py`): göllü yüzeyde öncelikli su basma; aşınmış
  çukurda su dibe inip tek kanalla çıkar; yan yana paralel akan küçük dere
  büyüğüne katılır. Çizim: basamaklar Ramer-Douglas-Peucker ile silinir,
  çok ölçekli kıvrım ve Chaikin (belirlenimci tohum). **Kıvrımlar
  tasarımdır**, arazinin ~10 km çözünürlüğünün altındaki ayrıntı ölçülmedi.
- Sınır: aylık akış rejimi (hangi ay taşar) henüz hesaplanmadı; göllerin
  kıyı çizgisi ~10 km hücrelerden.

Yeniden üretmek:

```bash
python uretim/buzul/iklim_kos.py --res 0.25 --cikti uretim/buzul/_iklim_bugun025.npz   # ~16 dk; 8 Aralık'tan beri aylık rüzgârı da (U, V) yazar, yaşam katmanlarının ince yağışı için
python uretim/buzul/iklim_kos.py --res 0.5 --dT -6 --deniz -120 --egiklik 22 --cikti uretim/buzul/_iklim_6e22.npz
python uretim/su/akim.py uretim/buzul/_iklim_bugun025.npz
python uretim/su/uret_su.py
```

## Delta çatalları çizilen nehirden (10 Aralık)

Sahibi: "Delta ağızlarına bak"; görselle seçtiği "Yeni, küçük yelpaze". Önceki çatallar (delta.catallar, ince ağda da)
tepeyi akış ağının hücresinden, hedefi herhangi bir kıyı hücresinden (başka koy ya da göl dahil) seçip karanın üstünden
100 km'yi aşan eğriler çekiyordu: kollar karada bitiyor, birbirini kesiyor, ana nehirden kopuk başlıyordu. Harita
kıyısında delta çıkıntısı olmadığı için kol düz kıyıya karanın üstünden ulaşmak zorunda; bu yüzden yelpaze küçük
tutuldu. `ince_ag.deltalar_cizgiden`: ana kol, deltanın kaba ağzına 40 km içinde aynı suya dökülen çizilen en büyük
nehir; yan kollar onun son r km'sinden (r = 8·Qs^0,45, en çok 25 km) iki yana çatallanır, ağzın yakınında aynı su
kütlesinin kıyısına iner; ana kolu ve birbirini kesmez, yolun %75'inden önce suya giren atılır. 132 deltanın 31'inde kol
çizilir; ötekiler kolsuz kalır (kartın Delta satırı). Yalnız deltaları yeniden kurmak:

    python uretim/su/ince_ag.py --deltalar     # sonra kaya ve aşağısı (kaya deltayı alüvyon sayar), görünüm
