# Ayrıntılı arazi (Gaea ve Blender)

Sahibi (28 Aralık): "Dünyam için de gaea(veya benzeri)+blender ile belli başlı yerlere arazi oluşturup bu tarz görüntü oluşturma yapmayı düşünüyorum
[...] En başta birkaç belli başlı yere. Sonra zaman oldukça." İlk yer 30 Aralık'ta dört aday arasından seçildi: **Kaynak Sırası'nın çanağa bakan yamacı**
(ötekiler: Mor Sıradağları'nda göllü vadi, bozkır kanyonu, ada yayının büyük volkanı).

İş bölümü: `paket.py` atlastan o karenin dosyalarını çıkarır; sahibi Gaea'da ayrıntıyı ekler; sonuç uygulamada 3B gösterilecek (daha yapılmadı).
Atlasta bir piksel yaklaşık 3,15 km: büyük biçim, bitki ve nehir atlastan, aradaki sırt ve vadiler Gaea'dan gelir ve **üretilmiş** sayılır.

```
python3 uretim/arazi/paket.py kaynak_sirasi     # yerler.json'daki yer; çıktı uretim/arazi/<yer>/
```

İkinci yer 1 Ocak'ta dört aday arasından seçildi: **çöl kıyısında dağ** (`col_kiyisi`, 23,08°K 1,61°D; ötekiler Mor Sıradağları, buzlu fiyort, ada yayının
volkanı). Paketi hazır, Gaea adımı sahibini bekliyor; farkları aşağıda, "İkinci yer".

## Paketteki dosyalar

Hepsi 1024 × 1024, `renk.png` dışında 16 bit gri, kuzey yukarıda, 50 × 50 km (piksel 49 m). Kaynak haritanın pikseli zaten ~3 km
olduğu için daha büyüğü bilgi eklemez; Gaea içeri alırken büyütür.

| dosya | ne |
|---|---|
| `yukseklik.png` | yükseklik; siyah 800 m, beyaz 3.400 m |
| `nehir.png`, `nehir_basi.png` | nehrin yolu; kareye girdiği nokta |
| `orman.png`, `otlak.png`, `tundra.png`, `yari_col.png`, `kar.png` | bitki maskeleri (beyaz: var) |
| `renk.png` | atlasın o karedeki rengi, yalnız başvuru için |
| `kenar.png` | içeride beyaz, son 4 km'de siyaha iner |
| `deniz.png`, `dag.png` | yalnız kıyıdaki yerde: deniz; gürültünün ekleneceği dağlık kesim |
| `sicak_col.png`, `cali.png` | karede varsa; olmayan bitkinin dosyası yazılmaz |
| `konum.json` | merkez, ölçek, yükseklik aralığı, bitki payları |

## Gaea 3.0'da ilk kurulum

Sahibi Gaea 3.0 Enterprise kullanıyor (31 Aralık). Gaea 3'te `File` düğümü `Import` oldu, `Erosion2`'de Shape Sharpness ve Shape Detail Scale'in adı Sharpness ve
Detail Scale, Build Settings penceresinin yerinde Build Area var, elle çizilen nehir için `S-Rivers` geldi ([yenilikler](https://quadspinner.com/whats-new)).

1. **Terrain Definition:** genişlik 50.000 m, yükseklik 2.600 m. (800 m'lik taban yazılmaz; `konum.json`'da durur, uygulamada eklenir.)
2. **Import:** `yukseklik.png`. Gaea 3'te ölçek seçeneği (Raw) yok, anahtarlar öntanımlı kalır.
3. **Perlin + Combine (Blend, Add):** Import'un üstüne %2-3 gürültü. Harita 3 km'den ince ayrıntı taşımadığı için dümdüz yamaçta aşınma paralel oluk açar.
4. **Erosion2, iki kez** (31 Aralık'ta oturan değerler): önce Duration 100, Downcutting 0,25, Erosion Scale 5000; sonra 60, 0,15, 800. İkisinde de Shape 0,10.
   Dağın ve ovanın yeri değişmemeli.
5. **S-Rivers** (ikinci turda): yol `nehir.png`'den.
6. **Combine (Blend, Ratio 1):** üst giriş ham Import, alt giriş aşınmış arazi, maske `kenar.png`. Kenarlar atlasla aynı kalır. En son düğüm budur.
7. **Dışa aktarım (F3):** 4096 (piksel 12 m), Direct Processing, EXR ya da 16 bit PNG. EXR değeri 0-1: metre = 800 + değer × 2600. İkinci Erosion2'nin Wear, Flow, Deposits çıktıları da: kaya ve toprak rengi için.

Okunabilen düğüm belgesi Gaea 2'nin ([docs.gaea.app](https://docs.gaea.app/)); sahibi Gaea 3.0'da kurdu, yalnız S-Rivers daha denenmedi.

Yükseklik Gaea'da yeniden ölçeklenmemeli (çıkışa Autolevel, Normalize eklenmez), yoksa metreye geri çevrilemez.

## İkinci yer: çöl kıyısında dağ

`yukseklik.png`: siyah -200 m, beyaz 2.400 m (fark yine 2.600 m, Terrain Definition aynı kalır). Metre = -200 + değer × 2600; deniz seviyesi değeri 0,0769. Arazi 2.196 m'ye
çıkar, karenin %19'u deniz, nehir yok (kuru vadiler). Atlasta kaya gnays ve granit (Kızıl Kalkan'ın kenarı): katmanlı değil, o yüzden Stratify gibi tabaka düğümü kullanılmaz.
Gerçek Dünya'da benzeri Mısır'ın Kızıldeniz Dağları: yarık omzunda yükselmiş kalkan, kıyıda dar ova, denize inen kuru vadiler (1 Ocak web aramasının özetinden; makaleler
tek tek okunmadı, Blender'da renk ve yüzey için örnek alınırken okunmalı).

İlk kurulumdan iki fark: gürültü (3. adım) `dag.png` maskesiyle eklenir; `kenar.png` denizde de siyahtır, son Combine denizi ve kıyıyı atlastaki yerinde tutar.
Deniz tabanı -200 m'de kesiktir (Gaea için, gerçek derinlik değil). Kıyı çizgisinin ayrıntısı atlasın ~3 km'lik pikselinden gelir, yakından bakışa uygun değildir.

## Renk ve Blender

`python3 uretim/arazi/renk.py kaynak_sirasi` Gaea çıktısından (`_gaea/`, izlenmez) `<yer>/blender/renk.jpg` ve `maske.png` (kırmızı orman, yeşil nem, mavi nehir)
üretir. Orman ve kar payı atlastan, yeri araziden: orman nemli vadiye ve kuzey yamaca, kar yüksek sırta, kaya eğime göre. Nehir, atlastaki yolun iki ucu arasında
Gaea'nın vadisini izler; genişliği (~70 m) VARSAYIM. Sahibi ilk görüntüleri "çok sade ve düz", dokusu artırılmışını "çok grenli" buldu; bu yüzden asıl görüntü
Blender 5.3.1 ile yapılıyor: sahibinin bilgisayarında ya da bulutta Blender'ın Python modülüyle.

### Sahne betikleri (`blender/`)

`05_malzeme.py` yaprak ve ot malzemesi, `10_arazi.py` arazi, gökyüzü, güneş, kamera, `20_modeller.py` hazır modeller, `25_agac.py` ağaç üretici, `30_bitki.py` ağaç, çalı ve ot yerleri,
`40_cayir.py` bozkır örtüsü, `calistir.py` hepsini sırayla koşar (kullanımı dosyanın başında; ekran kartı gerekmez, 1200 × 600 deneme 4 çekirdekte ~2 dk).

- **Ağaç:** Poly Haven'da yaprak döken ılıman kuşak ağacı bulunamadı; hazır modeller savan görünümü veriyordu. Beş ağaç biçimi hesapla büyütülür (uzay kolonileştirme), yaprak öbekleri
  Poly Haven `island_tree_01`'den. Belirli bir türü temsil etmez. Boy 11-17 m VARSAYIM.
- **Yer:** orman `maske.png`'den (atlas). Orman dışındaki seyrek ağaç, çalı ve ot örtüsünün sıklığı ve rengi VARSAYIM (yaz sonu, kuru ot).
- **Arazi:** 4-26 km arası 14-22 m aralıkla örülür; daha seyrek örgü dağın Gaea ayrıntısını siliyordu. Gaea'nın 12 m'sinden ince pürüz gürültüyle eklenir.
- **Gökyüzü** gerçek bir fotoğraf (Poly Haven `kloofendal_48d_partly_cloudy_puresky`); Dünyam'ın üç ayı daha yok.
- Poly Haven dosyaları (CC0, `island_tree_01` 1k; `searsia_burchellii`, `grass_medium_01`, `grass_medium_02`, `aerial_grass_rock` 2k; gökyüzü 4k `gok.hdr`) repoya konmaz, çalışma klasörüne indirilir.

### 360° manzara

1. `python3 uretim/arazi/cevre.py kaynak_sirasi`: Gaea karesinin dışındaki 360 km'lik çevre, atlasın yüksekliği ve bitkisiyle (`cevre_yukseklik.png`, `cevre_renk.jpg`).
   Kare 50 km olduğu için o olmadan ufuk boş kalıyordu; batıda 5.357 m'ye çıkan karlı sıra buradan gelir. Dağdaki sırt pürüzü VARSAYIM.
2. `KS_KOK=<çalışma> KS_CPU=1 KS_PANO=1 python blender/calistir.py 6144 40 pano.png`: kamera eş dikdörtgen, ortası kuzey, göz 2,2 m, gök saydam. Kameranın göremediği yüz, ağaç ve ot
   kurulmaz (1,75 milyon ağaçtan 354 bini kalır); ayıklama olmadan 15 GB bellek yetmedi.
3. İnce ufuk şeridi (1 Ocak, sahibi: "çok ufak zoom yapınca bile bulanıklaşıyor"): `KS_KOK=<çalışma> KS_PANO=1 python blender/calistir.py 16384 32 serit 3712 5120 8`. 8,4° yukarıdan 22,5° aşağıya,
   sekiz parça; 2,7 kat ince. Yarıda kalırsa biten parçalar yeniden çizilmez.
4. `python3 uretim/arazi/panorama.py kaynak_sirasi pano.png serit 3712 5120`: `data/panorama/<yer>.webp` ve `data/panorama.json`. Bakış yeri `yerler.json` → `manzara`.

Bakış yeri (44,28°K 3,59°B, 1.676 m) küçük deneme görüntülerine bakılarak birkaç aday noktadan seçildi: batıda ormanlı vadi ve iki karlı sıra, doğuda çanak. Çanağa en açık noktalar her yönde yalnız ottu,
ilk görüntünün yeri ise güney ve doğuda yamaçla kapalıydı. Işık ağustos öğleden sonrası, Güneş 222° yönünde ve 48° yüksekte (gökyüzü fotoğrafındaki yeri).
