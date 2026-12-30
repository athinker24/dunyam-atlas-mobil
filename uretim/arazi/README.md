# Ayrıntılı arazi (Gaea ve Blender)

Sahibi (28 Aralık): "Dünyam için de gaea(veya benzeri)+blender ile belli başlı yerlere arazi oluşturup bu tarz görüntü oluşturma yapmayı düşünüyorum
[...] En başta birkaç belli başlı yere. Sonra zaman oldukça." İlk yer 30 Aralık'ta dört aday arasından seçildi: **Kaynak Sırası'nın çanağa bakan yamacı**
(ötekiler: Mor Sıradağları'nda göllü vadi, bozkır kanyonu, ada yayının büyük volkanı).

İş bölümü: `paket.py` atlastan o karenin dosyalarını çıkarır; sahibi Gaea'da ayrıntıyı ekler; sonuç uygulamada 3B gösterilecek (daha yapılmadı).
Atlasta bir piksel yaklaşık 3,15 km: büyük biçim, bitki ve nehir atlastan, aradaki sırt ve vadiler Gaea'dan gelir ve **üretilmiş** sayılır.

```
python3 uretim/arazi/paket.py kaynak_sirasi     # yerler.json'daki yer; çıktı uretim/arazi/<yer>/
```

## Paketteki dosyalar

Hepsi 1024 × 1024, kuzey yukarıda, 50 × 50 km (piksel 49 m). 1024 seçildi, çünkü Gaea'nın ücretsiz sürümü en çok 1K üretir
([sürümler](https://quadspinner.com/Compare)).

| dosya | ne |
|---|---|
| `yukseklik.png` | 16 bit yükseklik; siyah 800 m, beyaz 3.400 m |
| `nehir.png`, `nehir_basi.png` | nehrin yolu; kareye girdiği nokta |
| `orman.png`, `otlak.png`, `tundra.png`, `yari_col.png`, `kar.png` | bitki maskeleri (beyaz: var) |
| `renk.png` | atlasın o karedeki rengi, yalnız başvuru için |
| `kenar.png` | içeride beyaz, son 4 km'de siyaha iner |
| `konum.json` | merkez, ölçek, yükseklik aralığı, bitki payları |

## Gaea'da ilk kurulum

1. **Terrain Definition:** Scale 50.000 m, Height 2.600 m. (800 m'lik taban Gaea'ya yazılmaz; `konum.json`'da durur, uygulamada eklenir.)
2. **File** düğümü: `yukseklik.png`, Scale **Raw**, High Quality Scaling açık. Normalized seçilirse yükseklikler kayar.
3. **Erosion2:** önce büyük Erosion Scale ile bir düğüm, ardından daha küçüğüyle ikinci bir düğüm (Gaea'nın belgesi bu sırayı öneriyor). Downcutting'i düşük
   tutup yavaş artır: dağın ve ovanın yeri değişmemeli.
4. **Rivers** (isteğe bağlı): Headwaters girişine `nehir_basi.png`. Çıkan nehir `nehir.png`'deki yola yakın olmalı.
5. **Combine:** ilk giriş aşınmış arazi, ikinci giriş `File`'dan gelen ham arazi, Mask `kenar.png`. Kenarlar atlasla aynı kalır, çevreyle dikiş yeri olmaz.
6. Combine'ı **F3** ile dışa aktarıma işaretle: 1024, 32 bit EXR ya da 16 bit PNG. Erosion2'nin aşınma, akış ve birikinti (Wear, Flow, Deposits) çıktıları da kayalık ve
   toprak rengini ayırmaya yarar.

Düğüm adları [Gaea 2 belgesinden](https://docs.quadspinner.com/). Bu adımlar burada Gaea'da denenmedi. **Ücretsiz sürümün dosya içe aktarmaya izin verip vermediği
belgede bulunamadı**; ilk denenecek şey 2. adım.

Yükseklik Gaea'da yeniden ölçeklenmemeli (çıkışa Autolevel, Normalize eklenmez), yoksa metreye geri çevrilemez.
