# Ortak: yollar, yaşam katmanlarının ince ızgarası, harita sadeleştirme

| dosya | ne |
|---|---|
| `yollar.py` | repo'nun TEK yol tablosu (`KOK`, `DATA`, `GIRDI`, `URETIM`, `GERCEK`, `U(katman, ...)`, `ekle(...)`). Bütün üreticiler klasör yollarını buradan alır |
| `ince.py` | bitki, toprak, tarım ve hayvanın ortak ince ızgarası (~0,033°, harita dokusuyla piksel piksel aynı): ince yükseklik, araziye indirilmiş sıcaklık, ince yağış ve piksel başına su dengesi, nehir çizgileri, `yumusak_argmax` |
| `sade.py` | harita sadeleştirme (9 Aralık): üreticilerin sınıf renklerini sakinleştiren `sakin()` ve zincirin son adımı olarak uzak ölçeğin genel (aile) haritaları (`data/*_genel.png`, `data/sade.json`) |
| `yasam.py` | kaldırılan Yaşanabilirlik katmanının (2 Aralık) tarım ve hayvanın hâlâ kullandığı fonksiyonları: `nehir_sinifi`, `su_agirligi` (nehirle sulama ağırlığı), `ss` |

## yollar.py nasıl kullanılır

Her üreticinin başında (bulunduğu klasörden `../ortak`):

```python
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y
KOK = _Y.KOK                                  # repo kökü
np.load(os.path.join(_Y.U("su"), "_akim.npz"))   # başka katmanın dosyası
_Y.ekle("iklim", "su")                        # uretim/iklim ve uretim/su modülleri içe aktarılabilir
```

Kurallar: klasör adı (`"su"`, `"girdi"` ...) betiğin içine yazılmaz, `_Y` üzerinden alınır; betik yalnız kendi klasöründeki
dosyaları `BURASI` ile açar. Bir klasör taşınırsa yalnız `yollar.py` değişir. Gerçek Dünya üreticileri (`gercek/uret/`)
Dünyam kodunu da aynı yoldan okur (`../../uretim/ortak`).

## İnce ızgara (2 Aralık; ince yağış ve su dengesi 8 Aralık)

Yaşam katmanları önce su modelinin ~0,088° ızgarasında hesaplanıp büyütülüyordu; dağ, vadi ve nehir koridorları ~10 km'lik
basamaklarla çiziliyordu. `ince.py`: ızgara `data/atlas.json`'daki doku ızgarası (kara kutusuna kırpılmış); yükseklik
`doku._ince_metre`; sıcaklık deniz seviyesine indirilip ince yükseklikle kaldırılır (`doku._ince_iklim` ile aynı); yağış
`doku._yagis_carpan` ile hücre içinde yeniden dağıtılır (rüzgâr `uretim/buzul/_iklim_bugun025.npz` U, V); su dengesi (PE,
AET, nem oranı, kalıcı kar) her pikselde (`su_dengesi`, `uretim/su/akim.py` ile aynı kova). Komşuluk ölçen maskeler (eğim,
alüvyon, kapalı havza, volkan) kaba ızgarada sahibin onayladığı eşiklerle hesaplanıp büyütülür: eğim çözünürlüğe duyarlı
(`uretim/iklim/README.md`, "Çözünürlük tuzağı"). Hücre sayısıyla tanımlı uzaklıklar F = kaba/ince adım oranıyla çarpılır.

## Sadeleştirme (9 Aralık)

Sahibi telefondaki Kaya, Görünüm, Tarım ve Toprak görüntüleri için: "Çok karmaşık ve mide bulandırıcı gözüküyorlar".
Görselle sunulan üç seçenekten (A şimdiki, B sakin renk, C aileler + sakin + genelleştirilmiş) seçtiği: "C uzakta, ayrıntı
yakında". İki parça:

1. **Sakin renk.** Bitki (biyom, örtü yapısı), toprak, kaya (grup ve yüzey çökel türü), tarım (ekin), hayvan (topluluk,
   zenginlik) ve görünüm renkleri `sakin()`'den geçer: doygunluk × 0,55, beyaza doğru %12 açma. Görünümde sakinleştirme
   CIELAB ayrıştırmasından önce yapılır, türler yine birbirinden ~10 ΔE uzak kalır. Köppen paleti (Beck vd., sahibinin
   kararı) ve iklim rampaları dokunulmadı; tarımın verimlilik rampası da (sürekli ölçek, karmaşa şikâyetinin konusu değil).
2. **Genel haritalar.** `python uretim/ortak/sade.py` (zincirin son adımı, ~1,5 dk): her sınıflı harita için sınıflar az
   sayıda aileye toplanır (görünüm 70 tür → 13, kaya 16 grup → 6, toprak 21 → 8, biyom 17 → 9, hayvan topluluğu 11 → 7,
   ekin 22 → 6 grup + ekilmez + buz; örtü yapısı ve zenginlik yalnız yumuşatılır), sınırlar Gauss σ = 3,5 ince piksel
   (~13 km) ile yumuşatılır, 250 pikselden (~3.400 km²) küçük parçalar komşuya katılır. Aile tabloları `sade.py`'nin
   başında; yeni bir görünüm türü ailesiz kalırsa betik durur.

Uygulama (`uygulama/app.js`, `katKaynak`): ölçek kıtaya sığdırılmış ölçeğin 2,5 katından küçükken genel harita, aile
lejantı ve şeridi; yakınlaşınca ayrıntılı harita. Balon ve kart her zaman ayrıntılı sınıfı okur (`katAyrinti`, veri
görselleri). Genel harita ilk gerektiğinde yüklenir.
