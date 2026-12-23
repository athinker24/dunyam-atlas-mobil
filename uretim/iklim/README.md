# İklim: motor ve atlas verisi

`uret.py` dünyayı `girdi/`'den okur, iklim motorunu (`uretim/iklim/motor/`) koşar, iç tutarlılık raporunu basar ve `data/atlas.json`
ile harita dokularını yazar (`doku.py`: `doku.png`, `yukseklik.png`, `kabartma*.jpg`, `yagis_*.png`, `kar_*.png`;
`dolasim.png`). Yanındakiler:

| dosya | ne |
|---|---|
| `uret.py` | tek giriş noktası; `--res 1.0` kaba deneme (~1 dk), varsayılan 0,25° (~12-16 dk) |
| `doku.py` | ~0,033° harita dokuları: ince yükseklik (tuval + sahibin 16k'sı, `_ince_metre`), ince iklim (`_ince_iklim`), ince yağış (`_yagis_carpan`) |
| `kiyi.py` | çizilen kıyı: 16k haritadan işaretli uzaklık (`doku.png` R; 128 = kıyı, ≥ 128 kara). `doku.py` çağırır; tek başına koşunca iklimi hesaplamadan yalnız kıyıyı ve `surum`'u yeniler (~30 sn) |
| `ayrinti.py` | uygulamanın arazi ayrıntısı girdisi `data/ayrinti.png`; arazi değişince elle |
| `kabartma_kaydet.py` | sahibin editör görselini kabartma kaynağı yapar (`girdi/kabartma_kaynak.jpg`); görsel KONTURSUZ olmalı |
| `mevsim_olc.py` | yağışın mevsimselliğini ve korunan istekleri ölçer; veri yazmaz (`--p` params denemesi, `--kod`/`--kiyas`) |
| `tara.py`, `tara_ciz.py` | parametre taraması ve seçenekleri yan yana Köppen haritası; çıktı `_tara/` (izlenmez) |
| `uretim/iklim/motor/` | iklim motoru (saf numpy + scipy) |

```bash
pip install -r requirements.txt
python uretim/iklim/uret.py --res 1.0 --ozet     # kaba deneme
python uretim/iklim/uret.py --ozet               # gerçek çözünürlük (0,25°)
```

**İç tutarlılık kontrollerinden biri düşerse veri YAZILMAZ** (`--zorla` ile geçilir). Kontroller modelin kendi fiziğiyle
çelişip çelişmediğine bakar (sıcaklık enlemle düşüyor mu, yüksek yerler soğuk mu, yarıkürelerin mevsimleri ters mi,
okyanusun mevsim genliği karadan küçük mü, sınıf dağılımı dejenere mi). Düşen kontrol neredeyse her zaman bozuk girdidir
(ters yükseklik haritası, yanlış `sea_level_value`, saçma parametre), model hatası değil.

GitHub'da: `girdi/dunyam*.json`, arazi, kabartma kaynağı ya da `uretim/iklim/` değişince `.github/workflows/veri.yml`
`uret.py`'yi koşar, uygulama testini geçerse değişen `data/`'yı commit eder. `surum` (içerik özeti) aynıysa commit yok:
`atlas.json`'daki `uretim` zaman damgası her koşuda değişir, `git diff` bu yüzden yanıltır. veri.yml yalnız atlas ve
dokuları üretir; aşağı katmanlar (su, kaya, bitki, toprak, tarım, hayvan) elle koşulur (CLAUDE.md, "Üretim zinciri").

## Neyi nereden değiştirirsin

| ne | yer |
|---|---|
| gün uzunluğu, eksen eğikliği, deniz seviyesi sıcaklığı, yıl | `girdi/dunyam.json` üst seviye |
| yağış, muson, kuşak salınımı, engellenme, girdap | `girdi/dunyam.json` → `params` |
| deniz seviyesi değeri, en yüksek nokta, yükseklik eğrisi | `girdi/dunyam.json` → `heightmap` |
| okyanus akıntıları | `girdi/dunyam.currents.json` (elle; motor akıntı türetmez) |
| arazi | `girdi/dunyam_heightmap.png` (16 bit gri, 2:1 eşdikdörtgen) |
| hesaplama yöntemi | `uretim/iklim/motor/` (`moisture.py`, `temperature.py`, `circulation.py`, `koppen.py` …) |

`dunyam.json`'daki `_` ile başlayan alanlar **karar günlüğüdür**: her ayarın neden o değerde olduğu ve elenen seçenekler.
Bir ayarı değiştirirken notunu da güncelle; notla veri çelişirse bu bir hatadır. Bugünkü ayarın gerekçeleri:
`_dunya_deneyi` (Dünya değerleri), `_col_kusagi` (muson 0,4, kış fırtınası kapalı), `_ruzgar_ayari` (rüzgâr ve nem bütçesi
gerçek Dünya'da), `_kis_girdabi` (girdap nem karışımı), `_su_butcesi` (nem korunumu), `_akintilar`.

## Motorun yapısı

GCM değil: akışkanlar dinamiği yok. Katmanlı, belirlenimci hesap. Koşma sırası bağımlılıklara göredir ve bilerek özgün
katman numaralarından farklıdır; gerçek sırayı bilen tek yer `uretim/iklim/motor/model.py`:

```
dolasim -> SST -> taban kara sicakligi -> denizellik -> muson
                                            ^             |
                                            +-------------+   (TEK dongu)
                                  -> lapse -> nem -> koppen
```

Kırılması kolay sıra kısıtları:
- Okyanus karadan önce çözülür (kara enerji dengesi okyanusa zayıf-sıcaklık-eğimi terimiyle bağlı).
- Denizellik lapse'ten önce: hava kütlesi deniz seviyesinde değişir, sonra kaldırılır; `apply_lapse` son sıcaklık adımı.
- Tek geri besleme geçişi (zonal rüzgâr → sıcaklık → basınç anomalisi → rüzgâr → sıcaklık); sabit geçiş sayısı
  belirlenimciliği korur.
- Küresel koşular boylamda sarmalanır: her katman `Grid.ddx` / `smooth` / `sample` / `wrap_j` kullanır, ham
  `np.gradient(..., axis=1)` değil.
- Kara maskesi kaynak çözünürlüğünde, küçültmeden ÖNCE hesaplanır (tersi dar boğazları kapatır).

Değişmezler:
- `Grid.lat` kuzeyden güneye, azalan.
- `grid.elev` okyanusta deniz tabanıdır; hava akışını düşünen her şey `np.maximum(elev, sea_level_m)` ile kelepçeler
  (unutulunca her kıyıda sahte 3.100 m'lik tırmanış çıkmıştı).
- Rüzgâr kuralla dayatılmaz, her zaman basınç eğiminden türer (`monsoon.py` yalnız basınç anomalisi ekler).
- Elle yazılan dünya dosyaları güven sınırıdır: `load_currents` her akıntıyı doğrular; `uret.py` ve `mevsim_olc.py` motorun
  okumadığı `params` adında durur (`bilinmeyen_params`). Yeni parametre katmanın `DEFAULTS`'una ya da `params.get("..")`.
- Motor çekirdeği saf numpy + scipy (`_heightmap_oku` Pillow'la okur; `rasterio` yok). `uretim/iklim/motor/reference.py` YOKTUR ve
  olmamalı (Dünya doğrulamasına özeldi).
- Nem çözücüsü 12 ayı `fork` ile paralel çözer, sonuç bit bit aynı; `DUNYAM_ISCI=1` sıralı.

## Yüzey akıntısı alanı (uygulamanın Akıntı gösterimi)

16 Aralık, sahibi: "bütün dünya sularını kaplayan akıntı görüntüleri ... o şekilde" (Gerçek Dünya'daki şamandıra
akıntısı gibi). `akinti_alan.py`, `uret.py` `dolasim()` içinde koşar, `data/akinti.png` yazar (kendi ~0,5° ızgarası, `dolasim.akinti_w`
× `akinti_h`, 12 ay; R, G = u, v, ölçek `atlas.json` `dolasim.akinti_ust`; B = 255 deniz). **Motorun sıcaklık hesabına girmez**: deniz
sıcaklığını hâlâ elle çizilen akıntılar (`girdi/dunyam.currents.json`) belirler; bu alan yalnız görüntü ve kart içindir.

Kural, gezegen çapında ve bölgeye özel değil; motorun aylık yüzey rüzgârından:
- **Jir dolaşımı (Stommel 1948):** `r∇²Ψ + β∂Ψ/∂x = rot(τ)/ρ`, τ = ρ_hava·C_D·|U|·U, her kıyıda Ψ = 0, havzanın kendi
  geometrisinde ve bütün küre üzerinde çözülür (sonra uygulama penceresine kesilir). Batı kenarındaki dar hızlı akıntı ve
  geniş yavaş iç akış kendiliğinden çıkar. Taşınım etkin bir derinliğe bölünerek yüzey hızı olur.
- **Ekman sürüklenmesi:** rüzgâr hızının bir kesri, kuzeyde 45° sağa (güneyde sola); ekvatorda açı 0'a iner ve kesir
  büyür (Coriolis kaybolur, alizeler suyu batıya sürer). Ters dönen gezegende β ve açı işaret değiştirir.
- **Elle çizilen akıntılar** (`speed_cm_s` olan dördü) motorun sıcaklık desenindeki ağırlıkla (taper·exp(-(d/genişlik)²))
  alanın yerini alır: sıcaklığı belirleyen akıntı akışta da görünür. Hızları VARSAYIM (`currents.json` `_hiz`).
- **Girdaplar** (17 Aralık, sahibi: "varyant da yok hepsi aynı gözüküyor tek bir yönde gidiyorlar"): durağan orta ölçekli
  girdaplar, akım fonksiyonu ~180 km'lik süzülmüş gürültü, hızı yerel büyük ölçekli akıma göre `4 + 0,5·L` cm/s. Kural
  gerçek Dünya'da ölçüldü (`akinti_kiyas.py girdap`): şamandıra akıntısının 2°'den küçük ölçekli kalıntısı L 3, 7, 15,
  25, 45 cm/s'de 5,7 / 7,8 / 11,1 / 19,1 / 33,2 cm/s; kural 5,4 / 7,6 / 11,2 / 16,3 / 26,3. Girdapların YERİ
  belirlenimci gürültüden gelir, fiziksel konum iddiası yoktur (VARSAYIM); şiddeti ve boyu ölçümden.
- **Kıyıya uydurma** (aynı gün, sahibi: "bariz şekilde dünyamdaki kıyıları takip etmiyor"): alanın kıyıdan geçen ve
  ıraksayan kısmı Helmholtz izdüşümüyle atılır (∇²φ = ∇·u, kıyıda ∂φ/∂n = 0; u − ∇φ). Akım kıyıya çarpıp kaybolmaz,
  kıyı boyunca döner. Bedeli: Ekman'ın ıraksayan kısmı (ekvatorda yükselim, kıyıdan açılma) görünmez. Gerçek Dünya'da
  ölçüye etkisi küçük: r 0,56 → 0,55, yön uyumu 0,64 → 0,62, hız oranı 1,06 → 0,92; ekvator kuşağı 16 → 11 cm/s
  (gözlem 20).

**Gerçek Dünya'da ayar** (`akinti_kiyas.py`: NCEP 10 m rüzgârından hesaplanan alan, GDP şamandıra iklimsel akıntısıyla,
1°, 60°G-60°K, alan ağırlıklı, yıllık): 432 katsayı üçlüsü + ekvator çarpanı tarandı. Seçilen: Ekman kesri 0,015, ekvator
çarpanı 4, etkin derinlik 120 m, batı kenarı genişliği 80 km (ızgara 1,2 hücreyle sınırlar). Sonuç: u-v ilişkisi r 0,56,
hız ağırlıklı yön uyumu (cos açı) 0,64, ortalama hız oranı 1,06. Yalnız Ekman r 0,49, yalnız jir r 0,44. Kuşaklara göre
ortalama hız (model / gözlem, cm/s): 60-30°G 18/13, 30-10°G 11/8, 10°G-10°K 16/20, 10-30°K 9/10, 30-60°K 6/9.
En hızlı %1: model 40, gözlem 56 cm/s (batı kenarı akıntıları 1° ızgarada yayvan).

Sınırlar: adaların çevresindeki net dolaşım çözülmez (her kıyıda Ψ = 0), bu yüzden kıtalar arası kuşak akıntıları
(Antarktika Çevresi) yalnız Ekman'dan gelir ve Güney Okyanusu fazla hızlı çıkar; dönen girdaplar, ekvator karşı akıntısı
ve gelgit yok. Dünyam'ın motor rüzgârı açık denizde boylamca düzgün ve kara payı %6,5 olduğundan büyük ölçekli akış
uzakta kuşaklıdır (kapalı havza yok, jir kuracak kıyı az); çeşitlilik girdaplardan, kıyıdaki dönüşten ve elle çizilen
akıntılardan gelir. Uygulamada parçacık haritanın ince kara maskesine değince yeniden doğar. Dünyam'da en hızlı hücre ~1,5 m/s (kıtanın doğu
kıyısının kuzeyinde, aylık).

## Bilinen sınırlar

Bir sonucu "hata" diye kovalamadan önce bak.
- **Yağış zayıf katman.** Yerini rüzgâr alanı ve nem taşınımı belirler; bir katsayıyla düzelmez. Gerçek Dünya'da 1°'de
  yağışın yeri r 0,55 (7 Aralık ayarıyla).
- **Yağış fazla mevsimsel.** Şema `p ~ W^a · conv^b`; yakınsama çekilince mevsim dışı yağış sıfıra çöker. Ölçmek için
  `mevsim_olc.py`.
- **Gezici siklon yok, yaklaşıkları var.** `storm_c` (kış fırtınası, Dünyam'da 7 Aralık'tan beri 0, `_col_kusagi`) ve
  baroklinik girdap nem karışımı (`eddy_baro_k` 6, sırtlarda engelli; `_kis_girdabi`): eksik siklonları büyütülmüş
  difüzyonla telafi eder.
- **Basınç kuşakları ITCZ ile katı kayar** (`circulation._belt_nodes`); Akdeniz kuşağı bu salınımdan gelir. Yıllık
  ortalama rüzgâr vektörü zayıftır, uygulama yıllık hız için aylık hızların ortalamasını kullanır. `belt_shift_decay`
  deneme düğmesi kapalı.
- **60-70° kuşağında mevsim genliği yetersiz**; `transport_seasonal_lat_deg` kapalı.
- **Deniz buzu yalnız hafif**: okyanus donma noktasında kelepçelenir, `sea_ice_air` kıyıya buz üstü havası taşır;
  buz-albedo bilerek yok (`_deniz_buzu`).
- **`gravity_ms2` okunmaz** (bilerek; `test_gravity_is_inert`).
- **Su bütçesi**: `conserve_moisture` 1 ile yakınsama ve girdap yağışı nemden düşülür; sabit `evap_max` tavanı YANLIŞ
  (`_su_butcesi`).

## Çözünürlük tuzağı

Akış engellenmesi ilerletme adımı (25 km) başına kazanılan yüksekliğe bakar; ince ızgarada arazi daha pürüzlüdür
(0,5°'de ortalama tırmanış 152 m, 0,26°'de 189 m). Aynı `blocking_dz_m` ince çözünürlükte daha sert engeller.
**Engellenme ve eğim eşiklerini koşacağın çözünürlükte seç.** Aşağı katmanların eğim eşikleri de bu yüzden kaba ızgarada
hesaplanıp büyütülür.

## Arazi değişince

Sahibi yeni arazi verdiğinde (Merak haritası): `girdi/dunyam_heightmap.png` (gezegen tuvali) ve `girdi/dunyam_ana_16k.png`
(ince ayrıntı; kaydı `girdi/tektonik/kayit.json`) yenilenir, `girdi/dunyam.json` → `heightmap` güncellenir. Tuvali
`.glb`'den üreten `_mk_heightmap.py` ve akıntıları kıyıdan türeten `_akinti_kur.py` bu repoda YOK (eski masaüstü projede
kaldı); son araziler sahibin paketlerinden elle oturtuldu (`_heightmap_kaynak`). Sonra editörden KONTURSUZ yeni kabartma
görseli: `python uretim/iklim/kabartma_kaydet.py <görsel>` (`uret.py` görselin karaya oturmasını ölçer, %95'in altında
uyarır). Ardından bütün zincir (CLAUDE.md). Sıra kuralı: yükseklik eğrisi düzelmeden nem düğmeleri (`convective_c`,
`rh_ocean`, `blocking_*`) ayarlanmaz; bayat eşlemeyle ayarlanan düğmenin yanlışlığı arazi kusuru gibi görünür.
