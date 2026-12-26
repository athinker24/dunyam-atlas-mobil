# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 26 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv; §1 8 Aralık'a kadar, §6 9-17 Aralık, §8 18-22 Aralık, §9 23-25 Aralık).

## Yayında (main) özeti

- **Katmanlar:** Sıcaklık, Yağış, Köppen, Kar, Dolaşım (akıntılar hareketli), Yeryüzü (Yükseklik, Levhalar, Kaya, Görünüm,
  Maden, Tehlike), Bitki, Toprak, Tarım, Hayvanlar, İnsan (Ulaşım), su kaplaması; sınıflı katmanlarda lejant süzgeci.
  İklim: muson 0,4, kış fırtınası kapalı, çözünürlük 0,25°. Arazi: sahibin Merak 16k haritası (`tuval-16k`).
- **Tehlike** (18-20 Aralık): on tehlike, gerçek Dünya'da ayarlı (GEM, GVP, NOAA, JRC, GFED5, IBTrACS, NCEP, NASA heyelan);
  çığ ve ani sel gözlemsiz VARSAYIM; deprem fay terimiyle. Ayrıntı `uretim/tehlike/README.md`, `belge/arastirma/TEHLIKE.md`.
- **Ulaşım** (20-22 Aralık): yaya, atlı, kervan, nehir ve yelkenli; aylık. Görünümler: rota (dokunulan noktalardan,
  telefonda Dijkstra; haritanın altında kart), geçilebilirlik, doğal koridorlar (karartılmış zemin, magma rampası).
  Tekne nehir kolunu izler (`data/ulasim_nehir.json`); hız akış hızından (Manning ve süreklilik, Ren çekme teknesine
  ayarlı), debi 100 m³/s altı, akış 3 m/s üstü ve donuk ay kapalı; tekne kipinde kara hızı yayanın üçte biri, kartta
  karaya çıkışın nedeni, haritada kapalı kesimler kesik gri. Gerçek Dünya ayarı `gercek/uret/ulasim_ayar.py`
  (CLIWOC yelkenlisi, SRTM eğimi, OISST deniz buzu). Ayrıntı `uretim/ulasim/README.md`, `belge/arastirma/ULASIM.md`.
- **Gerçek Dünya atlası** ayarlardan ("Gerçek Dünya atlası").
- **Gök kipi** (23 Aralık, dal `claude/sharp-planck-w1fupv`; karttaki "Buradan göğe bak" ya da haritadaki ay düğmesi): üç ay, evreler,
  tutulmalar, zaman kadranı ve akış hızı, uzay görünümü (`uzay.js`), atlas verisinden 3B zemin (`arazi.js`). Yöntem
  `uretim/gok/README.md`, arayüz ve sahibinin istekleri `uygulama/README.md`. Denenmedi: gerçek
  telefonda dokunuş ve akıcılık. Sahibinin kararı: ayların adları (şimdilik iç, orta, büyük), takvimin başlangıcı.
- **Gök kipinin zemini yeniden** (25 Aralık, main'de): 70 görünüm türünün her biri kendi sahnesiyle
  (`arazi_tur.js`), gerçek nehir ve göllerle, gölge, bulut, mevsim ve karla. Neyin veri neyin varsayım olduğu `uygulama/README.md` →
  "Arazi". Ekran kartı iki kareden fazla gerideyse yeni kare beklenir (`mesgul`).
  Hız turu (25 Aralık, dal `claude/sharp-planck-w1fupv`): `uygulama/README.md` → "Arazi", "Hız".
  Denenmedi: gerçek telefonda akıcılık. Bitki resimleri işlemcide
  boyanır (`willReadFrequently`): ekran kartında boyanınca ilk kare ekran kartsız makinede 9-22 sn bekliyordu.
- **Gök olayları haritada** (23 Aralık; `tutulma.js`; karttaki "Tutulma yolları" ya da olay listesindeki "Haritada"): güneş tutulmasının
  yolu, örtülme eğrileri, yürüyen gölge; ay tutulması ve üç ayın buluşması nereden görünür; "En iyi yere git", "Buradan izle". Yalnız
  büyük ayın tutulmaları. Üç ayın birden Güneş'in önünden geçişi 1000 yılda yok, ortalama 4000 yılda bir; olay
  listesinde sıklığı ve takvim dışı örneği ("Örneği izle", `gok_ornek.json`) var (`uretim/gok/README.md`; 25 Aralık'ta main'e alındı). Denenmedi: gerçek telefon.
- **Kıyı ve renk sınırları yakında** (23 Aralık, dal `kiyi-keskin`): kıyı 10 km'lik tuval yerine sahibin 16k
  haritasından, ince girinti üretilmiş; sınıf sınırları eğri. Ayrıntı `uygulama/README.md`. Denenmedi: gerçek telefonda akıcılık.
- **Yatak değiştirme riski** (23 Aralık, dal `yatak-degistirme`): Tehlike > Su > Yatak, nehirler sınıf renginde, nehir
  kartında cümle. Gerçek Dünya'da 174 olaya ayarlı. Yöntem `uretim/tehlike/README.md`.
- **Dünyam'ın kendi hayvanları** (25 Aralık, dallar `hayvan-turleri`, `hayvan-kusur`): 118 yaşayan, 2 sönen tür. "Kaç tür" haritası, yer
  kartında türler, hayvan sayfası (resim, insanla boy, künye, besin zinciri), 12 dönemlik göç haritası, "Bütün hayvanlar" listesi.
  Yerler `goc-ve-evrim-simulasyonu` reposunda bu atlastan hesaplandı; atlas değişirse uygulama "yerleri eski" yazar
  (`uretim/hayvan/iz.py`). Yöntem ve varsayımlar `uretim/hayvan/README.md`, arayüz `uygulama/README.md`.
- **Deniz hayvanları** (26 Aralık, dal `hayvan-turleri`, main'de; sahibi: "Onaylıyorum, dala ekle"): 23 tür. Denize dokununca balon ve
  kart, "Deniz" süzgeci, hayvan sayfası, denizi boyayan göç haritası. Yöntem, varsayım ve sınırlar `uretim/hayvan/README.md` → "Deniz hayvanları".
  Bekleyen: Desmostylus ve dev deniz kaplumbağasının yeni resimleri (eskileri geçici). Denenmedi: gerçek telefon.
  Dal `deniz-kusur` (main'de; sahibi: "Bu kusurları düzelt"): avcı balinanın yerine 100 km avlanma payı, haritanın kenarı solar.
- **Göl hayvanları** (26 Aralık, dal `hayvan-turleri`, main'de; sahibi: "Ekle"): 6 tür. Göle ya da semenderin ırmağına dokununca liste, "Göl" süzgeci,
  hayvan sayfası, göle yaklaşan göç haritası. Yöntem ve varsayımlar `uretim/hayvan/README.md` → "Göl hayvanları". Denenmedi: gerçek telefon.
- **Zemin kusurları** (26 Aralık, dal `zemin-kusur`, main'de; sahibi: "Bu kusurları düzelt"): yamaca yapışık göletler, gökteki
  çapraz çizgiler, fiyort, kum denizi (sırtlar yumuşak, keskin sırtlı kumul yok). Ne değişti: `uygulama/README.md` → "Arazi", "Su düz durur". Denenmedi: gerçek telefon.
- **Gerçek Dünya'da "Buradan bak"** (26 Aralık, dal `gercek-bakis`, main'de; sahibi: "Bunun bir benzerini gerçek dünya atlasına da
  uygulamak istiyorum. Gerçek görüntülerle"): uydu görüntülü 3B arazi, gerçek Güneş, Ay ve yıldızlar, yörenin fotoğrafları. Yöntem
  `gercek/README.md` → "Buradan bak". Sahibi telefonda baktı: "daha yüksek çözünürlüklü ve okunabilir olsun… fotolar çok alakasız": Esri
  anahtarıyla ~1 m görüntü, yer adları, fotoğraf seçimi yeniden yazıldı. Sahibi kendi anahtarını girdi, "Tamam oldu"; anahtar main'in
  adresinde bir kez daha girilecek. Fotoğraflar artık en yakından uzağa dizilir.
- `sw.js` `AD` v49; uygulama testi 131/131.
- Dalların ayrıntısı: `belge/gecmis/GUNLUK.md` §6 ve §8 (9-22 Aralık), §9 (hayvanlar).

## Açık işler

- **Sıradaki:** canlı yaşamda insan konusu, ayrı ve en sona (sahibinin kararı).
- **Rota kıyı yerine dağdan geçiyor** (21 Aralık; sahibi: "Buna sonra bakarız"). Neden: Nisan'da kıyı ormanı yağışlı ay cezasıyla
  10 km/gün (orman 0,3 × 2/3), açık yayla eğimle bile 20-30 km/gün (2-12°D, 33-41°K ölçüldü). Seçenekler: yağışlı ay
  cezasını kapalı örtüde uygulamamak (kıyı ormanı 15 km/gün) ya da orman çarpanını yükseltmek (kaynaksız VARSAYIM); ikisi
  de görselle sorulacak.
- **Telefonda gözle denenmedi:** ulaşımın su kipinde hız (CPU 4 kat yavaşlatmada uzun nehir rotası 0,25 s); kara
  hızlarının gözlem sınaması yok; CLIWOC gemileri 1750-1854'ün, sahibin çağından hızlı olabilir.
- **Tehlikede yapılmayan:** Gerçek Dünya atlasında tehlike haritası; birleşik haritada lejant süzgeci ve uzak ölçek
  genel haritası.

## Sahibinin kararını bekleyen

- **Dallar** (25 Aralık'ta tam geçmişle sayıldı; bulut oturumu silemez, 403; GitHub → Branches): 106 dalın 84'ü bütünüyle main'in içinde,
  silinebilir. Kendine ait commit'i olan, silinirse o commit'leri giden 22 dal: `relief-16k`
  (birleştirilmesi önerilmiyor), `gercek-yasam`, `bulut-kapali-k8`, `gorunum-arastirma`, `bozkir-hedef`, `deney-akdeniz-bati`,
  `deney-bozkir`, `deney-dunya-k10`, `arazi-ana-4`, `arazi-ana-5-koprusuz`, `arazi-ana-10`, `arazi-tarih` ve `arazi-tarih-2` ... `-10`,
  `chore/doc-exploration-15387891262814060215`. İçerikleri main'e başka yoldan girmiş olabilir; tek tek bakılmadı. Sığ klonda bu sayım
  yanlış çıkar (`git rev-parse --is-shallow-repository`).

## Telefonda bakılacak

- Tehlike katmanı (birleşik harita renkleri, iki satırlı seçici, karttaki bölüm).
- Hayvanlar: göç haritası, uzun listede kaydırma. Gök kipi ve tutulma yolu: dokunuş, akıcılık. Yakında keskin kıyı: akıcılık.
- Ulaşım: tekne rotası ve kapalı nehir kesimleri, doğal koridorların yeni renkleri.
- Levhalar katmanının yeni görünümleri (Kabuk blokları, Okyanus tabanı) ve Geçmiş zaman çubuğu.
- Paletli katmanlar ve Köppen yakında sınıf seçimiyle çiziliyor (`katSec`, `sinifSec`); yazılımsal GPU'da ana çizim
  ~83 → ~117-150 ms ölçüldü, telefon GPU'sunda gözle bakılmadı.
- Gerçek Dünya atlası main'den ilk kez yayında; ayarlar → "Gerçek Dünya atlası".

## Bilinen engeller

- Dal silme ve GitHub API ile yazma bu oturumdan kapalı (403).
- Arazi değişikliği için tuvali `.glb`'den üreten ve akıntıları kıyıdan türeten araçlar repoda yok
  (`uretim/iklim/README.md` → "Arazi değişince").
- Gerçek Dünya üreticileri ham veri ister (`gercek/_ham/`, ~380 MB, `gercek/uret/indir.sh`); bulut oturumunda bir kez
  indirildi, oturum kapanınca gider.
