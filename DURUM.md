# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 9 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; 8 Aralık'a kadarki ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv).

## Yayında (main)

- **Repo düzeni** (9 Aralık, `repo-duzen` dalı, 9 Aralık main'e birleşti (sahibi: "Maine al"); sahibi: "klasör yapısını düzeltmek için bir plan kur… her şeyi kategorilere
  ayır… gereksizleri sil… Claude.md yi baştan yaz"): kök yalnız giriş noktaları; `uygulama/`, `girdi/`, `uretim/<katman>/`,
  `belge/`; tek yol tablosu `uretim/ortak/yollar.py`. Doğrulama: bütün zincir yeni yerlerinden koşuldu; tektonik, iklim
  (`surum` 0f8529e1d0), arazi ayrıntısı, buzul izleri, yer şekli main'le bayt bayt aynı; su ve aşağısı taşımadan önceki kodla
  aynı girdilerde bayt bayt aynı (main'deki su verisi bugünkü önbellekle yeniden üretilemiyor, aşağıda). Taşımanın iki yol
  hatası (16k harita ve kabartma görseli bulunamayınca sessiz yedek yol; toprak kalınlığının kaya özeti) bu karşılaştırmayla
  bulundu ve düzeltildi.
  Silinenler: `deney/` (40 görsel, eski tarama çıktıları, arazi ayrıntısı prototipleri), `gece_resim/`, `GECE.md`,
  `YASAM.md` (arşive), `_senkron_kontrol.py`, `baslat.bat`, `tunel.bat`, kararı verilmiş seçenek görselleri.
- **Gerçek Dünya atlası main'de** (9 Aralık, sahibi: "Birleştir"): ayarlarda bağlantı; `gercek/veri` 372 MB.
- **Kaya tutarlılık turu** (8 Aralık, sahibi: "hepsini yap"): toprak ve bitki kayayı okur (rendzik Leptosol, Vertisol,
  Arenosol, Solonchak, serpantin çalılığı), karadaki volkan kuşağında andezit, platform örtüsü (kristalin %33 → %28),
  Doğu Hendeği yayı kesintisiz (`uretim/kaya/README.md`, `uretim/toprak/README.md`, `uretim/tektonik/README.md`).
- Katmanlar: Sıcaklık, Yağış, Köppen, Kar, Dolaşım, Yeryüzü (Yükseklik, Levhalar, Kaya), Bitki, Toprak, Tarım, Hayvanlar,
  su kaplaması. İklim: muson 0,4, kış fırtınası kapalı, çözünürlük 0,25° (8 Aralık; `_col_kusagi`).

## Sahibinin kararını bekleyen

- **Su ağı bugünkü iklimle yeniden üretilmeli mi?** Main'deki `data/su.json` 7 Aralık'taki "Fırtına kapalı: su ağı (ara adım)"
  koşusundan; diskteki bugünkü iklim önbelleğiyle (`uretim/buzul/_iklim_bugun025.npz`, 8 Aralık) su zinciri 1.954 yerine
  1.735 kol, 55 yerine 56 göl, 154 yerine 134 delta veriyor ve kaya, bitki, toprak, tarım, hayvan da buna göre değişir.
  Hangisinin son iklimle tutarlı olduğu ayrıca bakılmadı; yeniden üretmek görsel karşılaştırmayla sahibine sorulmalı.

- **Kaya hikâyesindeki varsayımlar** (`uretim/kaya/README.md` → "Hikâyede eksik ya da çelişen yerler"): Kaynak dikişi
  hikâyede iki farklı yerde (taslak 30 MYÖ satırını ve etiketli haritayı esas aldı); Derin Göl Yarığı en derin gölün
  üstüne varsayımla kondu; Kaçış Bloğu haritada yok (kaya türü değiştirmez); Mavi Dağlar kireçtaşının hikâyede
  dayanağı yok.
- **Hayvan tür zenginliği sınıf eşikleri** (`uretim/hayvan/README.md`): gerçek Dünya'ya göre ayarlanırsa (0,30 / 0,77 /
  0,82 / 0,92) sınıf uyumu %51 → %65, ama Dünyam'da yüksek ve çok yüksek %19 → %1.
- **Birleşmiş eski dallar** GitHub'da duruyor (44 tane; bulut oturumu silemez, 403). Silmek: GitHub → Branches.

## Telefonda bakılacak

- Paletli katmanlar ve Köppen yakında sınıf seçimiyle çiziliyor (`katSec`, `sinifSec`); yazılımsal GPU'da ana çizim
  ~83 → ~117-150 ms ölçüldü, telefon GPU'sunda gözle bakılmadı.
- Gerçek Dünya atlası main'den ilk kez yayında; ayarlar → "Gerçek Dünya atlası".

## Bilinen engeller

- Dal silme ve GitHub API ile yazma bu oturumdan kapalı (403).
- Arazi değişikliği için tuvali `.glb`'den üreten ve akıntıları kıyıdan türeten araçlar repoda yok
  (`uretim/iklim/README.md` → "Arazi değişince").
- Gerçek Dünya üreticileri ham veri ister (`gercek/_ham/`, ~380 MB, `gercek/uret/indir.sh`); bulut oturumunda bir kez
  indirildi, oturum kapanınca gider.
