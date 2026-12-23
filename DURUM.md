# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 23 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; 22 Aralık'a kadarki ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv; §1 8 Aralık'a kadar, §6 9-17 Aralık, §8 18-22 Aralık).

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
- **Gök olayları haritada** (23 Aralık; `tutulma.js`; karttaki "Tutulma yolları" ya da olay listesindeki "Haritada"): güneş tutulmasının
  yolu, örtülme eğrileri, yürüyen gölge; ay tutulması ve üç ayın buluşması nereden görünür; "En iyi yere git", "Buradan izle". Yalnız
  büyük ayın tutulmaları. Üç ayın birden Güneş'in önünden geçişi 1000 yılda yok (`uretim/gok/README.md`). Denenmedi: gerçek telefon.
- **Kıyı ve renk sınırları yakında** (23 Aralık, dal `kiyi-keskin`): kıyı 10 km'lik tuval yerine sahibin 16k
  haritasından, ince girinti üretilmiş; sınıf sınırları eğri. Ayrıntı `uygulama/README.md`. Denenmedi: gerçek telefonda akıcılık.
- **Yatak değiştirme riski** (23 Aralık, dal `yatak-degistirme`, main'de DEĞİL): Tehlike > Su > Yatak, nehirler sınıf renginde, nehir
  kartında cümle. Gerçek Dünya'da 174 olaya ayarlı. Yöntem `uretim/tehlike/README.md`.
- `sw.js` `AD` v42; uygulama testi 100/100.
- 9-22 Aralık arasında main'e alınan dalların ayrıntısı: `belge/gecmis/GUNLUK.md` §6 ve §8.

## Sıradaki iş: canlı yaşam (22 Aralık; başlamadı, yeni sohbette yapılacak)

Sahibi: "kastım dünyama özgün hayvanlar. Göç ve evrim reposundan gibi". Kaynak sahibin kendi reposu
`athinker24/goc-ve-evrim-simulasyonu` (herkese açık; önce oradaki `CLAUDE.md`). Aynı dünyanın eski, varsayımlı hâli: 16 bölge,
~4 milyon yıl, 12 faz, 107 tür. Veri: `data/species.json` (ad, vücut şablonu, aile, kademe, kütle, köken bölge, ata),
`data/phases/01..12.json` (faz ve bölge başına tür, göç, evrim, sönme; 12 = bugün), `data/world.json` (bölgeler, kapılar). Tür adları vücut şablonudur, tarih değil (o reponun 1. mutlak kuralı).

**Esas olan atlas** (22 Aralık, sahibi: "O repodaki harita eski ve varsayımlar üzerine kuruluydu. Şuanki harita topografik,
coğrafi ve iklimsel olarak çok daha gelişmiş bir seviyede. Ayrıca iklimler de orada farazî idi."):
- **Alınmaz:** o reponun haritası, bölge maskesi, bölge iklimleri ve yağışları, dağ yükseklikleri. Atlas onlara
  uydurulmaz, iki iklim uzlaştırılmaz.
- **Alınabilir:** tür kataloğu (vücut şablonu, aile, kademe, kütle, soy) ve kural kitapları (`kural-kitabi-01..06`: kim,
  neden, nasıl göç eder, besin zinciri).
- **Yeniden kurulur:** türün nerede yaşadığı atlasın iklim, biyom ve arazisinden, gezegen çapında kuralla. Türün
  `koken_bolge`'si yalnız hangi ortam için tasarlandığına dair ipucudur.
- **Sahibine sorulacak:** 12 fazlık göç ve evrim tarihi eski haritanın kapılarına ve farazi iklimine dayanıyor (kara köprüsü,
  boğaz, çöl geçidi). Atlasla baştan mı kurulacak, yalnız bugünkü türler mi alınacak? Atlasta karşılığı olmayan
  ortam için tasarlanmış tür ne olacak?
- Bugünkü hayvan katmanında kurgu tür yok, örnekler Dünya'dan (`uretim/hayvan/README.md`).

**İklim ve ortam nereden okunur** (hepsi repoda, izlenir):
- `data/atlas.json` (`data.regions.global`): 12 aylık sıcaklık ve yağış (`aylik`), Köppen, yükseklik; `bounds` ile enlem,
  boylam. Yakın ölçek: `data/yagis_*.png`, `kar_*.png`, `yukseklik.png`. Rüzgâr ve deniz sıcaklığı `dolasim.png`.
- Ortam: `bitki_veri.png` + `bitki.json` (biyom, örtü yapısı), `gorunum*` (yer şekli), `su.json` (göl, nehir, aylık rejim),
  `hayvan_veri.png` + `hayvan.json` (bugünkü topluluklar). Kod çözümü her `.json`'un `kodlar` alanında ya da katman README'sinde.
- **Yeni oturumda olmayan:** `_` ile başlayan önbellekler izlenmez. `hayvan.py` bunları ister; önce sırayla
  `uretim/buzul/iklim_kos.py --res 0.25 --cikti uretim/buzul/_iklim_bugun025.npz` (~16 dk), su zinciri
  (`uretim/su/README.md`), `uretim/bitki/bitki.py`. İlk eşleştirme için gerekmez, izlenen veri yeter.
- Buzul çağı iklimi (evrim tarihi kurulacaksa) da önbellek: `iklim_kos.py --dT -6 --deniz -120 --egiklik 22`
  (`uretim/buzul/README.md`).

## Açık işler

- **Rota kıyı yerine dağdan geçiyor** (21 Aralık; sahibi: "Buna sonra bakarız"). Neden: Nisan'da kıyı ormanı yağışlı ay cezasıyla
  10 km/gün (orman 0,3 × 2/3), açık yayla eğimle bile 20-30 km/gün (2-12°D, 33-41°K ölçüldü). Seçenekler: yağışlı ay
  cezasını kapalı örtüde uygulamamak (kıyı ormanı 15 km/gün) ya da orman çarpanını yükseltmek (kaynaksız VARSAYIM); ikisi
  de görselle sorulacak.
- **Telefonda gözle denenmedi:** ulaşımın su kipinde hız (CPU 4 kat yavaşlatmada uzun nehir rotası 0,25 s); kara
  hızlarının gözlem sınaması yok; CLIWOC gemileri 1750-1854'ün, sahibin çağından hızlı olabilir.
- **Tehlikede yapılmayan:** Gerçek Dünya atlasında tehlike haritası; birleşik haritada lejant süzgeci ve uzak ölçek
  genel haritası.

## Sahibinin kararını bekleyen

- **Birleşmiş eski dallar** GitHub'da duruyor (44 tane, artı 17-18 Aralık'ta birleşen `akinti-hareket`, `bitki-biome1`, `maden-arastirma`,
  `tektonik-son`, `belge-18-aralik`, `karar-18-aralik`, `maden-gri`, `belge-18-aralik-2`, 18-22 Aralık'ta birleşen
  `tehlike-arastirma`, `tehlike`, `tehlike-fay`, `ulasim-arastirma`, `ulasim`, `ulasim-gorunum`, `tekne-rota`,
  `koridor-gorunum`; bulut oturumu silemez, 403).
- **Birleşmemiş dallar** (silinirse işleri gider): `relief-16k` (birleştirilmesi önerilmiyor), `gercek-kaya`, `gercek-yasam`,
  `gercek-dunya`, `bulut-kapali`, `bulut-kapali-k8`, `hayvanlar`. Silmek: GitHub → Branches.

## Telefonda bakılacak

- Tehlike katmanı (birleşik harita renkleri, iki satırlı seçici, karttaki bölüm).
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
