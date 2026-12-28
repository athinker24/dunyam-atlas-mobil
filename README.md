# Dünyam Atlası

Kurgusal bir gezegenin (Dünyam) telefona kurulan atlası ve onu üreten hesap zinciri: iklim (12 aylık sıcaklık ve yağış,
Köppen), levha tektoniği, buzul geçmişi, göl ve nehirler, kaya, bitki örtüsü, toprak, tarım, hayvanlar (dünyanın kendi kara, deniz ve göl türleri), insan, maden
yatakları, doğal tehlikeler, ulaşım, üç aylı gökyüzü. Yanında aynı arayüzle gerçek veriden bir Gerçek Dünya atlası; orada bir noktadan uydu
görüntülü 3B arazi, gök ve fotoğraflarla çevreye bakılabilir ("Buradan bak").

## Nereye bakılır

| klasör | ne | belge |
|---|---|---|
| `uygulama/` | telefona kurulan uygulama (PWA) | `uygulama/README.md` |
| `data/` | uygulamanın okuduğu veri; yalnız üreticiler yazar | |
| `girdi/` | sahibin girdileri: dünya parametreleri, akıntılar, arazi, tektonik paket | `girdi/tektonik/PAKET.md`, `tarih.json` |
| `uretim/<katman>/` | üreticiler: `iklim`, `tektonik`, `buzul`, `su`, `kaya`, `bitki`, `toprak`, `tarim`, `hayvan`, `insan`, `maden`, `tehlike`, `ulasim`, `gok`, `gorunum`, `ortak` | her klasörün `README.md`'si |
| `gercek/` | Gerçek Dünya atlası | `gercek/README.md` |
| `belge/` | araştırma belgeleri ve geçmiş arşivi | |

Çalışma kuralları ve dosya düzeni `CLAUDE.md`'de, şu anki durum `DURUM.md`'de.

## Telefona kurmak

Cloudflare bu repoyu okur ve her push'ta yayınlar: derleme komutu `sh yayinla.sh` uygulamayı, `data/`'yı ve Gerçek Dünya
atlasını `site/`'ye kopyalar, `npx wrangler deploy` onu yayınlar (`wrangler.jsonc`). Üreticiler, girdiler ve belgeler
yayına girmez. Önünde Cloudflare Access durur; site yalnız sahibin e-postasına gelen kodla açılır.

1. Yayın adresini telefonda aç, e-postana gelen kodla gir.
2. Tarayıcı menüsünden **Ana ekrana ekle**.
3. Sonrası kendiliğinden: uygulama her açılışta yeni sürümü alır, internet yoksa önbellekten çalışır. Ayarlar →
   "Güncellemeleri denetle" bunu hemen yaptırır.

Yayınlanan dal Cloudflare panelinde seçilir (Settings → Build → Branch control). Diğer dalların ayrı önizleme adresi olur
(`<dal>-dunyam-atlas-mobil.<alt alan>.workers.dev`; `wrangler.jsonc`'de `"previews": {}` gerekir).

## İklimi değiştirmek

Telefondan GitHub'da `girdi/dunyam.json`'daki bir sayıyı değiştirip commit'lemek yeter: `.github/workflows/veri.yml`
atlas verisini yeniden üretir, uygulamayı tarayıcıda test eder ve geçerse commit eder. Aşağı katmanlar (su, kaya, bitki,
toprak, tarım, hayvan, maden, tehlike, ulaşım) elle yeniden koşulur (`CLAUDE.md`, "Üretim zinciri"). Dünyam'ın kendi
hayvanlarının yeri bu repoda hesaplanmaz (`uretim/hayvan/README.md`). Ayrıntı `uretim/iklim/README.md`.

```bash
pip install -r requirements.txt
python uretim/iklim/uret.py --res 1.0 --ozet     # kaba deneme, ~1 dk
python uretim/iklim/uret.py --ozet               # gerçek çözünürlük, ~12-16 dk
```
