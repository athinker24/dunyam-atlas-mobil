# DURUM — aktif durum (her oturumun başında oku)

Son güncelleme: 24 Kasım 2026, bulut oturumu (`deney-akdeniz-2` main'e birleşti). Bu dosya "şu an
neredeyiz" sorusunun cevabıdır; kalıcı bilgi `CLAUDE.md`'de, gece bakımının
ayrıntısı `GECE.md`'de. Oturumu bitirirken bu dosyayı güncelle.

## Çalışma biçimi (26 Eylül'den beri)

Sahibi bu proje için artık bilgisayar kullanmayacak: iş **yalnız GitHub ve
mobil Claude Code** (bulut oturumu) üzerinden yürür. Sonuçları:

- **Tek kaynak bu repo.** `motor/` ve `dunya/` artık kopya değil, asıl
  hâldir. Asıl proje ("Proje 3") 26 Eylül itibarıyla bu repoyla aynı ve
  arşiv olarak kalır; `_senkron_kontrol.py` yalnız bir gün oraya dönülürse
  işe yarar.
- **Dünya doğrulaması artık koşulamaz.** `test_climate.py` ve Dünya
  referans verisi (`rasterio` ister) masaüstünde. Motor değişikliği burada
  yalnız iç tutarlılık kontrolleri (12 madde) ve uygulama testiyle
  sınanır. Motorun fiziğine dokunan bir değişiklikte bunu sahibine söyle.
- **Arazi değişikliği şu an bilgisayar ister.** `.glb`'den gezegen tuvalini
  üreten `_mk_heightmap.py` ve akıntıları kıyıdan türeten `_akinti_kur.py`
  yalnız masaüstünde. Sahibi yeni arazi verirse önce bu ikisinin repoya
  taşınması gerekir (kanal ve üç kıyı girintisi `_heightmap_kaynak`'ta
  yazılı; taşınan sürüm onları korumalı). Kabartma görseli zaten repoda
  (`kabartma_kaydet.py`).
- `baslat.bat` ve `tunel.bat` yalnız Windows içindir; yayın Cloudflare'den.

## Sıradaki iş: eksikleri repoya taşımak (27 Eylül planı)

Bu dosyalar yalnız bilgisayarda; bulut oturumu onlara ulaşamaz. Bir kez
bilgisayardan (GitHub web arayüzünden yükleyerek ya da masaüstü Claude
Code'la) bir dala konmaları gerekir, sonrası bulutta yürür:

1. `_mk_heightmap.py` ve `worldinfo/` içindeki en yeni arazi kaynağı
   (`.glb` ya da 16 bit PNG). Repoya alınırken kanal ve üç kıyı girintisi
   (`_heightmap_kaynak`) korunmalı; bulut oturumu bunu yeniden üretip
   bugünkü `dunya/dunyam_heightmap.png` ile karşılaştırarak doğrular.
2. `_akinti_kur.py` (yalnız kıyı değişirse gerekir).
3. İsteğe bağlı: `test_climate.py` ve Dünya referans verisi. Referans
   `rasterio` istiyor ve büyük; repoya girip girmeyeceği boyutuna bakılarak
   karar verilir.

## Şu an yayında olan

- `main`: `yalniz-repo` ve `tektonik` dalları birleşti (26 Eylül). Uygulama
  dosyaları 60a4674'ten beri aynı; telefonda değişen yok. Veri sürümü
  `f773654851` (üretim 26 Eylül 05:57 UTC). İklim sayıları 25 Eylül'den beri
  aynı (`dunyam.json` → `_guncel_durum`).
- Son eklenenler, telefonda görüldü:
  - Günlük sıcaklık: gündüz/gece, ayın tipik tepesi/dibi, 30 yılda bir rekor
    (Sıcaklık sekmesinde Ortalama/Gündüz/Gece/Tepe/Dip; kartta bant ve satır).
  - Deniz dokusu: sığ/derin tonu, eşderinlik çizgileri, kıyı köpüğü. Yalnız
    görünüş; "derinlik" kıyıya uzaklıktır, batimetri değil. Ayarlarda
    "Deniz dokusu" anahtarı.
  - Deniz kartı: her sekmede denize dokununca su sıcaklığı, aylık rüzgâr ve
    Beaufort şeridi, buz ayları, tropikal fırtına koşulu (yalnız eşik),
    yakındaki akıntı, yağış, en yakın kara.
- Açık kalan karar yok. Doğu kıyı savanı bilerek bırakıldı (`_dogu_kiyi_savan`).

## Tektonik hikâye (26 Eylül, `main`'de)

Arazideki dağ, plato ve havzalardan geriye dönük kurulan levha hikâyesi.
Başka bir oturum ya da yapay zekâ için giriş noktası **`tektonik/OZET.md`**
(makine için `tektonik/ozet.json`); ikisi `tektonik/ozet.py` ile modelden
üretilir, elle düzenlenmez. Bölge bölge kararların gerekçesi `TEKTONIK.md`.
Model `tektonik/levhalar.py` (13 kapalı levha, Bird 2003 sınır sınıfları),
haritalar `tektonik/harita.py` (Equal Earth ve küreler). Okyanus içindeki
sırt, hendek ve üçlü kavşaklar **tasarımdır**, araziden ölçülmedi.

Açık karar yok: kaçış bloğunun ve 9'daki Baykal tipi yarığın ayrıntısını
sahibi Claude'a bıraktı ("sen belirlersin"), ikisi kesin. Buzul geçmişi `BUZUL.md`'de.

## Buzul geçmişi (27 Eylül, `buzul` dalında)

Giriş noktası **`BUZUL.md`**. Karar: buzul çağı −6 °C, eğiklik 22°,
deniz −120 m; ovalarda kıta buz örtüsü yok (kurak, kar çizgisi yüksek).
Sonuç dağ buzulu: doruğunda karanın %6.7'si buz, bugün %2.2. İzler: 172
moren seti gölü adayı (26 büyük, çoğu Duvar'da), 12 fiyort (kuzey kıyısı),
~3.000 sirk. Göller ve nehirler `SU.md`'de.

## Göller ve nehirler (27 Eylül, yayında)

Giriş noktası **`SU.md`**. Karar: fırça izleri yumuşatıldı, eşik aşınması
200 m, 300 km² altı göl yok. Göller karanın %1.68'i (95 göl). Sahibin
isteğiyle (kurgu) plato kolu boğazla iç denize, boğaz ağzında 10.066 km²
tatlı göl, kuzey kolunun ucunda 4.050 km² tuz gölü. Uygulamada su katmanı
(27 Eylül): ana kollar / bütün kollar, dokununca göl ve
nehir bilgisi. Deltalar (160 delta, uygulamada çatallı ağızlar). Su deniz renkleriyle çizilir. Nehir çizgisi bütün ağa ortak kaydırma alanıyla kıvrılır, düz arazide (plato) 200-900 km'lik büyük kıvrım (sahibi: "çok düz"). Paralel dere tarakları birleştirildi (~35 km, sahibi: "olabildiğince az"). Adalarda ayrı eşik (3 m³/s, ≥ 60 km): takımadada 175 kol (sahibi: "adalarda su yok"). Aylık akış rejimi 2 Ekim'de eklendi (`su/rejim.py`, SU.md). Sıradaki: göl/nehir adları (sahibi verirse).

## Ansiklopedi yönü (27 Eylül, sahibi)

Uygulama bir ansiklopediye büyüyecek: iklim, dağlar, nehirler, toprak,
bitki örtüsü, ileride hayvanlar ve canlılar. Karar: özellikler şimdilik
mevcut sekmelere yerleştirilir, hepsi bitince gruplar hâlinde yeni iskelet
kurulur. Merak Planet Advisor'dan eksikler sırası: **bitki örtüsü (yapıldı,
`BITKI.md`) → toprak (yapıldı, `TOPRAK.md`) → yaşanabilirlik (1 Ekim'de dokuz etkenli puana baştan yazıldı, 2 Ekim'de hastalık ve taşkın eklendi, `YASAM.md`) → tarım (yapıldı, `TARIM.md`)**;
toplumlar/zincir en sona, "olası okuma, tahmin değil" etiketiyle. Sahibi
yaşanabilirliği insana özgü değil, genel koşullar olarak istedi (28 Eylül);
ilk sürüm yalnız net birincil üretimdi ve her yer "çok elverişli" çıktı, o yüzden
dokuz etkenli puana yazıldı (`YASAM.md`). Tarımsal verimlilik ("yalnız toprak türü
belirlemez") 1 Ekim'de ayrı katman oldu (`TARIM.md`). Toprak, yaşanabilirlik ve tarım
veri.yml ile üretilmez, elle koşulur. Sahibinin sırası (2 Ekim): hastalık ve taşkın (yapıldı) →
nehir akış rejimi (yapıldı) → arayüzün gruplanması (yapıldı: A düzeni, dört bölüm ve
çipler, keskin köşeler) → hayvanlar (yapıldı: topluluklar ve tür zenginliği, `HAYVAN.md`). Dördü üst üste dallarda,
en üstteki `hayvanlar` hepsini taşır; birleştirilmedi. Ansiklopedide kalan: toplumlar/zincir
("olası okuma, tahmin değil" etiketiyle; Toplum bölümü şimdilik pasif).

## Tektonik katman (27 Eylül)

Arazi sekmesinde "Yükseklik / Levhalar". Levhalar, sınırlar ve volkan
kuşakları; kural ve kaynaklar `TEKTONIK.md` sonunda. Veri
`python tektonik/uygulama.py` ile (levha modeli değişirse elle koşulur).
Merak Planet Advisor incelemesi askıda (sahibi: "bu bi dursun").

## Yayın (Cloudflare) — 26 Eylül'de öğrenilen

`main`'e push'lar bir süre üretime gitmedi: Cloudflare'in üretim dalı `main`
değildi, `main` yalnız önizleme olarak derleniyordu. GitHub'daki "Workers
Builds" onay işareti yeşil olsa da yayın olmuyordu. Sahibi Cloudflare'de
Settings → Build → Branch control → üretim dalı = `main` yaptı, düzeldi.
Bir değişiklik telefona gelmiyorsa önce Cloudflare → Deployments'ta yeni kayıt
var mı bak. Telefonda: uygulamayı tamamen kapatıp aç; veri sürümü
değişmediyse "Güncellemeleri denetle" yalnız "Güncel" der, kodu yenilemez.

## Bilgisayarda (masaüstü, asıl proje "Proje 3") — BİTTİ

26 Eylül masaüstü oturumunda 1, 2, 4 ve 5 kapandı; 3'ü sahibi atladı
(`_atlas.py` kullanılmıyor), 6 bırakıldı.

1. **Ayrışmalar asıl projeye taşındı.** `motor/`'dan 6 dosya
   (`circulation`, `grid`, `maritime`, `moisture`, `monsoon`, `sanity`),
   `dunya/`'dan 2 (`dunyam.json`, `dunyam_heightmap.png`); Windows klonundan
   bayt bayt, satır sonlarına dokunulmadan. Projedeki eski hâlleri
   `Proje 3/out/_yedek_oncesi/` altında.
   - Farklar satır sonu gürültüsüyle şişik görünüyordu; normalize edilmiş
     gerçek değişiklik: `monsoon` 3, `maritime` 14, `circulation` 15,
     `sanity` 31, `grid` 32, `moisture` 209 satır.
   - `kabartma_kaynak.jpg` **taşınmadı**: eşleme listesinde yok, projede onu
     okuyan kod yok. İstenirse tek kopyalama.
   - `_senkron_kontrol.py`: fark yok, çıkış 0.
   - `test_climate.py` kopyalamadan önce ve sonra: ikisi de **68/68**, çıkış
     0, test listesi ve sonuçları birebir aynı. Tek fark üç yeni
     `RuntimeWarning` idi (aşağıya bak).
2. **Koşulmadı** ve bundan sonra da koşulmayacak: `_repo_senkron.py --yaz`,
   `_egri_kur.py --yaz`, `_mk_heightmap.py`. Üçü de repodan taşınan işi geri
   alır. Asıl projede bu yasak üç yere yazıldı: `HANDOFF.md` başına ⛔
   uyarısı, `CLAUDE.md`'ye kalıcı not, oturum hafızası.
3. **Atlandı** (sahibi: "`_atlas.py`'yi kullanmıyorum"). Palet karşılaştırması
   hâlâ duracaktır, beklenen.
4. `_atlas.py`'nin yazdığı `atlas.json` bu repoya **kopyalanmadı**.
5. **Windows'ta denendi, GECE 41 ve 22 kapandı.**
   - `baslat.bat`: dinleyen adres `127.0.0.1`. Bu makineden `/` ve
     `/index.html` 200, `/.git/HEAD` 200 (tasarım gereği depo kökü);
     **yerel ağdan bağlantı kurulmuyor.** Geçti.
   - `tunel.bat`: genel adreste `/index.html` ve `/` 200; `/.git/HEAD`,
     `/motor/`, `/motor/sanity.py`, `/dunya/dunyam.json` hepsi **404**;
     `/data/atlas.json` 200 (uygulama verisi). Geçti.
   - Klavye: `+` yakınlaştırdı, `0` kıtaya sığdırdı, `→` kaydırdı, tıklayınca
     kart açıldı, `Esc` kapattı. Dördü de görüntüyle doğrulandı.
   - **Bulunan kusur ve düzeltmesi:** `tunel.bat`'ın yerel sunucusu
     `--bind 127.0.0.1` kullanmıyordu (`baslat.bat` kullanıyor), yani tünel
     açıkken `site/` yerel ağa da açılıyordu. Ölçüldü: dinleyen adres `::`.
     Düzeltme `tunel-yerel-bind` dalındaydı; `yalniz-repo` ile `main`'e girdi.
   - Not: `.bat`'ları otomatik başlatırken `Start-Process` çalışma dizinini
     devralmıyor; tam yol verilirse ikisi de sorunsuz koşuyor. Betiklerde
     kusur değil.
6. **Bırakıldı** (sahibi: "şimdilik"). Nem korunumu (`conserve_moisture`)
   Dünya doğrulamasında hiç denenmedi (§8); asıl projede Dünya'ya karşı bir
   koşu değerli olur.

## Sahibinin kararını bekleyen

- **Servis çalışanı bir kez normal tarayıcıda görülmeli.** Gömülü tarayıcı
  panelinde kaydolmadı: konsolda iki "script alınamadı" hatası, kayıt sayısı
  0. Sunucu tarafı sağlam — `sw.js` 200 dönüyor, bağlam güvenli (localhost),
  `navigator.serviceWorker` var. Panelin kısıtı olması kuvvetle muhtemel
  (telefonda çalışıyor) ama **doğrulanmadı**: `baslat.bat` ile açıp
  konsola bakmak yeter.
- **`durum-duzelt` dalı artık bayat** (yalnız DURUM.md'ye "şunları yap"
  notları; hepsi yapıldı). Birleştirilirse bitmiş işi geri yazar.
  Silinebilir.

### Küçük, eskiden beri bekleyenler

- Akıntı uzaklığındaki Dünya sabiti (111.32 / 110.57 km/derece) giderildi:
  `motor/temperature.py` artık `radius_km × π/180` kullanıyor. Dünyam yarıçapı
  6371 km olduğundan fark çok küçük; veri.yml yeni veriyi üretir. Asıl projeye
  de taşınmalı (§7.6).
- Aylık sıcaklığı 2 baytla saklamak (kartta sınıf/klimagram çelişkisi
  karanın %2.1'inde, en çok 0.16 °C). Öncelik düşük.
- Küresel ortalama 15.1 °C (girdi 14). Öneri: dokunma.
- Birleşmiş eski dallar: `gunluk-sicaklik`, `deniz-deneme`, `deniz-yumusak`,
  `deniz-kart`, `durum`, `sanity-okyanussuz`, `durum-masaustu-bitti`,
  `tunel-yerel-bind`, `yalniz-repo`, `tektonik`, `durum-duzelt` (bayat),
  `buzul`, `su`, `su-katmani`, `delta`, `su-gorunum`, `nehir-kivrim`,
  `nehir-deneme` (boş). Silmek
  sahibinde (bulut oturumunun silme izni yok, 403).

## Kurallar (hatırlatma)

- `main`'e push = telefona yayın. `main`'e yalnız sahibi "Main'e birleştir"
  deyince girilir; iş önce bir dalda, test yeşil olunca ileri sarma.
- İklim parametresi sahibinin kararı olmadan değişmez; seçenekler PNG ile.
- Bulutta `test/uygulama_test.js`'in "güncelleme denetimi yeni veride
  yeniler" maddesi yerelde zaman aşımına düşüyor (değişmemiş `main`'de de);
  GitHub'da geçiyor. Karar GitHub'daki `uygulama testi` sonucudur.

## Genel temizlik (1 Ekim)

Git'te izlenen ama `.gitignore`'da olan `su/_goller*.pkl` önbellekleri (3 MB; yalnız yazılıyor, hiçbir yerde okunmuyor) ve hiçbir belgede ya da kodda adı geçmeyen 11 önizleme PNG'si (~13 MB) silindi. Kullanılmayan değişken ve import'lar temizlendi (`pyflakes` temiz). Katman çıktıları ve 31 tarayıcı testi değişmedi. Not: `toprak/toprak.py` `su/_disa.pkl` ister; bu dosya git'te yok, `su/uret_su.py` üretir.

## Tarımsal verimlilik (1 Ekim, `tarim-verimlilik` dalında)

Arazi → Tarım: ısı, su, toprak, arazi dört etkeni; iki varyant (nehirle sulamalı varsayılan, yalnız yağmur). `tarim/tarim.py`, `TARIM.md`. `veri.yml` üretmez. Çok yüksek payı %23.4, 14.8 puanı Duvar'ın güneyindeki alüvyon ovası (bilerek verimli). Kalıcı donmuş toprak ve toprak eşlemesi düzeltildi (Yakutsk 14, Amazon 54). Birleştirilmedi.

## Yeni tektonik hikâye (23 Kasım, `tektonik-yeni-hikaye` dalı; main'e birleşti, YAYINDA)

Sahibin paketi (`atlas_tektonik_paket.zip`): `tektonik/HIKAYE.md`, `tektonik/kaynak/` (levha kimliği 8k,
hızlar, amaçlanan sınır türleri), yeni ana arazi `worldinfo/dunyam_ana_16k.png`. Tektonik katman yeni hikâyeye
geçti (`levhalar.py` yeniden yazıldı, `ozet.py`/`harita.py` yeni adlarla, OZET.md yeniden üretildi);
TEKTONIK.md'de "YENİ HİKÂYE" bölümü, eski bölümler GEÇERSİZ işaretli. Arazi: yalnız Köprü Kıstağı (164 tuval
pikseli) elle girildi; `_mk_heightmap.py`, `_egri_kur.py`, `_akinti_kur.py` repoda olmadığı için koşulmadı,
eğri ve akıntılar değişmedi (gerekçe `_heightmap_kaynak`). Diğer katmanlar (su, bitki, toprak, yaşam, tarım,
hayvan) kıstak için yeniden üretilmedi. Bird ile amaçlanan türün ayrıldığı yerler TEKTONIK.md'de: en belirgini
Kuzey / Doğu Okyanusu (hikâyede yanal, hızlarla dalma).

## Yeni ana arazi (23 Kasım, `arazi-ana` dalı; 24 Kasım main'e girdi, yerini `arazi-ana-2` aldı)

Sahibin paketi (`atlas_ana_paket.zip`): Merak ana haritasından (16k, Köprü Kıstağı dahil, kıyı v2) sahibin
kendi kaydıyla üretilmiş tuval, doğrusal eğri (en yüksek 5390 m), yeni kabartma görseli. Akıntılar elle
denetlendi (`_akinti_kur.py` yok): karaya düşen nokta yok, kıyıdan 50 km'den çok uzaklaşan 3 nokta geri
çekildi. Bütün katmanlar yeniden üretildi; 12/12 tutarlılık, 36/36 test.
Main'e göre (alan ağırlıklı): kara payı %6.9 → %6.7; A 11.5 → 11.9 (Aw 8.6 → 10.2), B 13.0 → 8.4
(BS 12.9 → 8.3), C 41.4 → 44.9, D 26.4 → 31.2, E 7.8 → 3.8. Her iki arazide de kara olan hücrelerin
%61'i sınıf değiştirdi. Bozkır bölgesi (37-49°K, 5°B-28°D): BS %43 → %20, yağış ~460 → ~700 mm
(0.25° koşuda 681 mm). Sebep: arazi alçaldı (main'in çapalı eğrisinde batı sırtı ~5000 m, yeni haritada
3000-3600 m) ve sırt 36°K'de 1400 m'ye iniyor.
Düzeltmeler: `tektonik/ozet.py` dağ listesine `no` geri eklendi (`su/uret_su.py` ve `buzul/izler_ciz.py`
okuyor; yeni tektonik özette düşmüştü, main'de de bozuk); `su/duzelt.py` deneme dallarındaki tatlı göl
düzeltmeleriyle (yoksa 95 milyon km²'lik sahte göl).

## Ana arazi son sürüm (23 Kasım, `arazi-ana-2` dalı, 24 Kasım main'e birleşti, YAYINDA)

Sahibin bozkır düzeltmeli son sürümü: Kaynak Sırası'nın güney ucunda iç deniz kıyısı yükseltildi (34.4-38.3°K,
8.9°B-1.2°D ortalama +700 m, 36°K gediği kapandı); doğrusal eğri, en yüksek 5490 m. `arazi-ana`nın düzeltmeleri
(ozet `no`, `su/duzelt.py`) ve göl dokunma testi düzeltmesi bu dalda. 12/12 tutarlılık, 36/36 test.
Main'e göre: kara payı %6.9 → %6.6; A 11.5 → 11.7, B 13.0 → 10.1 (BS 12.9 → 10.0), C 41.4 → 44.8,
D 26.4 → 29.5, E 7.8 → 3.9; ortak karada sınıf değişen %60. Bozkır bölgesi: BS %43 (main) → %20 (ilk ana
arazi) → %32; yağış ~460 → ~700 → ~495 mm (0.25° koşuda 474 mm). Göller 34, karanın %1.1'i.

## İklim denemesi: engellenme 700 (23 Kasım, `deney-iklim` dalı, 24 Kasım main'e birleşti, YAYINDA)

`arazi-ana-2`'nin arazisi değişmeden; sahibi "engellenme 700 güzel" dedi: `blocking_dz_m` 900 → 700
(gerekçe `_yagis_ayari`, tarama `deney/DENEY.md`). Bütün katmanlar yeniden üretildi; 12/12, 36/36.
Bozkır bölgesi %32 → %36.8 (main %43), yağış 474 → 462 mm; dünyada B 10.1 → 11.3, bölge dışında sınıfı
değişen kara %3.4. Akıntılar ve muson denendi, seçilmedi.

## İklim denemesi: Akdeniz'i azaltma (24 Kasım, `deney-akdeniz` dalı, sigma 5 kaldı; 24 Kasım main'e birleşti, YAYINDA)

`deney-iklim` (engellenme 700) + `storm_contrast_sigma_k` 10 → 5 (gerekçe `_firtina`, tarama `deney/DENEY.md`
bölüm 3). Bütün katmanlar yeniden üretildi; 12/12, 36/36. Akdeniz Cs %18.2 → %16.6 (Cw 25.9 → 27.4),
bozkır bölgesi %36.8 → %35.5, B 11.3 → 12.0, kara yağışı 934 → 944 mm. İki dalın önizlemesi yan yana durur.

## İklim denemesi: Akdeniz 2 (24 Kasım, `deney-akdeniz-2` dalı, sahibi: "bu güzel"; 24 Kasım main'e birleşti, YAYINDA)

`deney-akdeniz` + `storm_c` 60 → 40 (gerekçe `_firtina`, `deney/DENEY.md` bölüm 4). 12/12, 36/36.
Engellenme 700'e göre: Cs %18.2 → %14.9 (30-40°K 2.2 → 1.0, 20-30°K 10.1 → 8.7, 10-20°K 5.8 → 5.1),
Cw 25.9 → 28.8, B 11.3 → 13.8, bozkır bölgesi %36.8 → %36.1. Kış (Ara-Şub) yağışı 40-60°K 67 → 62 mm,
25-40°K 105 → 90 mm. Üç önizleme yan yana: deney-iklim, deney-akdeniz, deney-akdeniz-2.

## Ana arazi 3 ve hikâye güncellemesi (29 Kasım, `arazi-ana-3` dalı; 29 Kasım main'e birleşti, YAYINDA)

Sahibin kıyısı düzeltilmiş son Merak haritası (`atlas_ana_paket_2`; max 5500, doğrusal eğri) ve güncel tektonik hikâye (`atlas_tektonik_paket_1`; Kaynak eşiği, Doğu Hendeği dolar, yer adları). Taban main (iklim ayarları aynı: engellenme 700, sigma 5, storm_c 40). Akıntılar kıyıya uyuyor, değişmedi. 12/12 tutarlılık, 36/36 test, bütün katmanlar yeniden üretildi.

Sonuç (alan ağırlıklı, main → bu dal): kara payı (gezegen) %6.66 → %6.69; A 11.7 → 12.2, B 13.8 → 12.0, C 44.1 → 44.5, D 27.0 → 27.7, E 3.5 → 3.5; BS 13.4 → 11.7, Cs 14.9 → 14.2, Cw 28.8 → 29.9; kara yağışı 938 → 959 mm. Bozkır poligonunda BS %43.0 → %41.3 (Df 21 → 25). Kaynak eşiği bu arazide 875 m (geçit 36.4°K 0.5°D, çanak tabanı 41.7°K 4.8°D'den); ilk verdiğim 550 m yanlış tohumdandı (TEKTONIK.md). Sahibi gediği kapatan sırtı ekledi (atlas_ana_paket_3): eşik 987 m (tuval), 1004 m (model 0.25°). İklim etkisi yok denecek kadar az: poligon yağışı 477 → 477 mm, BS %41.30 → %41.28, sınıfı değişen 8 hücre; batı lobu (<8°D) zaten %62 BSk. Modelde nem çanağa bu gedikten girmiyordu.

### Bozkır düşüşünün kaynağı (29 Kasım, sahibinin `atlas_ana_kiyisiz_paket`'i ile)

Aynı yöntem (uret.py 0.25°, alan ağırlıklı, bozkır poligonu): önceki yayın / kıyısız (sahibin son haritası, kıyı düzeltmesi ve eşik yok) / arazi-ana-3 eşiksiz / eşikli.
Poligonda BS 43.0 / 43.8 / 41.3 / 41.3; poligon yağışı 492 / 489 / 477 / 477 mm; kara yağışı 938 / 939 / 959 / 959 mm.
A 11.7 / 11.8 / 12.2 / 12.2; B 13.8 / 13.9 / 12.0 / 12.0; C 44.1 / 44.2 / 44.5 / 44.5; D 27.0 / 26.7 / 27.7 / 27.7; E 3.5 / 3.4 / 3.5 / 3.5; BS 13.4 / 13.6 / 11.7 / 11.7; Cs 14.9 / 15.2 / 14.2 / 14.2; Cw 28.8 / 28.6 / 29.9 / 29.9.
Sonuç: düşüş kıyı alçaltmasından; Merak'taki bozkır ve Köprü değişikliği bozkırı biraz artırdı (+0.8). Kıyısız tuvalde eşik 873 m (sahibin 881 m, 36.4°K 0.5°D).

## Gerçek Dünya atlası (2 Aralık, `gercek-dunya` dalı, main'e GİRMEDİ)

Sahibi: "bizim uygulamanın aynısını gerçek dünya için yap". `gercek/` ayrı uygulama, Dünyam ayarlarında
"Gerçek Dünya atlası" bağlantısı. Köppen Beck 2023 ~1.2 km/piksel (z5), zemin ve kabartma ETOPO 2022 ~2.4 km,
aylık sıcaklık/yağış/kar WorldClim 2.1 ~4.9 km, rüzgâr NCEP 1°, akıntı GDP 0.5°, deniz sıcaklığı ve buz OISST 0.5°,
göl/nehir/buzul/sınır Natural Earth 10m. Veri ~120 MB döşeme, git'te; ham veri değil (`gercek/uret/indir.sh`).
Ayrıntı `gercek/README.md`. Önizleme: dalın Cloudflare önizleme adresi + `/gercek/`.

**3 Aralık:** main bu dala alındı (C arayüzü ve ayrıntı sadeleştirmesi) ve `gercek/` arayüzü aynı tasarıma
taşındı (sahibi: "arayüz güncellemesini ona da uygula"). Dokunuş artık beklemeden seçer (eskiden çift
dokunmayı ayırmak için 260 ms bekliyordu), kaydırma ataletli, katman ve ay geçişi çapraz. Test 35/35
(gerçek dünya için 3 denetim). Dünyam'ın ayarlar levhasında "Gerçek Dünya atlası" bağlantısı.
Dal temizliği (sahibi: "gerçek dünya ve main hariç bir şey kalmasın"; `gercek-yasam` dahil): bulut
oturumu dal silemiyor (git push --delete ve GitHub API yazma yolu 403), sahibi GitHub'dan siler.

## Arayüz yenileme (2 Aralık, `claude/repo-access-check-2kwdm0` dalı, main'e geçmedi)

Sahibi: "komple baştan UI tasarımı… UX tarafında özellikle". Araştırma ve plan onaylandı, beş aşama:
(1) alt sayfa kart, sekmeler, ayar temizliği; (2) klimagram: iki panel (sıcaklık üstte, yağış altta,
ortak ay ekseni), kuraklık "su açığı" gölgesi; (3) seçim: dokun + tutamaklı halka, sürükleyince
büyüteç, uzun basış kısayol; görünen katmanın en ince pikseli; (4) su ve okyanus: eşderinlik
halkaları ve neon hale kalkar, dar kıyı geçişi, nehirler √Q kalınlıkta mavi, göllerde köpük yok;
(5) Yaşam katmanları 0,033° ızgarada yeniden üretilir, Tarım sürekli puan + sıralı rampa (yön ve
kabartma karışımı görselle seçilecek). Ek: lejantta dokununca sınıf vurgusu. Seçilmeyenler: 12 ay
küçük harita ızgarası, Köppen sınırına çizgi, sözcüklü sıcaklık lejantı. Kabartma kaynağı seçimi
ayarlarda kaldı.

**1. aşama bitti** (bu dal): kalıcı alt sayfa (özet/yarı/tam), özet cümlesi, İklim/Yeryüzü/Yaşam/Su
sekmeleri, Hakkında sayfası, piksel görünüm ve ızgara kalktı, Sıcaklık haritasında üç mod, 48 px
dokunma alanları. Test 37/37.

**2. aşama bitti** (aynı dal): iki panelli klimagram, "su açığı" gölgesi, kar ve kar örtüsü,
dokununca/kaydırınca ay okuması; kart yarı/tamken dok küçülür, yarıda özet cümlesi gizli.
Test 38/38.

**3. aşama bitti** (aynı dal): nokta seçimi, halka ve tutamak, büyüteç (tutamak ya da uzun
basış), kart ince pikselin sınıfı ve yüksekliğiyle; sıcaklık o yüksekliğe indirilmiş.
`uret.py` veriye `lapse_k_per_km` ve `deniz_seviyesi_m` yazıyor; veri yeniden üretildi
(surum 764d6c5a05, iklim sayıları aynı). Test 40/40.

**4. aşama bitti** (aynı dal): deniz düz koyu, kıyıda ~9 px'lik dar geçiş; eşderinlik halkaları,
neon hale ve "Deniz dokusu" anahtarı kalktı; harita dışı da aynı renk (üst bant). Nehir ve göller
mavi, kol kalınlığı √Q, göllerde köpük yok. Test 40/40.

**5. aşama bitti** (aynı dal): dört Yaşam katmanı ~0,033° ince ızgarada (`yasam/ince.py`); Tarım
sürekli puan, viridis rampası ve çarpma karışımı (sahibi görselden seçti). Kara geneli paylar
eskiyle ~1 puan içinde (Fluvisol %16,3 → %16,8; Sulak alan topluluğu %7,7 → %6,5). Test 40/40.

**K-5 main'e birleşti (2 Aralık, sahibi: "K-5 denemesini ana dala al"); arayüz dalına alındı.**
Yaşam katmanları K-5 iklimiyle ince ızgarada yeniden üretildi. Önbellekler (`buzul/_iklim_bugun025.npz`,
`su/_akim.npz`, `su/_su.npz`, `su/_disa.pkl`) K-5'inkiler: kaba üreticiler bunlarla K-5'in
commit'li bitki, toprak, tarım ve hayvan haritalarını piksel piksel aynen üretti. K-5'in yangın
otlağı ve sıcak kurak toprak kuralları ince yola da taşındı.

**Arayüz yenilemenin beş aşaması bitti; 3 Aralık'ta yerini C tasarımı aldı (aşağıda).**

### B tasarımı (2 Aralık gecesi) — reddedildi, kaldırıldı

Sahibi 3 Aralık: "Böyle değil ya. Baştan tamamen." `b/` silindi.

**3 Aralık, ayrıntı sadeleştirildi** (sahibi telefondan iki ekran görüntüsüyle: "hâlâ çok kalabalık ve
zor anlaşılır"): kısa iki cümle, dört büyük sayı, klimagram; Yeryüzü/Yaşam/Su ve deniz satırları tek
satır, ayrıntı dokununca açılır. "Su açığı" adı korundu (sahibinin seçimi). Dalda; main'e alınmadı.

**3 Aralık: C tasarımı ana arayüz oldu ve main'e birleşti** (sahibi: "Olmuş bu. Tamam birleştir").
Kökteki `index.html`, `style.css`, `app.js` artık C; `c/` klasörü kalktı, motor tek kopya. Kurulum,
service worker ve güncelleme denetimi önceki arayüzden korundu; `sw.js` önbellek adı v17 (kurulu
uygulama hepsini yeniden alır), manifest rengi #04070a. Test baştan C'ye göre: 32/32.

### C tasarımı (3 Aralık, aynı dal; sahibi: "tamamen sıfırdan… şaşırt beni; yüksek kaliteli bir uygulama gibi; tuşlarda ve dokunuşta gecikme olmasın; harita hiçbir şeyin arkasında kalmasın; koyu mod", sonra "aşırı köşeli yapıyı da değiştir, animasyonları unutma", "tamamen yumuşak da yapma")

Önizleme `/c/` adresindeydi; birleşmeyle köke taşındı.
(Birleşmeden önce `c/app.js` motorun kopyasıydı; artık tek dosya `app.js`.)

Yerleşim: harita bütün ekran, kenarlarda yalnız saydam karartma. Üstte başlık (katman adı, alt satır,
küçük lejant şeridi; dokununca tam lejant ve katman seçenekleri levhası). Altta kadran: katmanlar
tek satırda, kamera kipi seçicisi gibi; dokun ya da kaydır, ortadaki açılır. Aylık katmanlarda ay
cetveli (parmakla taranır, kayan imleç) ve oynat (aylar 0,7 s çapraz geçişle akar). Dokununca halka
(dalga animasyonu) ve yanında çağrı balonu: o noktada AÇIK KATMANIN değeri (Sıcaklık'ta o ayın
°C'si, Tarım'da puan, Bitki'de biyom...). Balona dokununca yüzen ayrıntı kartı (yarı/tam, yaylı),
harita noktayı kartın üstünde tutar; yatayda sağda. Halka sürüklenir (büyüteç), uzun basış da.
Kıtaya dön düğmesi yalnız harita kıtadan uzaklaşınca çıkar. Kaydırmada atalet, çift dokunma ve
dönüşte yumuşak geçiş; geri tuşu önce levhayı, sonra ayrıntıyı, sonra seçimi kapatır. Son açılan
katman hatırlanır. Ayarlar ve Hakkında (künye, tutarlılık, sürüm) sağ üstte tek levhada.

Gecikme (bulut makinesi, CPU x4, dokunuştan iki kare sonrasına; A / C): ilk Bitki 432 / 31 ms,
ilk Sıcaklık 101 / 48, Yükseklik 78 / 24, Rüzgâr 85 / 37, Toprak 112 / 50, ay değişimi ~25-40 / ~20-30,
ilk dokunuş 22 / 43, çağrıdan ayrıntıya 62 ms. C'nin ilk sürümünde Yaşam katmanı ~260 ms, ilk dokunuş
~690 ms, ayrıntı ~1 s idi; nedenleri ve çözümleri: görselden GL dokusu yüklemek (renk profili kapalı)
tarayıcıyı görseli her seferinde yeniden çözmeye zorluyordu → görseller açılışta dilim dilim (en çok
10 ms) 8 bit indeks + palete çevrilip GPU'da tutulur; büyük görselden tek piksel okumak tarayıcının
çözüm önbelleğinden düşünce ~600 ms → ince doku ve yükseklik diziye çıkarılır. Kar ayı ince dokusu
hazırlanırken (oynatmada bir sonraki ay önceden) ~120 ms ve o arada hücre alanı görünür.
Telefonda gözle doğrulanmadı.

Köşeler C'de orta: kartlar 14 px, balon ve düğmeler 10-12 px, seçimler 7 px, şeritler 2-3 px;
tam daire yalnız seçim halkasında. A'nın 2 px kuralı A için geçerli kalır.

Nehir kuralı (3 Aralık, sahibi; A ve C): "Ana kollar"da her ölçekte yalnız 1. kademe, yakınlaşınca
diğerleri açılmaz; "Bütün kollar"da dört kademenin hepsi. Test: 55/55 (C için 15 denetim).

Bilinen: Yaşam katmanları WebGL yokken (Canvas2D yedeği) C'de çizilmez. Bulut tarayıcısında katman
değişince haritanın üstünde siyah bant görünebiliyor; GL tamponu doğru, kusur başsız Chromium'da.

## Yazım ve anlatım düzeltmesi (3 Aralık, sahibi: "yazım kurallarına uygun olmayan şeyleri düzelt… Türkçe mantıklı olmayan şeyleri kaldır, uzun çizgili cümleleri kaldır")

Arayüzdeki bütün metinler tarayıcıda dökülüp tek tek okundu; iki uygulamada (Dünyam ve `gercek/`) düzeltildi. Metin verisi
olan yerlerde kaynak da düzeltildi ki yeniden üretimde eski hâline dönmesin:

- `uret.py`: iç tutarlılık raporu artık kelime kelime çevrilmiyor (`denetim_ad`, `denetim_aciklama`: tam ad ve kalıp kalıp
  cümle; "SST", "|dP|", "kelepçe", "dejenere" gibi terimler kalktı); künye yerelleşmiş yazılır (ondalık virgül, binlik nokta,
  "65°K ile 2°G arası"); Köppen adlarında "kuraksız" yerine "her mevsim yağışlı".
- `dunya/dunyam.currents.json`: akıntı adları Türkçe karakterle ("Doğu Kıyı Akıntısı"); "(sicak)" gibi ekler kalktı, sıcak ya
  da soğuk olduğu kartta zaten yazıyor.
- `tektonik/uygulama.py` → `okunur()`: sınır notundan "Hikâyede: … (Subduction) … 3, 2'nin altına" kısmı atıldı; özel ad ekleri
  kesmeyle ve ünlü uyumuyla ("Kuzey Levhası'nın altına", "Kuzey Levhası'na çarpıp"); "2'nin doğu açığı" → "Kuzey Levhası'nın
  doğu açığı". Kartta sınıf o kesimin, not sınırın genelinin hareketi olarak ayrı yazılır (önce çelişkili görünüyordu).
- `toprak.py`, `bitki.py`, `tarim.py`, `hayvan.py`: açıklamalardaki uzun çizgiler ve yarım cümleler ("besin ağaçta", "çözülme
  yalnız yaz üstünde", "sezon") düzeltildi; "jerboa" → "araptavşanı", "lemming" → "leming".
- `data/*.json` bu üreticilerin çıktısıyla aynı olacak biçimde yamalandı (koşu gerekmedi). `atlas.json`'un `surum`'u
  `uret.py`'nin yöntemiyle yeniden hesaplandı; iş akışı veriyi yeniden ürettiğinde aynı sürümü bulmalı.
- Uygulama: kar satırı ("Kar yağan aylar: …", "Kar örtüsünün yerde olduğu aylar: …"), iklim cümlesi ("Yazları …, kışları …",
  "Mart, Haziran ve Ağustos–Eylül kurak geçer"), "bft" yerine "bofor", Beaufort adları tam ("kuvvetli rüzgâr", "fırtınamsı rüzgâr"), deniz kartında "~2.300 km
  güneyde" (yönelme değil bulunma), nehir akışı "Temmuz'da", lejantta 10 ve üstü tam sayı.
- İkinci tur (aynı gün, sahibi: "küçük, büyük harf, noktalama işaretleri"): kurallar: kart paragrafları cümledir, büyük harfle
  başlar ve noktayla biter ("Dünya'da: …." dahil); satır adları ve başlıklar büyük harfle, değerler, lejant ve alt satırlar küçük
  harfle başlar, nokta almaz; künye etiketleri büyük harfle; iç tutarlılık açıklamaları tek cümle ve noktasız. Özel adlar
  büyük harfle ("Kuzey Çin Ovası", "Kongo Havzası", "Tibet Platosu", "And Dağları"); "Tropik orman" → "Tropikal orman".
- Dokunulmayan: `gercek/`'te yer adları veriden geliyor; ilçe adları geoBoundaries'te İngilizce ("Naro-Fominsky District"),
  bazı yerlerde il adının çevirisiyle yan yana çıkıyor.

### Gerçek Dünya: Tarım katmanı (3 Aralık, `gercek-dunya`; sahibi: "Tarım katmanı da ekle buna")

Dünyam'ın modeliyle aynı dört etken, gerçek girdilerle: ısı ve su mevcut WorldClim döşemelerinden (Oudin PE ve kova
yeniden hesaplandı, Dünya'nın ışınımıyla), arazi ETOPO, toprak SoilGrids 2.0 WRB (yeni indirme, `uret/toprak_ham.py`,
rasterio gerekir), sulama Natural Earth nehir ve göl çizgilerinden. Çıktı `veri/tar`, `tary` (paletli, z0-z4), `tarv`, `tara`
(kart verisi, z4), `tarim.json`; +~45 MB. Kadranda Yükseklik'ten sonra "Tarım", balonda "Yüksek · 90/100", kartta
Yaşam bölümünde Toprak ve Tarım satırları (dört etken çubuğu), lejantta sulamalı/yalnız yağmur seçimi.
Sağlama: Iowa ve Pampalar 100, Po ve Paris 91, Kuzey Çin Ovası 88, Ganj 64, Amazon ve Kongo 54, Orta Anadolu 35 (Calcisol
toprak sırası 0,30 sınırlıyor; Dünya örneğindeki "Orta" ile uyuşmuyor, seçim sahibinin), Sahra ve Gobi 1, Tibet 0,4.
Bilinen: toprak sırası ve nehir yarıçapı seçimdir; 250 m toprak çoğunluğa indiği için dar vadilerde (Nil) baskın tür vadiyi
yansıtmayabilir. Test: "gercek: Tarim katmani" (Paris'te yüksek sınıf). Kök testte aralıklı iki zamanlama hatası var
(cetvel/oynat, levha kapat); Tarım'dan bağımsız, yeniden koşunca geçiyor.

### Gerçek Dünya: gözlenen tarım alanı (3 Aralık, `gercek-dunya`; sahibi: "karşılaştırmak için gerçek araştırmalar sonucunda çıkan bir tarım katmanı daha")

Potapov vd. 2021 (GLAD) 3 km tarım alanı yüzdesi, 2019; kadranda "Tarım alanı", `veri/tg`, `tgv`, `tarim_gozlem.json`
(+~19 MB), üretici `uret/tarim_gozlem.py`. Balonda gözlem ve modelin sınıfı yan yana, kartta karşılaştırma satırı. FAO/IIASA
GAEZ v4 uygunluk indeksi daha doğrudan bir karşılaştırma olurdu, ama dosyalar ArcGIS portalının arkasında ve doğrudan
indirilemedi; elle indirilirse aynı yoldan eklenebilir. Sonuç: Pearson r 0,41; Elverişsiz %3, Çok yüksek %41 tarım alanı.

### Gerçek Dünya: GAEZ (3 Aralık, `gercek-dunya`; sahibi: "GAEZ'i de ekle")

FAO ve IIASA GAEZ v4 Suitability Index (`sxHr_*`, `sxHi_*`, 1981-2010, yüksek girdi), 15 ekinden en uygunu; mısır, pirinç, sorgum,
inci darı için sulamalı dosya yok, `sxHg_*` (yerçekimi sulaması) kullanıldı. İndirme adresleri portalın görüntü servisi
kataloğundan çıkarıldı (`gaez-services.fao.org/.../res05/ImageServer/query`); `res05/CRUTS32/Hist/8110H/` altında. Kadranda "GAEZ",
`veri/gz`, `gzi`, `gzv`, `gaez.json` (+~30 MB), üretici `uret/tarim_gaez.py`. Balonda "100/100 · Buğday" ve modelin sınıfı, kartta
GAEZ satırı (iki varyant, en uygun ekin, modelle fark yorumu). Sonuç: yağmurla r 0,77, sulamalı r 0,56.

### Gerçek Dünya: Tarım modelinin ayarı (3 Aralık, `gercek-dunya`; sahibi: "Bizimkini daha iyi yapmaya çalış")

Hedef gözlenen tarım alanı ve GAEZ. `uret/tarim_kalibre.py hazirla` girdileri önbelleğe toplar (`HAM/kalibre.npz`, z4'ün her 4. pikseli);
14 eşik bölgesel çapraz doğrulamayla ayarlandı (12°'lik bloklar, yarısında ayarla yarısında sına; ölçüt gözlem ve GAEZ ile Spearman),
sonra ham puan GAEZ'in yağmurla dağılımına tekdüze eşlendi (`uret/tarim_donusum.json`, kartta `tarim.json` içinden `donusum`). Değişenler:
eğim 60-300 → 150-800, ısı 800-2600 → 750-1650 GDD5, kuraklık cezası hafifledi, toprak ölçeği 0,05-0,90 → 0-0,65, donma cezası 0,7 → 1,
en sıcak ay 34 → 38 °C. Toprak türü sırasına dokunulmadı (tropikte gözlem ormanla karışık). Sonuç: GAEZ Pearson 0,77 → 0,82 (yağmurla),
gözlenen tarım alanıyla Spearman 0,33 → 0,38, tarımın ilk %20 alanda yakalanan payı %54 → %61; gözlenen tarımla Pearson 0,41 aynı. Dürüst not:
GAEZ de bir model, tarım alanı da insan etkisini taşıyor; ikisine birden uymak "gerçeğe" uymak değil, iki imperfect referansa uymak.
Dünyam'daki `tarim/tarim.py` eski eşiklerle kaldı (kurgusal arazi için ayarlı). Üst uçta 100'e doyma var.

### Gerçek Dünya: dokununca gecikme (3 Aralık, `gercek-dunya`; sahibi: "bir yere basınca birkaç saniye bilgi gelmiyor")

Yerelde ağ yok sayıldığı için görünmüyordu; CDP ile ağ ≈ 2 Mbps, 100 ms kısılınca yeniden üretildi: balon 6-15 sn.
Neden bant genişliği: bir nokta 8 iklim döşemesi (~250 KB), idari sınırlar 1,7-2 MB JSON (ilçe ve il art arda),
denize ilk basış 1-1,5 MB görsel; hepsi balonu bekliyordu. `noktaVeri` artık aşamalı: (1) yükseklik ve Köppen
sınıfı (~40 KB) → balon hemen, "kısmi" (`o.kismi`; kart açılmaz); (2) sıcaklık, yağış, kar paralel → tam balon ve kart;
(3) yer adı (`o.yerSoz`) en sonda, hazır olunca balon ve açık kart yenilenir; ilçe ve il paralel. Arka plan
yüklemeleri (su, buz, etiket, idari döşemeler) `priority: "low"`. Ölçüm (aynı kısıt): balon 1-2,3 sn, tam
kart 5-9 sn (arka plandaki vektör dosyaları bitene kadar bant paylaşılıyor). Denemeyen: deniz görsellerini önden
yüklemek (idle'da ana iş parçacığını tuttu, geri alındı). Test: balon artık önce kısmi olduğundan "yer adı gelene kadar bekle".

## Tarım eşikleri ayarlandı (3 Aralık, sahibi: "Tarım olayını maine de uygula")

`tarim/tarim.py`: ısı, su ve toprak eşikleri gerçek Dünya'da gözlem (Potapov vd. 2021) ve GAEZ v4 ile doğrulanarak ayarlandı; eğim ve
yükseklik eşikleri Dünyam'ın kurgusal arazisi için kaldı. Ham puan GAEZ dağılımına tekdüze kalibre (`tarim/tarim_donusum.json`).
`data/tarim*.png`, `tarim.json`, `tarim*_veri.png` yeniden üretildi (önbellekler yerelde vardı; veri.yml üretmez). Sonuç: kara ortalaması
39 → 48, Çok yüksek %8 → %16, Elverişsiz %36 → %29; Yakutsk 14 → 0, Sahra ve Tibet 0, Ukrayna, Çin ovası ve Ganj 100, Amazon 54 → 59, Nil
ve Mezopotamya sulamalı 100 (yağmurla 0). Ayrıntı ve doğrulama sayıları `gercek/README.md` (`gercek-dunya` dalı) ve TARIM.md. Gerçek Dünya
atlası, Tarım alanı ve GAEZ katmanları main'e alınmadı (yalnız bu ayarlar).

## Deney: Dünya parametreleri, yeni arazi (29 Kasım, `deney-dunya` dalı, YAYINDA DEĞİL)

Main'deki arazi ve tektonik (kıyı düzeltmesi, Kaynak eşiği 987 m) birleştirildi; gezegen ve params Dünya değerlerinde kaldı. 12/12, 36/36, katmanlar yeniden üretildi.
Önceki arazi → yeni arazi (alan ağırlıklı): A 13.5 → 13.9, B 29.1 → 29.5, C 22.4 → 21.9, D 27.2 → 27.2, E 7.7 → 7.4; Af 4.5 → 4.8, Aw 5.5 → 5.7, BW 11.1 → 11.2, BS 18.0 → 18.4, Cs 1.9 → 1.9; bozkır poligonunda BS %19 → %19.

### Batı kıyısı Akdeniz'i (30 Kasım, `deney-dunya`)

Jir 2 doğu kenarı akıntısı (27-47°K batı kıyısı) soğuk yapıldı: +3 °C / 400 km → −5 °C / 500 km (Kaliforniya benzeri). 0.25°: 30-45°K batı şeridinde Cs %6 → %38, Cs'nin %55'i batı kıyısında, kıyı dışı Cs değişmedi (%1.5), ekvator Af %43. Karada Cs 1.9 → 3.4, BW 11.2 → 12.6, BS 18.4 → 17.3; bozkır poligonunda BS %19 → %20. 12/12, 36/36, katmanlar yeniden üretildi. Ayrıntı `deney/DENEY.md` 7.

### Çöl ve ada (30 Kasım, `deney-dunya`)

k_itcz 0.2 → 0.3 ve iç deniz her ay +5 °C (900 km). Karada (alan ağırlıklı) A 13.9 → 16.9, B 29.9 → 18.9, C 21.6 → 29.2, D 27.1 → 27.3; BW 12.6 → 3.7, BS 17.3 → 15.2, Cs 3.4 → 6.7, Cw 15.3 → 19.5. Ada çölü %82 → %1, 30-45°K batı şeridinde Cs %62, ekvator bandında Af 43 → 25. 12/12, 36/36, katmanlar yeniden üretildi. Ayrıntı `deney/DENEY.md` 8.

## Deney: Dünya parametreleri, 5° kuzey (30 Kasım, `deney-dunya-k5` dalı, YAYINDA DEĞİL; sahibi: "5 derece kuzey olan iyi gibi")

`deney-dunya`'nın son hâli (batı kıyısı soğuk akıntısı, k_itcz 0.3, iç deniz +5) ve tuval 5.01° kuzeye: kara 65°K..2°G. 0.25°, kaydırmasız → 5° kuzey (alan ağırlıklı):
A 16.9 → 11.3, B 18.9 → 23.4, C 29.2 → 24.8, D 27.3 → 29.8, E 7.7 → 10.7; Af 4.7 → 0.2, BW 3.7 → 5.3, BS 15.2 → 18.2, Cs 6.7 → 4.4; kara yağışı 1243 → 1035 mm.
**Ada: Cs %5 → %80** (gerisi A 16, Cw 3). Bozkır poligonunda BS %20 → %5. 12/12, 36/36, bütün katmanlar yeniden üretildi (testte dokunma enlemi +5°).
## Yaşanabilirlik katmanı kaldırıldı (2 Aralık)

Sahibi: "bunu boşver, bu katmanı tamamen kaldıralım, hem buradan hem de dünyamdan". Uygulamadan
çip, çizim, kart satırı, nehir çevresi seçeneği, `data/yasam*`, test bloğu ve yayın listeleri
çıktı; SW önbelleği v15. Eski ayarı "yasam" olan telefon Bitki örtüsüne düşer. `yasam/yasam.py`
duruyor (Tarım ve Hayvanlar ortak fonksiyonlarını oradan alır), `YASAM.md` başında not. Gerçek
Dünya sürümü yalnız `gercek-yasam` dalında, birleşmedi; `gercek-dunya` dalında katman yok.

## İnce dokular (2 Aralık, `ince-goruntu` dalı)

Sahibi telefonda "görüntü blurlu" dedi (Yükseklik ve Kar, yakında). Dokular 0.066° → 0.033°
(3984×3360). Yükseklik tuvalin ara değeri + 16k Merak haritasının ince ayrıntısı; kabartma
"gri" ince yükseklikten. Köppen ve kar piksel başına, iklim yükseklikle indirilmiş (deney
dalındaki `_ince_koppen` yöntemi, ana dala taşındı). Kar katmanı `data/kar_yil.png` ve
`kar_01..12.png`'den (ilk istekte yüklenir, yalnız sonuncusu bellekte); kart hâlâ hücreden.
Doku MAX_TEXTURE_SIZE'ı aşarsa `dokuSigdir` küçültür (önceden GL kapanıp Canvas2D'ye düşüyordu).
İklim verisi değişmedi (surum yalnız doku bilgisinden). SW v16.

### Taşan gölün eşiği aşınır (2 Aralık, `deney-dunya-k5`)

Sahibi: "bozkırın su kaynaklarının dışarı çıkmasını sağlamak lazım". Deney iklimi çanağı 792 m'deki
tatlı göl eşiğine kadar dolduruyordu (652 bin km² tek göl). Gezegen çapında kural eklendi
(`su/gol.py` `asinma_q`, `su/uret_su.py` `ASINMA_Q` 100): taşan her gölün çıkış eşiği taşan debinin
karekökü kadar aşınır (1000 m³/s → 100 m, Bonneville'in Red Rock geçidi ~110 m). Çanak gölü
792 → 670 m, 652 → 288 bin km²; doğu yarısı kurudu, oradaki nehirler gölden geçip güneybatıdan
~25.000 m³/s'lik ana kolla denize akıyor. Bağlı katmanlar (rejim, delta, bitki, toprak, tarım,
hayvan) yeniden üretildi. Main'de kural yok (orada çanak gölü kapalı, tuzlu, 87 bin km²).

### Toprak ve hayvanlar iklimle uyumlu (2 Aralık, `deney-dunya-k5`)

Sahibi: "bazı yerlerde toprak iklimle, hayvan sürüleri iklimle uyuşmuyor". Uygulamanın Köppen'iyle
çapraz tablo: savan sürülerinin %29'u soğuk bozkırda (BSk), bozkır otlağının %17'si subarktik ormanda,
Kastanozem'in %36'sı sıcak kurakta. Üç gezegen çapında kural: (1) bitki: "kurak çalılık ve dikenli
savan" yalnız sıcak kurakta, BSk → bozkır, BWk → soğuk çöl; (2) yangın otlağı tayga ve soğuk yaprak
döken ormana uygulanmaz; (3) toprak: sıcak kurak çalılık Kastanozem değil, < 500 mm Calcisol, üstü
Lixisol. Sonra: savan sürüleri BSh %44, Aw %29, Cw %19, BSk %1; bozkır sürüleri BSk %76; Kastanozem
BSk %88. Bozkır poligonunda bozkır biyomu %43.7 → %40.9, bozkır sürüleri %39.2 → %36.8 (tayga
düzlüklerinin yangın otlağı sayılması bitti).

## Ölçüm aracı (4 Aralık)
Gerçek Dünya'ya mesafe ve alan ölçümü (Dünyam'daki araçla aynı; main'de de var). `gercek/README.md` → "Ölçüm". Test 39/39.

## Yakın ölçekte gerçek kabartma (5 Aralık)
Sahibi: "Maine al, gerçek dünyaya da gerçek dünya verileri ile olan bir versiyonunu yap". Dünyam'ın arazi ayrıntısı
(üretilmiş aşınma) main'de; Gerçek Dünya'da ayrıntı üretilmiyor, gerçek veri canlı okunuyor: z5'ten (ETOPO 30″)
yakında Mapzen Terrain Tiles (AWS, karada ~30 m SRTM), z6-z12, tarayıcıda zemin.py ışığıyla gölge. Renkli
katmanlarda yakın ölçekte hard-light (soft-light Köppen'in saf renklerinde görünmüyordu). İnternet ister; yoksa
ETOPO gölgesi kalır. Ayrıntı `gercek/README.md` → "Yakın ölçekte kabartma". Test 40/40 (yeni denetim: yakında
doğru adresten döşeme istenir, ağ kesikken sayfa bozulmaz). (Gölge hesabının yeri ve
süresi aşağıda, "Telefonda ilk bakış".)

**Telefonda ilk bakış (sahibi: "piksellenme oluyor", "bazen zoom yapınca yükseltmiyor, geriden yavaşça yapmak gerekiyor"):**
(1) Eski arayüzün kayıtlı "piksel" ayarı okunmaya devam ediyordu (anahtarı C arayüzünde yok); artık okunmaz.
(2) Hızlı yakınlaşma ara seviyelerin hepsini istiyordu (297-396 istek); şimdi yalnız son görünüm, en çok 6 eşzamanlı,
bayatlar kesilir (28 istek, 10,7 → 2,2 s). (3) Yükseklik katmanında z11-12'de renk de 30 m'lik veriden; kıyıda sığ
deniz şeridi. (4) Hesap Web Worker'da. Test 41/41. Telefonda bakılacak: kaydırma akıcılığı (bulut ölçümü yazılımsal
GPU yüzünden güvenilmez), Worker yolunun yükleme süresi.


## 3 Aralık: nehir sadeleştirme
- Dünyam: "Ana kollar" kipinde delta yalnız ortadaki ana kolu çizer (çatallar tasarım, kalabalık yapıyordu); "Bütün kollar" hepsini.
- Gerçek Dünya (gercek-dunya dalı): kademe eşikleri sıkılaştı, uzakta yalnız ilk 2-3 kademe.
- "Renkler için de böyle yap" cümlesi belirsizdi; renklere dokunulmadı.

## 3 Aralık: nehirler ve göller ince arazide (`su/ince_ag.py`)
Sahibi: "nehirlerin daha doğal görünümlü olması için çalış, sıfırdan". Nehirler ~0,033° ince arazide
(16k ayrıntılı) yönlendiriliyor; rastgele kıvrım alanı ve paralel birleştirme yok. Mor'un güney
eteğindeki dere tarağı yerine dallanan ağ ve eteğe paralel ana gövde. Göl kıyıları ince arazide,
alan su dengesinden. Toprak, Tarım, Hayvanlar yeniden üretildi. Ayrıntı `SU.md` → "İnce ağ".
Uygulamada "Ana kollar": 1. kademe ve 800 km üstü (29 kol); kalınlık debiyle, yan kollar ince.

Su çizimi (3 Aralık, sahibi): Gerçek Dünya gibi basit ince çizgiler; göl koyu dolgu, ana kipte uzakta küçük göller gizli. Göl payı karanın ~%1,7'si (Dünya %1,8), alanlar su dengesinden; en büyük göl 288 bin km².

Deniz derinliği (3 Aralık, sahibi: "deniz derinlik ile birlikte"): `tektonik/derinlik.py` → `data/derinlik.png`; uygulama Gerçek Dünya'nın deniz renkleriyle boyar. Sahibin haritasında deniz tabanı yok; derinlik levha modelinden (sırt yaşı, sahanlık, hendek). Deniz ortalaması 4.739 m (Dünya ~3.700), sahanlık (<200 m) denizin %11,7'si (Dünya ~%7-9). Lejantta derinlik ölçeği ve denize dokununca derinlik satırı henüz yok.

## Ana arazi 5 ve tektonik paket 4 (3 Aralık, `arazi-ana-5` köprülü; 4 Aralık main'e birleşti, YAYINDA; `arazi-ana-5-koprusuz` karşılaştırma dalı, yayında değil)

Sahibin `atlas_ana_paket_5`'i (Merak'ta elle işlenmiş son sürüm, kendi batimetrisi, Köprü Kıstağı geri eklendi; max 5440 m,
doğrusal eğri) ve `atlas_tektonik_paket_4`. Paket k5'ten önceki çerçevede (kara 60°K..7°G); main'in k5 kaydırmasıyla aynı kural:
tuval 57 satır kuzeye, kabartma oy −57, 16k kaydı oy −269,50 (sahibin −212,50'si). Kıyı: denizden karaya 1.863, karadan denize
2.253 tuval hücresi; akıntı noktalarının hiçbiri karaya düşmüyor, akıntılar değişmedi (`_akinti_kur.py` repoda yok).
16k: sahibin 3 Aralık `Custom-World-heightmap-16bit`'i (köprüsüz; köprülü 16k zip'i eksik geldi). İnce ayrıntı ve derinlik
16k'dan; köprü yalnız tuvalde.

Köprüsüz dal: aynısı, yalnız Köprü Kıstağı (29,1-32,1°K, 29,7-27,3°B; 323 tuval hücresi) deniz seviyesinin 400 gri altına.

Sonuç (uret.py 0,25°, alan ağırlıklı; main / köprülü / köprüsüz): kara payı %6,3 / %6,3 / %6,3; kara yağışı 759 / 756 / 757 mm;
A 8,2 / 8,2 / 8,2; B 39,0 / 38,3 / 38,3; C 18,0 / 18,0 / 18,0; D 23,5 / 24,0 / 24,0; E 11,3 / 11,5 / 11,5; BS 25,5 / 25,3 / 25,3;
Cs 3,7 / 3,7 / 3,7; Cw 14,2 / 14,2 / 14,2. Bozkır poligonunda BS %34,2 / %31,1 / %31,1 (B 34,9 / 31,8 / 31,9). Ortak karada
sınıfı değişen %7,4 (köprülü), %7,5 (köprüsüz). 12/12 tutarlılık, 32/32 test. Köprü iklimi ölçülebilir değiştirmiyor.
Kaynak geçidi (aynı yöntem, tohum 41,7°K 4,8°D kaydırmasız): eşik yok, tohum 667 m, yol denize (35,6°K 0,1°D) hiç yükselmiyor
(main'de 987 m).
Deniz derinliği artık sahibin 16k'sından (`tektonik/derinlik.py`): ortalama 1.221 m, en derin 1.606 m, denizin %7,5'i sahanlık.
Ada kuralı düzeltildi (`su/ince_ag.py`): ada = 2,5 milyon km²'den küçük kara parçası; köprüsüzde güney kıtası (9,4 milyon km²)
ada sayılıyordu (kol 2.903 → 1.849; köprülü 1.839).
Tektonik: TEKTONIK.md "HİKÂYE GÜNCELLEMESİ 3" (Bird tablosu). `arazi-ana-4` dalı (16k'dan benim kurduğum tuval) bunun yerine geçti, kullanılmıyor.

## Arazi ayrıntısı: Seçenek A (4 Aralık, `arazi-ayrinti` dalı; 5 Aralık main'e birleşti, YAYINDA; sahibi: "bu iyi, kenarda dursun, buna A diyelim", sonra "maine al")
Sahibi: "zoom yapıldığında terrain detaylarını arttıracak bir şey… önce sadece araştır", sonra "deneyelim". Araştırma: gerçek ayrıntı
bitmiş (doku 0,033°, 16k 0,0284°); seçenekler çizim anında aşınma süzgeci, önceden üretilmiş nehirle tutarlı ayrıntı, yapay zekâ,
örnekle sentez; ilki önerildi ve yapıldı (CLAUDE.md §1 "Arazi ayrıntısı"). Python denemesinde (Mor, Kaynak; ölçek, güç, yön
yumuşatma, yükseklik farkı tarandı) seçilen: ölçek 0,3 (ilk kat ~21 km, 6 kat ~0,66 km'ye kadar), güç 0,22, yükseklik farkı 250 m.
Sahibi telefonda: "zoom yaptıkça donma artıyor", sonra "blurlu biraz… hareket ederken her dokunuşta sıfırdan çiziyor".
Düzeltildi (CLAUDE.md §1): tam çözünürlük, çift tampon, gösterilen ayrıntı haritayla birlikte kayar, şerit süresi ölçülerek.
Yazılımsal GPU'da en uzun kare 683 → 83 ms (ayrıntı kapalı 67-83). Telefonda yeniden bakılacak.
Sahibi telefonda: "bazı yerlerde çok bariz pikseller… pikselleşme olmasın". Düzeltildi (CLAUDE.md §1 "Pikselleşme"):
eğim ondalıklı yükseklikten, kübik örnekleme, Köppen sınırında komşu çoğunluğu. Yazılımsal GPU'da ana çizim ~83 → ~117-150 ms
(dallar atlanmıyor); telefonda akıcılığa yeniden bakılacak.
Ayrıca kadran hatası düzeltildi (katmana dokunup hemen başlığa basınca önceki katman geri açılıyordu; main'de de var, testte
3 koşuda 1 düşüyordu). Test 5 koşuda 5/5, 34/34.

Diğer seçenekler (sahibi: "diğer seçenekleri de denemek istiyorum"), yalnız PNG denemesi, uygulamada değil (`deney/ayrinti/`):
B akış gücü aşınması + nehir oyma (dallanan, nehirlere akan vadiler; ±105 m; kırpıntı başına ~40 s, bütün kara için önceden
üretilip döşeme olarak yüklenmeli), C klasik öğrenmeli regresyon (PyTorch kurulumu izin sisteminde reddedildi; ETOPO 30″
ile eğitildi, gerçek ayrıntının varyansının %45'ini açıklıyor; sonuç bulanık, ±50-90 m), D gerçek Dünya yamaları (ETOPO 30″,
~30 bin yama × 8 dönüşüm; gerçekçi ama zayıf doku, ±70-90 m; Mor'un 4-5 km'lik düzlükleri için Dünya'da az örnek).

## Ana arazi 8 ve tektonik paket 7 (4 Aralık, `arazi-ana-8` dalı; 4 Aralık main'e birleşti, YAYINDA)

Sahibin `atlas_ana_paket_8`'i: paket 7'ye ek olarak koyun kuzey kıyısı ve koy ile dar giriş arasındaki yarımada kıyı seti olarak
yükseltildi (doğudaki dağ sırası koyun kuzeyini dolanıp yarımadaya bağlanıyor); gerekçe paket 6-7'de iç kesime sızan nem. k5 kuralıyla
uygulandı. Paket 7'ye göre 2.392 tuval hücresi (tek bölge, merkezi 40,0°K 3,7°D): 1.915'i yükseldi, 478'i alçaldı, ortalama +184 m,
en çok +1.227 m; kıyı aynı. Kabartma görseli ve heightmap bloğu aynı; tektonik paket 7 öncekilerle aynı (yalnız `levha_haritasi.png`).

Sonuç (0,25°, alan ağırlıklı; paket 5 (main) / 6 / 7 / 8): kara yağışı 756 / 768 / 767 / 760 mm; B 38,3 / 37,5 / 37,5 / 38,6;
C 18,0 / 18,1 / 18,1 / 18,1; D 24,0 / 24,8 / 24,7 / 23,6; BS 25,3 / 24,4 / 24,5 / 25,5; A 8,2, E 11,5, Cs 3,7, Cw 14,2-14,3, kara
payı %6,3 hepsinde. Bozkır poligonunda BS %31,1 / %25,9 / %26,0 / %33,1 (B 31,8 / 26,7 / 27,0 / 34,3), bozkır biyomu %41 / %35 / %35 / %43,
bozkır sürüleri %39 / %33 / %33 / %41.
Yağış bandı (paket 6'nın 200 mm'den çok ıslattığı kara hücreleri, 38,4-42,9°K, 7,1°B-11,9°D, 348 hücre): poligon içindeki kısmı
(72 hücre) 278 / 729 / 711 / 300 mm, yani kıyı düzenlemesinden önceki düzeye döndü (+22 mm); poligon dışındaki kıyı kısmı
1.880 / 3.411 / 3.122 / 2.818 mm (yağış şimdi kıyı setinin denize bakan yüzüne düşüyor). Bütün poligon 444 / 475 / 474 / 436 mm;
poligon hücrelerinin %87'sinde paket 8 ile paket 5 farkı %10'dan az. Kaynak geçidi: eşik yok, tohum 667 m, çıkış 35,64°K 0,13°D.
12/12 tutarlılık, 34/34 test. Su: 1.861 kol, 46 göl, 84 delta.

## Ana arazi 7 ve tektonik paket 6 (4 Aralık, `arazi-ana-7` dalı, YAYINDA DEĞİL)

Sahibin `atlas_ana_paket_7`'si: paket 6'nın aynısı, yalnız koyun doğu kıyısındaki dağ seti korundu (yaklaşık 10 km sahil alçaldı).
k5 kuralıyla uygulandı (kural paket 6'da bit bit doğrulandı). Paket 6'ya göre 1.219 tuval hücresi yükseldi (35,3-41,8°K,
0,8-7,1°D; ortanca +32 m, en çok +624 m), alçalan yok, kıyı aynı. Main'e (paket 5) göre: 2.092 hücre, 1.835'i alçaldı, ortanca
−44 m. Kabartma görseli ve heightmap bloğu paket 6 ile aynı; tektonik paket 6 = paket 5 = paket 4 (yalnız `levha_haritasi.png`),
Bird tablosu değişmedi.

Sonuç (0,25°, alan ağırlıklı; main / paket 6 / paket 7): kara payı %6,3 / %6,3 / %6,3; kara yağışı 756 / 768 / 767 mm;
A 8,2 / 8,2 / 8,2; B 38,3 / 37,5 / 37,5; C 18,0 / 18,1 / 18,1; D 24,0 / 24,8 / 24,7; E 11,5 / 11,5 / 11,5; BS 25,3 / 24,4 / 24,5;
Cs 3,7 / 3,7 / 3,7; Cw 14,2 / 14,3 / 14,3. Bozkır poligonunda BS %31,1 / %25,9 / %26,0 (B 31,8 / 26,7 / 27,0), bozkır biyomu
%41 / %35 / %35, bozkır sürüleri %39 / %33 / %33. Dağ setinin korunması bozkırı geri getirmiyor: kaybı batıdaki vadi ve etek veriyor.
Kaynak geçidi: eşik yok, tohum 667 m, çıkış 35,64°K 0,13°D. 12/12 tutarlılık, 34/34 test. Su: 1.886 kol, 44 göl, 82 delta.

## Ana arazi 6 ve tektonik paket 5 (4 Aralık, `arazi-ana-6` dalı, YAYINDA DEĞİL)

Sahibin `atlas_ana_paket_6`'sı: iç denizin kuzey kıyısında, Kaynak'ın güney ucundan koyun doğu kıyısına kadar dağlar 40-70 km'lik
bir eteğe çevrildi, koy başından çanağa inen bir nehir vadisi açıldı. k5 kuralıyla uygulandı (tuval 57 satır kuzeye). Paket 5'e göre
fark tek bölgede (35,6-42,8°K, 8,3°B-6,9°D, merkezi 40,1°K 0,3°D): 2.760 tuval hücresi, 2.509'u alçaldı, ortanca −58 m, en çok
−1.662 m; kara/deniz sınırı DEĞİŞMEDİ (paketin "kıyı değişti" notu paket 4 çerçevesine göre), akıntılar aynı. Değişen hücrelerin
238'i bozkır poligonunun batı kenarında. Kabartma görseli paket 5'inkiyle aynı (etek ve vadi işlenmemiş; örtüşme 0,991); 16k
değişmedi, ince ayrıntı eski dağların izini taşıyor. Tektonik paket 5 paket 4 ile aynı (yalnız `levha_haritasi.png` yenilendi),
Bird tablosu değişmedi.

Sonuç (0,25°, alan ağırlıklı; main / arazi-ana-6): kara payı %6,3 / %6,3; kara yağışı 756 / 768 mm; A 8,2 / 8,2; B 38,3 / 37,5;
C 18,0 / 18,1; D 24,0 / 24,8; E 11,5 / 11,5; BS 25,3 / 24,4; Cs 3,7 / 3,7; Cw 14,2 / 14,3. Bozkır poligonunda BS %31,1 / %25,9
(B 31,8 / 26,7), bozkır biyomu %41 / %35, bozkır sürüleri %39 / %33 (yerini serin karışık orman ve ılıman orman alıyor).
Kaynak geçidi: eşik yok (paket 5'te de yoktu), tohum 667 m, yol denize (35,6°K 0,1°D) hiç yükselmiyor. 12/12 tutarlılık,
34/34 test. Su: 1.894 kol, 44 göl, 80 delta. Derinlik değişmedi (ortalama 1.221 m).

## Ölçüm aracı (4 Aralık, YAYINDA)
Dünyam ve Gerçek Dünya'da mesafe ve alan ölçümü: dokun ve sürükle, büyüteç, küre üstünde hesap, atlasa özgü sonuç kartı (profil, Köppen şeridi; alanda içindekiler). Ayrıntı CLAUDE.md §1 "Ölçüm". Test 34/34.

## Tarım araştırması (5 Aralık, `tarim-arastirma` dalı)
Sahibi: "Bizim dünyanın tarım hesaplaması üzerine çalışalım… etkilerin tamamını detaylı şekilde araştır, ilk görev
olarak bunu istiyorum." Yalnız araştırma, model değişmedi: `tarim/ARASTIRMA.md` (GAEZ v4 yöntem belgesi, Zabel vd.
2014 ve tek tek etkenler; mevcut modelle karşılaştırma tablosu; sahibinin vereceği kararlar: girdi düzeyi, gösterim,
yıllar arası değişkenlik vekili). Araştırırken görülen: CLAUDE.md §6 "Dünyanın kimliği" tablosu eskimiş; yayındaki
veri Dünya'nın gün uzunluğu (23,934 saat) ve eksen eğikliğiyle (23,44°) üretilmiş (`data/atlas.json` → `gezegen`,
künyede kara payı %6,3, kara kuşağı 65°K-2°G, en yüksek 5.440 m), tablo hâlâ 15 saat ve 28° diyor.

## Tarım: ekin modeli (5 Aralık, `tarim-ekin` dalı, main'e birleşti)
Sahibi araştırmadan sonra: "16-17. yy teknolojisi… En uygun ekin diye olsun. İkinci ve üçüncü de olsun. Yıllar arası
değişkenliğe çok gerek yok." Tarım katmanı baştan: 22 ekin (EcoCrop gereksinimleri, GAEZ v4'ün sadeleştirilmiş
yöntemi; `tarim/ekin.py`, `tarim/ekinler.py`), harita varsayılan olarak en uygun ekin (`tarim*_ekin.png`), seçenek
"Verimlilik" (puan); kartta ilk üç ekin, beş etken, ekim zamanı, yılda ürün, nadas. Gerçek Dünya sınaması
(`tarim/dunya_sina.py`, WorldClim 10′): 33 tarihsel noktanın 31'i; tutmayan And yaylası patatesi ve Meksika yaylası
mısırı (yayla çeşitleri yok). Dünyam'da en uygun ekin: buğday %23,5, patates %10, nohut %7, arpa %6,5, çeltik %4;
elverişsiz %26. Puan ölçeği değişti (GAEZ sınıfları; kara ortalaması 57 → 38). Ayrıntı `TARIM.md`. Test 36/36.
Kart verisi yarım çözünürlükte (telefonda ~27 MB; eskisi tam çözünürlükte ~65 MB). SW v21. Verimlilik kipinde balon "ekin · puan/100" yazar (sınıf adı değil; sahibi: "sayı varken bir de kelimeyle anlatmaya ihtiyaç yok").
Telefonda bakılacak: renkler ve kartın okunurluğu; sahibinin kararı: ürün ağırlıkları (tahıl 1, kök 0,95, ağaç 0,9,
baklagil ve lif 0,85; kaynak değil seçim), ekin listesi.

### Gerçek Dünya: ekin modeli (5 Aralık, `gercek-dunya`; sahibi: "Gerçek dünyaya da uygula bunu")
Tarım katmanı Dünyam'daki ekin modeline geçti: en uygun ekin haritası (varsayılan) ve Verimlilik, kartta ilk üç ekin ve beş
etken, balonda "ekin · puan/100". `gercek/uret/tarim_ekin.py` (z3, ~14 dk); `tarim/ekin.py` artık toprak özellik tablosunu
parametre alır (Dünyam'da sonuç aynı, Dünya sınaması 31/33). Eski puan döşemeleri (`tar`, `tary`, `tarv`) silindi; `tara`
(toprak türü) ve `tarim.json` (toprak adları) eski `tarim.py`'den kalıyor. Ayarsız yeni model, ayarlı eski modelle aynı düzeyde
(gözlem Pearson 0,46 / 0,42, GAEZ yağmurla 0,76 / 0,82). Kart verisi 53 MB (iki su seçeneği; dokunuşta iki döşeme, ~0,5 MB).
Kusurlar ve sayılar `gercek/README.md` → "Tarım katmanı". Test 46/46. Dünyam kartında "ekim sonunda ekilir" (Ekim ayı mı,
ekme mi belirsiz) → "ekim ayının sonunda ekilir"; bu düzeltme main'e bu dal birleşince gelir.

### Ekin modelinin gerçek Dünya'daki eksikleri (5 Aralık, `gercek-dunya`; sahibi: "ne gibi eksikleri ortaya çıktı onu bul araştır")
Yalnız tanı, model değişmedi: `tarim/GERCEK_EKSIKLER.md`. 840 bin hücrelik örneklem; GAEZ v4 düşük girdi (ekin bazında, 20 ekin)
ve 2010 hasat alanıyla. Toplam elverişlilik iyi (GAEZ düşük girdi Spearman 0,79, gözlem Pearson 0,46), ekin kimliği zayıf:
gözlenen baskın ekin bizim ilk üçümüzde %49, birincimiz %23; ilk iki ekin ekilebilir alanın %73'ünde 3 puan içinde. Başlıca
nedenler: sıralama verime değil uygunluğa göre; toprak puanı ekinden bağımsız (manyok, yam, darı; Calcisol tahılı); gece
sıcaklığı yalnız don için (tropik ovada patates); ova çeltiğinin akış suyu ve teras yok; sulama yalnız ana nehirler; ekin
coğrafyası 1600'e göre değil. Öncelik tablosu belgede; 1-4 ve 6 Dünyam'ı da değiştirir, sahibinin onayı beklenir.

### Ekin modeli düzeltmeleri (6 Aralık, `gercek-dunya`; sahibi: "Tamam düzeltmeleri yap")
`tarim/GERCEK_EKSIKLER.md` → "Düzeltmeler". En uygun ekin = uygunluk × değer × yılda hasat; değer 2010 hasat alanından
koşullu logitle kestirildi (blok çapraz doğrulama), karekökü alındı; kalori verimiyle sıralama denenip elendi (%12). Toprakta
ekin toleransı, patateste gece sıcaklığı, derece-gün sınırları, çeltikte teras + sızma + set içi birikim + su altı pH; gerçek
Dünya'ya HID 1900 sulama. Gerçek Dünya: ekin kimliği %23 → %45, ilk üç %49 → %68; toplam uyum hafif geriledi (gözlem
Pearson 0,46 → 0,43). Dünyam haritası da değişti: buğday %35, mısır %19, çeltik %10 (önce buğday %24, patates %10, nohut
%7, arpa %6,5); arpa %0,7'ye düştü (değer modern tercihten). Main'e girmedi; Dünyam verisi bu dalda. Test 46/46.

### Gerçek Dünya'ya bitki ve hayvanlar (8 Aralık, `gercek-bitki-hayvan` dalı, `gercek-olcek`ten; sahibi: "Bitki ve hayvan katmanını gerçek dünyaya ekleyelim… Sonra karşılaştırma yapalım")
Gerçek Dünya atlasına iki katman: Bitki örtüsü ve Hayvanlar (Topluluklar / Tür zenginliği), ikisinde Gözlem / Model seçimi; kartın
Yaşam bölümünde üç satır, gözlem ve model yan yana. Gözlem: Ramankutty ve Foley 1999 (potansiyel bitki örtüsü), RESOLVE 2017
(ekobölgeler), Jenkins vd. 2013 (memeli, kuş, kurbağa tür sayısı); Dünyam'ın sınıflarına çevrildi. Model: Dünyam'ın bitki/hayvan
kodu WorldClim ve ETOPO ile. Sonuç (alan ağırlıklı, buzsuz kara): biyom %48 aynı (kappa 0,44), orman/açık/çöl/tundra %75;
topluluk %60 (RESOLVE'a model %63, RF'den türetilen gözlem %61 uyuyor); tür zenginliği Spearman 0,86. Başlıca farklar: yağmur
ormanı az (BIOME1'in α 0,80-0,95 örtüşmesi mevsimsel orman veriyor), tayga fazla (RF'nin kuzey karışık ormanı), ılık yaprak
dökmeyen orman fazla (Pampa, ABD güneydoğusu); zenginlikte AET tek başına formül kadar iyi. Model değiştirilmedi. Ayrıntı
`gercek/README.md` → "Bitki ve hayvanlar", görseller `gercek/kiyas/`. Test geçti (hızlı yakınlaşma denetimi bir koşuda 65/60
istekle düştü, tekrarında 10; zamanlamaya bağlı). Main'e girmedi.
