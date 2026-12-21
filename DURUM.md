# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 22 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; 17 Aralık'a kadarki ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv; §1 8 Aralık'a kadar, §6 9-17 Aralık).

## Doğal koridor görünümü (22 Aralık, dal `koridor-gorunum`; 22 Aralık'ta main'e alındı)

Sahibi: "Doğal koridorlar görünümünü daha okunabilir hale getirelim". Görselle sorulan üç seçenekten "A: Bant,
karartılmış zemin": veri aynı, kara karartılır, yoğunluk magma rampasıyla. Yalnız uygulama değişti; test 79/79.

## Tekne rotası (21 Aralık, dal `tekne-rota`; 22 Aralık'ta main'e alındı)

Sahibi: "Ulaşım sekmesinde tekne gemi olayının daha iyi çalışmasını sağlayalım. Her nehre akış yönüne göre ve akış hızına
göre dönemin şartlarına uygun şekilde bir hız yapalım. Aynı zamanda bunlar gerçekten nehir kolunu takip etsin, göllerde
vesaire de çalışsın, denizde okyanusta da". Nehir ağı `data/ulasim_nehir.json` (su.json kollarından, 23.475 kenar): tekne
kolun hücre sırasıyla gider, rota çizgisi kolun eğrisini izler. Akış hızı aylık debi ve yatak eğiminden (Manning, ortanca
~1,1 m/s); tekne hızı akış hızından (sabit güçlü çekme ya da kürek; Ren çekme teknesine ayarlı): akıntı yönünde ortanca 73,
karşı 23 km/gün. Debi 100 m³/s altı, akış 3 m/s üstü (çağlayan) ve donuk ay kapalı. Göller ızgarada korunur (65 gölün
hepsi), nehir ağzı ve göl çıkışı göle bağlı; nehirden denize geçiş gemi değişimi (1 gün). Deniz kuralı değişmedi (CLIWOC
yelkenlisi). Tarayıcı ve üretici tekne rotalarında da aynı süre (46 denetim süresi, 14'ü kol boyunca).
Sahibi rotanın "bazen karaya kaydığını" söyledi; nedenler (kapalı kesim, yürümenin çekilmekten hızlı olması) görselle
sorulunca "C: Nehirde kal" ve "Evet, göster" seçti: tekne kipinde kara hızı yayanın üçte biri (rota nehirde kalır), kartta
ayak başına karadaki yolun nedeni (nehir donuk, debi düşük, çağlayan, kestirme, nehre ya da kıyıya varış), haritada ayın
kapalı kesimleri kesik gri. Bedeli: donuk aylarda tekne yolculuğu çok uzar (örnek 650 km: Ağustos 19, Nisan 192 gün). Test 79/79.
22 Aralık, sahibi: "Ani yükseklik farkından dolayı olan bazı yerler çok bozuyor. Bunun elle yapılmış olduğunu unutma."
Akış hızı artık süreklilikle (genişlik w = 7,2 Q^0,5, derinlik eğimden çözülür; dik yatak sığlaşır): yıllık çağlayan
22.283 km'den 2.770 km'ye, Ağustos'ta ovada (300 m altı) 8.281 km'den 1.221 km'ye.
Bilinen: büyük menderesi karadan kestirebilir;
bazı büyük nehirlerin yayladan denize indiği son kesim çağlayan sayılıp kapalı. Ayrıntı `uretim/ulasim/README.md` "Nehir".

## Ulaşım düzeni (21 Aralık, dal `ulasim-gorunum`; 21 Aralık'ta main'e alındı)

Sahibi: "görüntü olarak çok aklıma yatmadı, erişilebilirlik olarak da sıkıntılı kullanımı. Ay değiştirmek sorun oluyor,
nokta koyduktan sonra kaldırmak sorun oluyor, ... gelen şey her yeri kaplıyor". Süre bantları kaldırıldı (görselle
sorulan dört seçenekten "D: Bant yok"); haritanın altında kart (toplam, ayaklar, Geri al, Temizle, araç); ay cetveli
ulaşımda; noktaya dokunmak kaldırır; dokunuş balon ya da iklim kartı açmaz. Test 78/78. Önizleme
`ulasim-gorunum-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Ayrıntı `uretim/ulasim/README.md` "Uygulama".

Açık (sahibi: "Buna sonra bakarız"): rota kıyı yerine dağdan geçiyor. Neden: Nisan'da kıyı ormanı yağışlı ay cezasıyla
10 km/gün (orman 0,3 × 2/3), açık yayla eğimle bile 20-30 km/gün (2-12°D, 33-41°K ölçüldü). Seçenekler: yağışlı ay
cezasını kapalı örtüde uygulamamak (kıyı ormanı 15 km/gün) ya da orman çarpanını yükseltmek (kaynaksız VARSAYIM); ikisi
de görselle sorulacak.

## main'de: ulaşım katmanı (20 Aralık, sahibi "Maine al"; dal `ulasim`)

Sahibi: "yürüyüş hesaplama olayı ... Ona bakalım. Direkt yapma ama"; kararlar (araçlar hepsi, görünümler hepsi, aylık,
yolsuz arazi), sonra "Başla". Araştırma `belge/arastirma/ULASIM.md` (dal `ulasim-arastirma`, `ulasim` onu içerir); yöntem,
sayılar ve VARSAYIM listesi `uretim/ulasim/README.md`. Gerçek Dünya ayarı `gercek/uret/ulasim_ayar.py` ->
`uretim/ulasim/ayar.json` (yelkenli hızı CLIWOC'a uydurulmuş R² 0,88; sefer sınamasında ortanca mutlak log hata 0,23,
kıyas 0,30; eğim ölçeği SRTM karolarında 2,57; deniz buzu eşiği OISST'de -1,1 °C). Dünyam `uretim/ulasim/ulasim.py` ->
`data/ulasim*.png`, `ulasim.json`. Uygulamada İnsan > Ulaşım: süre ve yol (telefonda anlık Dijkstra; sahibi "çizgiler benim koyduğum
noktalardan teker teker hesaplansın": her dokunuş yeni nokta, yol noktadan noktaya, toplam ayakların toplamı), geçilebilirlik,
doğal koridorlar; araç ve ay seçicisi. Test 76/76 (dört yeni: çok noktalı yol da; tarayıcı süreleri üreticinin denetimiyle aynı, dokununca süre ve
yol, koridor). Önizleme `ulasim-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Açık: telefonda hız ve görünüm gözle
denenmedi (su kipi CPU 4 kat yavaşlatmada 6,6 s); kara hızlarının gözlem sınaması yok; CLIWOC gemileri 1750-1854'ün,
sahibin çağından hızlı olabilir.

## main'de: doğal tehlikeler ve deprem fayları (20 Aralık, sahibi "Maine al"; `tehlike`, `tehlike-fay` dalları)

Sahibi: "Depremleri gerçekçi fay hattı şeklinde yapmayı deneyelim"; görselle "D". Deprem göstergesine fay terimi
eklendi (GEM etkin fay veritabanıyla gerçek Dünya'da ayarlı; Spearman 0,60 → 0,73); Dünyam'da faylar kıtasal levha
sınırları ve deformasyon kuşağındaki dağ önleri (VARSAYIM: gerçek fayları rastgeleden ~2 kat iyi bulur). Fay izleri
deprem haritasında çizgi. Önizleme `tehlike-fay-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Ayrıntı
`uretim/tehlike/README.md` "Faylar".

## main'de: `tehlike` (18-19 Aralık; 20 Aralık'ta main'e alındı)

Sahibi "Başla", "Devam et". On tehlike ve uygulama katmanı (Yeryüzü > Tehlike) hazır; önizleme
`tehlike-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Kurallar `uretim/tehlike/kural.py`, gerçek Dünya ayarı
`gercek/uret/tehlike_ayar.py` -> `uretim/tehlike/ayar.json`, Dünyam `uretim/tehlike/tehlike.py` -> `data/tehlike*.png`,
`tehlike.json`. Gözlemle ayarlı: deprem (GEM), volkan (GVP), tsunami (NOAA), taşkın (JRC), yangın (GFED5), tropik fırtına
(IBTrACS), fırtına (NCEP; uyum zayıf, kara Spearman 0,30), heyelan (NASA yöntemi, makalenin sınıf payları). Gözlemsiz
VARSAYIM kural: çığ, ani sel. Sahibinin 19 Aralık kararları uygulandı (eşik mutlak, tsunami 10 km/20 m, birleşikte en yüksek
tehlike, gruplu iki satır). Görünüm görselle (sahibi "Görüntüler çok aşırı sade ve düz"): tek tehlikede çok düşük boyanmaz, gri kabartmalı zemin, açıktan koyuya; birleşikte yalnız yüksek ve çok yüksek (`belge/arastirma/TEHLIKE.md` §3.1). Test 72/72. Yapılmayan: Gerçek Dünya atlasında tehlike haritası; birleşik haritada lejant süzgeci
ve uzak ölçek genel haritası. Ayrıntı ve bütün varsayımlar `uretim/tehlike/README.md`.

## main'de: `tehlike-arastirma` (18 Aralık; 20 Aralık'ta main'e alındı)

Sahibi: yeni katman olarak doğal tehlikeler ("3 mantıklı"); bileşenler deprem, volkan, tsunami, tropik fırtına, taşkın,
heyelan ve "Toprak kayması, sel, yangın, çığ, fırtına gibi şeyler de"; görünüm birleşik ve tek tek ("İkisi de"); Gerçek
Dünya'da ayar ("Evet"). Araştırma ve plan `belge/arastirma/TEHLIKE.md` (on bileşen, her birinin girdisi, kuralı, gözlem
verisi ve zayıflığı; önerilen sıra). Kod yazılmadı.

## Yayında: 18 Aralık küçük işler (hepsi main'de)

- **`maden-gri`** (sahibi: "maden katmanında belli birşey olmayan yerler şuan beyaz, çok göz alıyor"; görselle "B: Açık gri",
  sonra "Bir ton daha karart"): maden ili olmayan zemin krem beyaz (232, 228, 219) → gri (128, 128, 126). Yalnız palet ve
  `maden.json` `bos.renk` değişti; aile renkleri aynı (`uretim/maden/README.md` "Renkler").
- **`karar-18-aralik`** (sahibi: "İki kararı da sor"; görselle seçti): tür zenginliği eşikleri gerçek Dünya'ya ayarlı
  (0,30 / 0,77 / 0,82 / 0,92; Dünyam'da yüksek ve çok yüksek %18,6 → %0,7; Gerçek Dünya atlasında model döşemeleri yeniden
  sınıflandı, gözlem 0,2 adımla kaldı, sınıf uyumu %51,1 → %63,9; `uretim/hayvan/README.md`). Derin Göl Yarığı ve Mavi
  Dağlar kireçtaşı varsayımları karar oldu, kod değişmedi (`uretim/kaya/README.md`).
- **`belge-18-aralik`**: eski DURUM bölümleri ve geçersiz tektonik turları arşive (`belge/gecmis/GUNLUK.md` §6, §7).
- **`belge-18-aralik-2`** (sahibi: "Dokümanları güncelle.", sonra "Maine al"): DURUM ve `gercek/README.md` bu işlere göre.

## Yayında: `tektonik-son` (18 Aralık main'e alındı, sahibi: "Maine al"; `main` (maden-arastirma) üstüne)

Sahibi: "Tektonik katmanı ekteki atlas_tektonik_son paketine göre yeniden kur…", aynı gün üç tur daha; dördüncü (son) tur:
"Ön yay kuralını kapat … Uyum farkları kabul … Eşik'te volkan yayı yok … 19°G'deki Doğu / Güney sınırı dönüşüm fayı … doğrula
… Anahtarlar, alan adları, levha kimlikleri ve tuval boyutu donduruldu. Zinciri koş." Ayrıntı `uretim/tektonik/README.md` "SON PAKET".
- **Girdi:** `girdi/tektonik/` paketin son sürümü (`PAKET.md`; `sinirlar.json` anahtar, ad, tur, ust, alt, kesim adı ve
  dalma alanı, dalma_kesimleri; `tarih.json` yer_adlari; `hendek_olcum.json`; `gecmis/`, `bloklar/`, taban yaşı). Eski 8k
  kimlik, uzak okyanus, hikâye tabloları ve `HIKAYE.md` silindi. Paket donduruldu: anahtar, alan adları, levha kimlikleri ve
  tuval boyutu değişmeyecek (ad ve açıklama metinleri değişebilir).
- **Model:** levha kimliği paketin tuvalinden olduğu gibi; ön yay kuralı kaldırıldı (kod silindi). Üst levha paketin `ust`
  alanından. Uyum 0,914 (paket 0,913); kalan sınır başına farklar ölçüm yönteminden, sahibi kabul etti. Yay kuşağı yalnız
  `dalma_kesimleri`'nde: Doğu Hendeği ve kolları, Ada Hendeği, Sarı çarpışmasının 6°K güneyi; Eşik'te yay yok (paket de öyle).
- **Taban yaşı:** 19°G'deki Doğu / Güney dönüşüm fayında yaş sıçraması yok (doğrulandı); karşılığı 17,4°D'de Güney Levhası
  içinde ~80 My'lik kuzey güney basamak (kırık kuşağı izi, yalnız Okyanus tabanı görünümünde).
- **Uygulama:** Levhalar katmanında üç görünüm (Levhalar | Kabuk blokları | Okyanus tabanı), lejant panelinde Geçmiş
  (zaman çubuğu, 91 yaş). Yeni veri `blok.png`, `taban_yasi.png`, `tektonik_gecmis.json`; `sw.js` v36.
- **Aşağı katmanlar:** kaya sınırları ve kuşağı paketin `anahtar`ıyla arar, bulunamazsa hata verir. Dördüncü turda kaya, bitki, toprak, tarım, hayvan, maden, görünüm, sade yeniden koşuldu (su zinciri gerekmedi; `derinlik.py` sahibin 16k haritasından, değişmedi). Kural kalkınca hendek kıyıdan biraz açıldı: Doğu Yay Dağları %1,42 → %1,15, Andosol %2,18 → %2,09, porfiri ve epitermal yataklar %1,63 → %1,39; Mor %1,97, Sarı %1,61, Güney omzu %0,44 değişmedi; biyom ve tarımda en çok 0,1 puan. Tuzak Çanağı bozkır biyomu %43,18, bozkır sürüleri %39,67 (değişmedi). Test 70/70.
- **VARSAYIM (sahibine söylendi):** blok renkleri (önizlemeye gözle yakın).

## Yayında (main) özeti

- **Katmanlar:** Sıcaklık, Yağış, Köppen, Kar, Dolaşım (akıntılar hareketli), Yeryüzü (Yükseklik, Levhalar, Kaya, Görünüm,
  Maden), Bitki, Toprak, Tarım, Hayvanlar, su kaplaması; sınıflı katmanlarda lejant süzgeci. İklim: muson 0,4, kış
  fırtınası kapalı, çözünürlük 0,25°. Arazi: sahibin Merak 16k haritası (`tuval-16k`).
- **Gerçek Dünya atlası** ayarlardan ("Gerçek Dünya atlası").
- `sw.js` `AD` v36; uygulama testi 70/70.
- 9-17 Aralık arasında main'e alınan dalların ayrıntısı (`maden-arastirma`, `bitki-biome1`, `akinti-hareket`, `tuval-16k`,
  `ince-16k`, `volkan-ic-deniz`, arazi-ana v21-v28, `gercek-esitleme`, `profil-hazirlik`, repo düzeni):
  `belge/gecmis/GUNLUK.md` §6.

## Sahibinin kararını bekleyen

- **Birleşmiş eski dallar** GitHub'da duruyor (44 tane, artı 17-18 Aralık'ta birleşen `akinti-hareket`, `bitki-biome1`, `maden-arastirma`,
  `tektonik-son`, `belge-18-aralik`, `karar-18-aralik`, `maden-gri`, `belge-18-aralik-2`; bulut oturumu silemez, 403).
- **Birleşmemiş dallar** (silinirse işleri gider): `relief-16k` (birleştirilmesi önerilmiyor), `gercek-kaya`, `gercek-yasam`,
  `gercek-dunya`, `bulut-kapali`, `bulut-kapali-k8`, `hayvanlar`. Silmek: GitHub → Branches.

## Telefonda bakılacak

- `tehlike` dalı: Doğal tehlikeler katmanı (birleşik harita renkleri, iki satırlı seçici, karttaki bölüm).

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
