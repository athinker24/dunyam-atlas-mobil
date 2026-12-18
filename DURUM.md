# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 18 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; 17 Aralık'a kadarki ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv; §1 8 Aralık'a kadar, §6 9-17 Aralık).

## Yayında: `maden-gri` (18 Aralık main'e alındı, sahibi: "Maine al"; `main` üstüne)

Sahibi: "maden katmanında belli birşey olmayan yerler şuan beyaz, çok göz alıyor. Koyu gri veya … gri yapmayı dene"; dört
seçenekten görselle "B: Açık gri", sonra "Bir ton daha karart". Boş zemin (232, 228, 219) → (128, 128, 126); `maden.png` ve `maden_genel.png`'de yalnız
palet değişti (piksel dizinleri aynı), `maden.json`'da yalnız `bos.renk`. Lejant süzgecinde ve Yataklar / Damarlar
görünümünde de zemin bu renk.

## Yayında: `karar-18-aralik` (18 Aralık main'e alındı, sahibi: "Al Maine"; `main` üstüne)

Sahibi: "İki kararı da sor"; görselle seçti.
- **Hayvan tür zenginliği:** "B: Dünya'ya ayarlı". Eşikler 0,30 / 0,77 / 0,82 / 0,92 (`uretim/hayvan/hayvan.py`). Dünyam'da
  çok düşük %58,6, düşük %35,7, orta %3,1, yüksek %0,6, çok yüksek %0,1 (önce yüksek ve çok yüksek %18,6). Gerçek Dünya
  atlasında modelin `zm` döşemeleri yeniden sınıflandı, gözlem 0,2 adımla kaldı; sınıf uyumu %51,1 → %63,9. Hayvan ve genel
  haritalar yeniden üretildi; topluluklar değişmedi. Test 70/70.
- **Derin Göl Yarığı:** "Bugünkü yer kalsın"; **Mavi Dağlar kireçtaşı:** "Kireçtaşı kalsın". Kod değişmedi, varsayım notları
  karar olarak yazıldı (`uretim/kaya/README.md`).

## Yayında: `tektonik-son` (18 Aralık main'e alındı, sahibi: "Maine al"; `main` (maden-arastirma) üstüne)

Belgeler 18 Aralık'ta güncellendi (`belge-18-aralik`, main'e alındı, sahibi: "Maine al").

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
  `tektonik-son`; bulut oturumu silemez, 403).
- **Birleşmemiş dallar** (silinirse işleri gider): `relief-16k` (birleştirilmesi önerilmiyor), `gercek-kaya`, `gercek-yasam`,
  `gercek-dunya`, `bulut-kapali`, `bulut-kapali-k8`, `hayvanlar`. Silmek: GitHub → Branches.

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
