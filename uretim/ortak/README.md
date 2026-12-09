# Ortak: yollar, yaşam katmanlarının ince ızgarası, harita sadeleştirme

| dosya | ne |
|---|---|
| `yollar.py` | repo'nun TEK yol tablosu (`KOK`, `DATA`, `GIRDI`, `URETIM`, `GERCEK`, `U(katman, ...)`, `ekle(...)`). Bütün üreticiler klasör yollarını buradan alır |
| `ince.py` | bitki, toprak, tarım ve hayvanın ortak ince ızgarası (~0,033°, harita dokusuyla piksel piksel aynı): ince yükseklik, araziye indirilmiş sıcaklık, ince yağış ve piksel başına su dengesi, nehir çizgileri, `yumusak_argmax` |
| `sade.py` | harita renkleri ve uzak ölçek (9 Aralık): üreticilerin sınıf renklerini ayarlayan `ton()` ve zincirin son adımı olarak uzak ölçeğin genel haritaları (`data/*_genel.png`, `data/sade.json`) |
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

## Renk tonu ve uzak ölçek (9 Aralık)

Sahibi telefondaki Kaya, Görünüm, Tarım ve Toprak görüntüleri için: "Çok karmaşık ve mide bulandırıcı gözüküyorlar".
İlk çözüm (görselle seçilen "C uzakta, ayrıntı yakında": soluk renk, uzakta sınıf aileleri, σ 3,5 piksel yumuşatma, 250
pikselden küçük parçaların silinmesi) telefonda bakılınca geri çevrildi: "Renkler çok soluk. Genelleştirme olayı aşırı
fazla … Çok elle kabaca boyanmış gibi çirkin bir görüntü oluyor bazılarında". Görselle sunulan ikinci seçeneklerden
seçtikleri: renkte "2: daha doygun, koyu", uzakta "Bütün türler". Bugünkü hâl:

1. **Renk tonu.** Bitki (biyom, örtü yapısı), toprak, kaya (grup ve yüzey çökel türü), tarım (ekin), hayvan (topluluk,
   zenginlik) ve görünüm renkleri `ton()`'dan geçer: özgün renkten doygunluk × 1,15, %12 koyu. Görünümde ton CIELAB
   ayrıştırmasından önce uygulanır, türler yine birbirinden ~10 ΔE uzak kalır. Köppen paleti (Beck vd., sahibinin
   kararı) ve iklim rampaları dokunulmadı; tarımın verimlilik rampası da.
2. **Genel haritalar.** `python uretim/ortak/sade.py` (zincirin son adımı, ~1 dk): sınıflar ve palet ayrıntılı haritayla
   aynı; σ = 1,2 ince piksel (~4 km) ile sınırlar hafif yumuşar, 40 pikselden (~550 km²) küçük benekler komşuya katılır.
   Kaya haritalarında il sınırının koyu tonu temel sınıfa döner (uzakta il çizgisi yok).

Uygulama (`uygulama/app.js`, `katKaynak`): ölçek kıtaya sığdırılmış ölçeğin 2,5 katından küçükken genel harita, yakınlaşınca
ayrıntılı harita. Lejant, şerit, balon ve kart her ölçekte ayrıntılı sınıftandır. Genel harita ilk gerektiğinde yüklenir.
