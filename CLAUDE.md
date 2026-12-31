# CLAUDE.md: Dünyam Atlası

Bu dosya bu repoda çalışan Claude Code oturumları içindir. İki amacı var: **dünyanın sahibinin ne istediğini** kaybetmemek
ve **neyin nerede, neden öyle durduğunu** yeniden keşfetmek zorunda kalmamak. Kalıcı kurallar burada; anlık durum
`DURUM.md`'de; her katmanın yöntemi ve karar günlüğü kendi `README.md`'sinde; geçmiş `belge/gecmis/GUNLUK.md`'de.

- **Oturuma başlarken `DURUM.md`'yi oku**, bitirirken güncelle.
- Belgeler, kod yorumları ve sahiple konuşma **Türkçe**.
- Sahibi yalnız telefondan, GitHub ve bulut Claude Code oturumuyla çalışır (26 Eylül'den beri). Bilgisayar, eski
  masaüstü projesi ("Proje 3") ve oradaki araçlar (`_mk_heightmap.py`, `_akinti_kur.py`, Dünya doğrulama verisi)
  ERİŞİLEMEZ; repo tek kaynaktır.

## 1. Bu repo nedir

Kurgusal bir gezegenin (Dünyam) atlası: telefona kurulan bir PWA ve onun verisini üreten hesap zinciri. İklim motoru bir
GCM değil; katmanlı, belirlenimci bir hesap: girdi yükseklik haritası ve gezegen parametreleri, çıktı 12 aylık sıcaklık
ve yağış ile Köppen-Geiger sınıfları. Üstüne kurulan katmanlar: levha tektoniği, buzul geçmişi, göl ve nehirler, kaya
illeri, bitki örtüsü, toprak, tarım (16-17. yüzyıl ekinleri), hayvanlar (Dünyam'ın kendi türleri), maden
yatakları (bugün bilinenler; yöntem `uretim/maden/README.md`), doğal tehlikeler, ulaşım (araç ve aya göre yolculuk süresi;
`uretim/ulasim/README.md`), üç aylı gökyüzü (`uretim/gok/README.md`). Yanında aynı arayüzle gerçek veriden bir
**Gerçek Dünya atlası** (`gercek/`): Dünyam'ın kurallarını gerçek Dünya'da sınamak için.

## 2. Dosya hiyerarşisi

```
/                     yalnız giriş noktaları
├─ README.md          kurulum, yayın, nereye bakılır
├─ CLAUDE.md          bu dosya (kalıcı kurallar)
├─ DURUM.md           şu an: yayında olan, açık kararlar, bilinen engeller
├─ yayinla.sh         Cloudflare derleme komutu (site/ kümesi)      KÖKTE KALMALI
├─ wrangler.jsonc     Cloudflare yayın ayarı                         KÖKTE KALMALI
├─ requirements.txt   numpy, scipy, pillow
├─ .github/workflows/ veri.yml (atlas verisini yeniden üretir), uygulama.yml (tarayıcı testi)
├─ uygulama/          PWA: index.html, app.js, style.css, sw.js, manifest, icons/, test/, README.md
├─ data/              uygulamanın okuduğu veri; yalnız üreticiler yazar        YERİ SABİT
├─ girdi/             sahibin girdileri: dunyam.json, dunyam.currents.json, dunyam_heightmap.png,
│                     kabartma_kaynak.jpg, dunyam_ana_16k.png, bozkir_hedef.json, tektonik/ (son paket: PAKET.md,
│                     levha_kimlik_tuval.png, levhalar.json, sinirlar.json, tarih.json, gecmis/, bloklar/)
├─ uretim/            üreticiler, katman başına bir klasör
│  ├─ ortak/          yollar.py (TEK yol tablosu), ince.py (yaşam katmanlarının ince ızgarası), yasam.py, sade.py
│  ├─ iklim/          uret.py, doku.py, ayrinti.py, kabartma_kaydet.py, mevsim_olc.py, tara*.py, motor/
│  ├─ tektonik/ buzul/ su/ kaya/ bitki/ toprak/ tarim/ hayvan/ maden/ tehlike/ ulasim/
│  ├─ arazi/          seçilen yerlerin ayrıntılı arazisi: Gaea paketi (paket.py), Blender sahnesi (blender/), 360° manzara (panorama.py → data/panorama)
│  ├─ gok/            üç ayın yeri (Node; girdi `aylar.json`, `dunyam-aylar` reposundan)
│  └─ gorunum/        görünüm türleri (uygulamada), yer şekli ve toprak kalınlığı (onun girdileri)
├─ gercek/            Gerçek Dünya atlası: index.html, app.js, gercek.css, bak*.js (Buradan bak), uret/, veri/ (372 MB döşeme), kiyas/, README.md
└─ belge/
   ├─ arastirma/      araştırma belgeleri: GORUNUM, KATMAN_TASARIMI, TARIM_ETKENLER, TARIM_GERCEK_EKSIKLER, IKLIM_DENEYLERI, MADEN, SU_TASARIMI, TEHLIKE, ULASIM
   └─ gecmis/         GUNLUK.md: arşiv (eski DURUM, geçersiz hikâye, eski modeller); güncel değildir
```

**Hiyerarşi kuralları** (bu düzen 9 Aralık'ta sahibinin isteğiyle kuruldu: "repoyu düzenlemek, daha okunabilir hâle
getirmek"; bozma):

1. **Kökte yalnız giriş noktaları** durur. Yeni betik, belge ya da görsel köke konmaz.
2. **Her katman `uretim/<katman>/` altında ve aynı iç düzende:** kod (`.py`), `README.md` (yöntem, kararlar, sayılar,
   yeniden üretme komutu), `gorsel/` (belgede atıf alan güncel görseller), ara ürünler (`levhalar.json`,
   `kaya_veri.npz` gibi başka üreticinin okuduğu, izlenen dosyalar) ve önbellekler (`_` ile başlar, izlenmez,
   `.gitignore`). Yeni katman yeni klasör demektir; `uretim/ortak/yollar.py`'deki `KATMANLAR`'a eklenir.
3. **Yollar yalnız `uretim/ortak/yollar.py`'den.** Betiğe başka katmanın klasör adı yazılmaz (`_Y.U("su")`,
   `_Y.GIRDI`, `_Y.DATA`). Kendi klasöründeki dosya `BURASI` ile açılır. Bir klasör taşınırsa yalnız `yollar.py` değişir.
   Taşımadan sonra bütün zincir koşulup `data/` çıktısının değişmediği bayt bayt doğrulanır: dosya bulunamayınca
   SESSİZCE yedek yola düşen kod var (`doku.py` 16k harita ve kabartma görseli yoksa yalnız tuvalle çalışır; 9 Aralık
   taşımasında tam bu oldu ve yalnız karşılaştırma yakaladı).
4. **`data/` yalnız üreticilerin çıktısıdır**, elle düzenlenmez. Uygulama adresleri `data/...` olduğu için yeri sabittir.
5. **`girdi/` sahibindir.** Oradaki dosyaları (arazi, hikâye, dünya parametreleri) yalnız sahibinin isteğiyle değiştir;
   `dunyam.json`'daki `_` ile başlayan alanlar karar günlüğüdür, ayarla birlikte güncellenir.
6. **Görsel ancak bir belge ona atıf yapıyorsa repoya girer** ve atıf yapan belgenin katmanında `gorsel/` altında
   durur. Seçenek karşılaştırmaları ve deneme görselleri oturumun karalama alanında kalır; karar verilince repoya
   girmez. Sahibine seçenek sunarken görselle sor (aşağıda), ama görseli commit etme.
7. **Belgenin yeri içeriğine göre:** katmanın yöntemi o katmanın `README.md`'si; birden çok katmana dokunan araştırma
   `belge/arastirma/`; biten ve geçersizleşen her şey `belge/gecmis/GUNLUK.md` (silme, taşı). Kök belgeler kısa kalır.
8. **Dosya adları Türkçe, ASCII** (`kaya_taslak.py`, `toprak_kalinlik.png`); belgeler BÜYÜK harfle (`README.md`,
   `GUNLUK.md`). Deneme betiği repoya girmez; girerse `uretim/<katman>/` altında, belgesinde ne işe yaradığı yazılı.

## 3. Üretim zinciri

Zincir bağımlılık sırasıyla (her satır öncekilerin çıktısını okur):

```
girdi/ ──► tektonik (levhalar, ozet, harita, uygulama, derinlik) ─────────────────┐
girdi/ ──► iklim (uret.py: atlas.json + dokular; ayrinti.py) ─────────────────────┤
           buzul (iklim_kos: bugün ve buzul çağı iklimi; kita_buzu; izler) ───────┤
           su (akim, uret_su, rejim, delta, ince_ag → data/su.json) ──────────────┤
           kaya (kaya_taslak: tektonik + Köppen + buzul + su) ────────────────────┤
           bitki (kayayı da okur) → toprak (bitki + kaya + su + tektonik) → tarım (tarim.py, sonra sistem.py), hayvan
           hayvan/tur.py (Dünyam'ın kendi türleri; girdisi uretim/hayvan/tur/, tür reposundan tur_al.py, deniz_al.py ve gol_al.py ile; iklim, bitki ya da arazi değişince eskir, uygulama bunu yazar: iz.py)
           gorunum (yer şekli; toprak kalınlığı kayayı okur; görünüm türleri hepsinden sonra: gorunum.py)
           maden (kaya + iklim + buzul + su; başka katman okumaz)
           tehlike (tektonik + kaya + su + iklim; kurallar gerçek Dünya'da ayarlı: uretim/tehlike/ayar.json; yatak.py yalnız su + iklim)
           ulasim (kaya ızgarası + görünüm + su + iklim + kar + deniz sıcaklığı; ayar: uretim/ulasim/ayar.json)
           gercek/uret/ulasim.py (Gerçek Dünya'nın ulaşımı; uretim/ulasim/kural.py ve ayar.json'ı kullanır, onlar değişince yeniden koşulur)
           arazi (elle: Gaea ve Blender adımı var; paket, renk, cevre, blender/, panorama; arazi, bitki ya da su değişince manzara eskir, kendiliğinden yenilenmez)
           gok (uret.js; başka katman okumaz, kaynağı dunyam-aylar reposu)
           ortak/sade.py (uzak ölçeğin genel haritaları; sınıflı haritalardan biri değişince en son)
```

| değişen | yeniden koşulacak | süre (4 çekirdek) |
|---|---|---|
| `girdi/dunyam.json`, akıntılar, `uretim/iklim/` | `uretim/iklim/uret.py` (GitHub'da veri.yml kendisi koşar), sonra buzul `iklim_kos.py --res 0.25 --cikti uretim/buzul/_iklim_bugun025.npz`, su zinciri, kaya, bitki, toprak, tarım, hayvan, maden, tehlike, ulaşım | uret ~12 dk, iklim_kos ~16 dk, tarım ~18 dk; hepsi ~1 saat |
| arazi | yukarıdakilerin hepsi + `ayrinti.py`, tektonik `derinlik.py`, kabartma (`uretim/iklim/README.md`) | |
| tektonik hikâye ya da levha modeli | tektonik zinciri, kaya, toprak, tarım, hayvan | |
| kaya kuralları | kaya, bitki, toprak, tarım, hayvan, maden, `gorunum/toprak_kalinlik_dunyam.py`, `gorunum/gorunum.py`, tehlike, ulaşım, `ortak/sade.py` | ~25 dk |
| uygulama kodu | yalnız test | |

Ayrıntılı komutlar katman README'lerinde (`uretim/su/README.md` su zincirinin sırası, `uretim/buzul/README.md` buzul).
**veri.yml yalnız atlası üretir**; iklim değişince aşağı katmanlar elle koşulup commit edilmezse uygulamada eski iklimin
bitki, toprak ve tarımı kalır. **Dünyam'ın kendi hayvanlarının yeri bu zincirde hesaplanmaz:** hesap sahibin
`goc-ve-evrim-simulasyonu` reposunda; atlas değişince orada koşulur, `tur_al.py`, `deniz_al.py`, `gol_al.py` ile alınır. Burada
hesaplanan yalnız göl türlerinin bugünkü yeri (`gol.py`) ve avcı balinanın avlanma payı (`deniz.py`) (`uretim/hayvan/README.md`). Uzun koşuları arka plana al, o sırada bağımsız işi yap; çıktı dosyaya yönlendirilince
tamponlanır, koşu bitene kadar boş görünebilir.

## 4. Sahibinin kalıcı istekleri

### Mimari
- **Hiçbir şey Dünya'ya özel sabitlenmez.** Gezegen özellikleri `girdi/dunyam.json`'da; motora "Dünya'da şöyledir" diye
  sayı gömmek yasak. Dünya, motorun birinci test dünyasıdır.
- **Okyanus akıntıları elle tanımlanır** (`girdi/dunyam.currents.json`): yerleşim sahibinin kurgusal kararı, eksiklik değil.
- **Repo tek başına yetmeli** ("sadece github reposundaki dosyaları kullanarak…"): numpy, scipy, pillow yeter;
  GitHub Actions veriyi kendisi üretebilir. Gerçek Dünya üreticileri ek kütüphane ister (`gercek/README.md`), Dünyam
  zinciri istemez.
- **Bölgeye özel kural YOK** (30 Kasım): "bir şey oluyorsa dünyanın genelinde bir kural olmalı. Yoksa istediğim şeyi
  istediğim yere koymayı ben de biliyorum." Bir poligonda parametre değiştirmek ya da araziye elle sırt eklemek ölçüt
  değildir; iklim, kaya, toprak yalnız gezegen çapında kurallarla değişir. Kurallar mümkünse gerçek Dünya'da ayarlanır
  (`gercek/`): gevşek örtü, yer şekli, toprak kalınlığı, ekin modeli, yangın, sulak alan böyle ayarlandı.
- **Hikâye ve kurgu sahibinindir.** Hikâyede yeri olmayan bir şey varsayımla doldurulursa belgede VARSAYIM diye yazılır
  ve sahibine söylenir (örnek: `uretim/kaya/README.md`, Derin Göl Yarığı).

### Çalışma biçimi
- **Ölçüt neyse o.** "Yağış oranı ile benim sorunum, sıcaklıkla değil ki": şikâyet hangi eksendeyse orada çalış, başka
  eksende kazanç sunma.
- **Kurgu fizikten önce gelir, istendiğinde.** Bir şey motorun kurallarıyla imkânsızsa "imkânsız" deyip durma; kuralı
  değiştirmeyi ve bedelini sun.
- **Görselle sor, tabloyla değil.** Seçenekleri haritalarla (PNG) yan yana sun. Bir kez tablodaki kazanç haritada
  görünmedi (atlas paletinde Af/Am/Aw aynı turkuazın üç tonuydu) ve karar yanlış ölçütle verildi.
- **Kullanıcıya gösterilen her oran alan ağırlıklıdır** (cos enlem; §6).
- **İklim parametresi sahibinin kararı olmadan değişmez.** Bugünkü ayarın gerekçeleri `girdi/dunyam.json` notlarında
  (`uretim/iklim/README.md`).
- **Yanıt üslubu:** doğrudan, tarafsız, kanıtla; bilmediğini "bilmiyorum" de; övgü ve dolgu yok.

## 5. Dal, birleştirme, yayın

- **`main`'e push = telefona yayın** (Cloudflare her push'ta `sh yayinla.sh` + `npx wrangler deploy`). `main`'e YALNIZ
  sahibi "main'e al / birleştir" deyince girilir. İş önce bir dalda yapılır; her dalın Cloudflare önizleme adresi olur
  (`<dal>-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`), sahibi telefonda bakar.
- Birleştirmeden önce: `sh yayinla.sh && node uygulama/test/uygulama_test.js site` yeşil (146 denetim; zamanlamaya bağlı
  biri arada bir düşer, tekrarında geçerse sorun değil, bunu söyle).
- Bulut oturumu GitHub'da dal SİLEMEZ (403); birleşmiş dalları sahibi GitHub → Branches'tan siler.
- `sw.js` `AD` sürümü yalnız önbelleğe alınan dosya listesi değişince artırılır.
- Commit mesajı Türkçe, ne değişti ve neden; sahibin isteği tırnakla.

## 6. Tuzaklar

- **Sınıf payları hücre sayısı değildir.** Eşdikdörtgen ızgarada hücre alanı cos(enlem) ile küçülür; hücre saymak yüksek
  enlemleri şişirir (Beck'in gözleminde E sınıfı hücre sayarak %30, alan ağırlıklı %11,6). Bir kez atlanmış, atlas kara
  yağışını 1375 yerine 1492 mm göstermişti.
- **Eğim ve engellenme çözünürlüğe duyarlı.** Eşikleri koşacağın çözünürlükte seç; ince ızgara katmanları eğimi kaba
  ızgarada hesaplayıp büyütür (`uretim/iklim/README.md`).
- **`atlas.json`'un `uretim` zaman damgası her koşuda değişir**; "değişti mi" sorusu `surum` (içerik özeti) ile
  cevaplanır.
- **Sessiz yedek yollar.** Girdi bulunamayınca hata vermeyip daha kaba yoldan devam eden kod var (16k harita, kabartma
  görseli, editör görseli). Taşıma ya da yeniden adlandırmadan sonra çıktıyı tabanla karşılaştır.
- **Palet:** `uygulama/app.js` `KPAL` Beck vd.'nin yayımladığı Köppen paletidir (2 Aralık, sahibi: "bizim renkleri bunun
  ile aynı yap"); `uret.py` `LEG` ile aynı olmalı. `KREF` Türkiye'de olan sınıflarda önce Türkiye örneği verir.
- **Kurulu PWA kurulduğu adrese bağlıdır**; sabit adres Cloudflare. Üretim dalı Cloudflare panelinde seçilir
  (Settings → Build → Branch control); telefona gelmeyen değişiklikte önce Cloudflare → Deployments'a bak. Önünde
  Cloudflare Access var; manifest bağlantısındaki `crossorigin="use-credentials"` bu yüzden (`uygulama/README.md`).
- **Bulutta uygulama performansı yanıltır**: Playwright'ın Chromium'u GPU'yu yazılımla taklit eder. JS maliyeti için CPU'yu
  4 kat yavaşlat ve CDP profilini oku; çizim maliyetini telefonda gözle doğrula. Çevrimdışı taklidi yeniden başlayan
  service worker'a uygulanmaz; testte sunucu da kapatılır.
- **Dünya doğrulaması**: eski masaüstü düzeneği erişilemez. Motor değişikliği iç tutarlılık kontrolleri (12 madde),
  uygulama testi ve gerçek Dünya karşılaştırmalarıyla (`gercek/`, `belge/arastirma/`) sınanır; motorun fiziğine dokunan
  değişiklikte bunu sahibine söyle.

## 7. Dünyanın kimliği

30 Kasım'dan beri gezegen Dünya değerleriyle koşar (`_dunya_deneyi`): gün 23,934 saat, eğiklik 23,44°, yıl 365,25 gün,
deniz seviyesi sıcaklığı girdisi 13 °C. Kara payı %6,3 (alan), kara kuşağı 65°K-2°G, en yüksek nokta 6.066 m (tuvalde;
`girdi/dunyam.json` `max_elev_m`; sahibin Merak haritası, yükseklik eğrisi doğrusal, kıta bilerek Dünya'dan yüksek). Akıntılar iki jirli (7 Aralık;
`_akintilar`). Arazinin kaynağı sahibin Merak ana haritası (`girdi/dunyam_ana_16k.png`, 16000 × 7719, 16 bit); tuvale
kaydı `girdi/tektonik/kayit.json`. Tektonik tarih, dönemler, olaylar ve yer adları `girdi/tektonik/tarih.json` (18 Aralık son paket, `PAKET.md`;
`yer_adlari`, olay metnindeki parça numaraları `hikaye_numaralari`). Eski `HIKAYE.md` silindi (enlemleri ~5° kaymıştı).

**Bozkır = Tuzak Çanağı** (`girdi/bozkir_hedef.json`, sahibin poligonu). Ölçüt (30 Kasım): "tamamen bozkır olmasına
gerek yok, bozkır kültürü ağırlıklı olsun yeter": Köppen BSk payı değil, poligonda bitki katmanında "Bozkır (serin otlak)"
ve hayvan katmanında "Bozkır sürüleri" payı. 8 Aralık'ta bozkır biyomu %44, bozkır sürüleri %37; sahibi: "çanağın yeteri
kadarı şu an bozkır bitki örtüsünde gösteriyor zaten". İstek karşılandı; iklim değişikliğinde bu iki pay ölçülüp söylenir.

12-30°K kuşağı çöl (7 Aralık, sahibi: "çizgilerin arası bozkır değil de çöl olsaydı"): muson 0,4, kış fırtınası kapalı
(`_col_kusagi`); kuşakta çöl %45.
