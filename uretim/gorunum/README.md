# Görünüm: türler, yer şekli ve toprak kalınlığı

Görünüm türleri uygulamada (Yeryüzü > Görünüm, 9 Aralık); yer şekli ve toprak kalınlığı araştırma ürünü, görünüm türlerine
girdi. Çerçeve: `belge/arastirma/GORUNUM.md`.

| dosya | ne |
|---|---|
| `gorunum.py` | görünüm türleri → `data/gorunum.png`, `gorunum_veri.png`, `gorunum.json` (aşağıda) |
| `yersekli.py`, `yersekli_ayar.py` (gerçek Dünya'da ayar → `yersekli_ayar.json`), `yersekli_dunyam.py` | Hammond yer şekli sınıfları → `yersekli.png`, `yersekli_veri.png`, `yersekli_pay.json` |
| `toprak_kalinlik.py`, `toprak_kalinlik_ayar.py` (→ `toprak_kalinlik_ayar.json`), `toprak_kalinlik_dunyam.py` | kayalık ve toprak kalınlığı → `toprak_kalinlik.png`, `toprak_kalinlik_veri.png`, `toprak_kalinlik_pay.json`; kaya haritasını okur |

## Yer şekli sınıflaması (6 Aralık)

`uretim/gorunum/yersekli.py` (yöntem), `yersekli_ayar.py` (gerçek Dünya'da ayar → `yersekli_ayar.json`), `yersekli_dunyam.py`
(Dünyam → `yersekli.png`, `yersekli_veri.png` sınıf kodu, `yersekli_pay.json`). Uygulamaya girmez.

**Yöntem:** Hammond (1964), otomatik sürümü Dikau vd. (1991): her pikselin çevresindeki pencerede hafif eğimli alan payı,
yerel yükseklik farkı ve hafif eğimli alanın alt yarıda mı üst yarıda mı olduğu. 10 sınıf, WTE 2020'nin dört yer şekline
(ova, masa, tepe, dağ) toplanır. Hammond'un "tepeli/dağlı ova"sı Esri'nin geliştirilmiş Hammond katmanındaki gibi "dağınık
tepeler/dağlar" adıyla tepe ve dağa sayıldı (seçim). Sonra çoğunluk süzgeci: piksel çevresindeki ~30 km'nin baskın yer
şekline çevrilir (Karagulle vd. 2017'nin "bölge" fikrine yakın; süzgeçsiz harita kumlu çıkıyordu).

**Ayar (CLAUDE.md §7.2, eşikler çözünürlüğe duyarlı):** Hammond'un %8 eğim eşiği ~250 m'lik yükseklik için. Dünyam'ın ince
yüksekliği ~3,7 km; o çözünürlükte eğim çok küçük ölçülür. Referans: 24 bölgede (Alpler, Appalaşlar, Büyük Ovalar, Colorado,
Tibet, Dekkan, Kanada Kalkanı, İç ve Doğu Anadolu...) Copernicus GLO-90 yüksekliği ~270 m'ye indirilip Hammond'un kendi
ölçütüyle sınıflandı; aynı bölgeler Dünyam ızgarasına indirilip eşikler tarandı. İlk deneme 1 km'lik ETOPO ile yapılmıştı:
o çözünürlükte tepe sınıfı hiç çıkmıyor, referans olamaz.

| | Hammond'un kendi eşiği | ayarlı |
|---|---|---|
| eğim eşiği / fark çarpanı / pencere | %8 / 1 / 3 piksel | %2,5 / 1,3 / 5 piksel (~18 km) |
| dört yer şekli isabeti (alan ağırlıklı) | 0,58 | 0,84 |
| 10 sınıf isabeti | 0,41 | 0,71 |

Zayıf bölgeler: Appalaşlar 0,57, Ozark 0,66, Karoo 0,74 (ince yarılmış tepelik: kısa dalga boylu sırtlar 3,7 km'de
kayboluyor). Güçlüler: Himalaya, İskandinavya, Amazon 0,99-1,00; Doğu Anadolu 0,96. 270 m'de bile "dalgalı ova", "tepeler"
ve "açık tepeler" neredeyse hiç çıkmıyor (≤ %1); bu sınıflar ancak daha ince yükseklikte belirir.

**Dünyam (karanın alan ağırlıklı yüzdesi):** ova 45,6 (düz ova), tepe 21,7 (dağınık tepeler), masa 17,8, dağ 14,9
(açık dağlar 7,0, dağınık dağlar 4,8, yüksek dağlar 2,8). Gerçek Dünya örnek bölgelerinde masa %7; küresel paylar elimde
yok (WTE'nin dört yer şekli paylarını bulamadım).

**Bulgular:**
- **Dünyam'ın kıyıları Dünya'dan dik yükseliyor.** Kıyıdan uzaklığa göre kara yüksekliğinin medyanı (Dünyam / Dünya,
  ETOPO 60″ aynı ızgarada): 4-8 km 53 / 39 m, 8-12 km 103 / 57 m, 12-20 km 152 / 83 m, 20-40 km 218 / 127 m. Kıyı ovası
  dar; her kıyıyı bir masa ve dağınık tepe şeridi çeviriyor. Arazi sahibin; değiştirilmedi.
- **Büyük yaylaların içi "düz ova" çıkıyor** (Tuzak Çanağı, Şerit Yaylası): yöntem yerel biçime bakar, yüksekliğe bakmaz.
  Görünüm profilinde yükseklik ayrı eksen olmalı (Tibet'in içi de Hammond'da ova ve tepedir).
- Kalkanlar (Ak, Boz) çoğunlukla düz ova ve dağınık tepe: Kanada Kalkanı'na benziyor (referansta %82 ova, %18 tepe).

## Kayalık ve toprak kalınlığı (6 Aralık)

`uretim/gorunum/toprak_kalinlik.py` (model), `toprak_kalinlik_ayar.py` (gerçek Dünya → `toprak_kalinlik_ayar.json`),
`toprak_kalinlik_dunyam.py` (Dünyam → `toprak_kalinlik.png`, `toprak_kalinlik_veri.png` R = kayalık, G = sığ payı ×255).
Uygulamaya girmez.

**Hedefler (HWSD 2.0, harita birimindeki toprak bileşenlerinin payı):** kayalık payı = kayaya 10 cm'den az (Lithic ve
Nudilithic Leptosol; HWSD 2.0'da ayrı "kaya" birimi yok, çıplak kaya Nudilithic Leptosol); sığ toprak payı = kayaya 50 cm'den
az (bütün Leptosoller). HWSD 2.0'ın kök derinliği neredeyse ikili (29.538 bileşenden 228'i 50-100 cm); sürekli kalınlık
verisi (Shangguan vd. 2017, 250 m) 8,5 GB ve diske sığmadı. Kalınlık bu yüzden iki pay.

**Girdiler (iki dünyada aynı tanım, ~0,033°):** eğim, yerel yükseklik farkı, yer şekli (yukarıdaki), yükseklik, yıllık
yağış ve sıcaklık, en soğuk ay, kaba kuraklık, son buzul çağı buzu, kaya türü (gerçek Dünya GLiM 0,5°, Dünyam kaya taslağı;
6 küme: tortul, gevşek, kireçtaşı, kristalin, bazik, volkanik). Gerçek Dünya örneği: 730 bin piksel, 56°G-72°K, Grönland
hariç. Son buzul çağı buzu gerçek Dünya'da KABA bir elle çizim (ICE-6G parolalı); Dünyam'da `uretim/buzul/_izler.npz`
(ayar yapıldığında yalnız dağ buzullarıydı; 7 Aralık'tan beri kıta buzu dahil, karanın %8,8'i).

**Model:** payların logit'i girdilerin doğrusal birleşimi; 20°'lik dama tahtası bloklarla çapraz doğrulama.

| | kayalık | sığ |
|---|---|---|
| gerçek Dünya ortalaması | %4,3 | %19,2 |
| piksel düzeyinde r / R² (çapraz) | 0,20 / 0,04 | 0,32 / 0,12 |
| 1° hücre ortalamasında r | 0,24 | 0,37 |
| tahminin en düşük ve en yüksek onda biri: gözlenen | %1 ve %15 | %5 ve %49 |

Model zayıf ama yönü doğru: tek tek yeri bilemez, koşulların payı nasıl değiştirdiğini bilir. Gerçek Dünya'da gözlenen sığ
pay: ova %10, tepe %17, masa %21, dağ %36; kireçtaşında %38, volkanikte %31, bazikte %26, tortul ve kristalinde %20, gevşek
çökelde %10. Sebep kısmen veride: HWSD harita birimleri kaba (1:5 milyon ölçekli haritalardan) ve ülkeden ülkeye farklı
çizilmiş; piksel düzeyindeki bilgi zaten az. "Hepsine derin toprak" demek piksel isabetinde modelden iyi (0,81 / 0,76): o
yüzden harita sınıf değil PAY olarak okunmalı.

**Dünyam:** ortalama sığ pay %20,7, kayalık %3,9 (gerçek Dünya %19,2 ve %4,3). Yer şekline göre sığ pay: ova 0,13, tepe 0,21,
masa 0,25, dağ 0,38; kireçtaşında 0,35, kristalinde 0,24. En kayalık yerler Mor ve Çanak-Uzak sıraları, Köprü Dağları ve
güney kıyılarının dik yamaçları.

**Bulgular:**
- **Toprak katmanı Leptosolü az gösteriyor.** `data/toprak.json`'da Leptosol ve "buz ve çıplak kaya" toplamı karanın %5,5'i;
  bu model sığ toprağın beklenen payını %20,7 buluyor (gerçek Dünya'da HWSD örneği %19). Toprak katmanı Leptosolü yalnız
  eğimden veriyor; buradaki sığ pay sonradan toprak katmanına girebilir.
- **Kıta buzu belirlenince kuzey değişecek:** gerçek Dünya'da buzla kazınmış alanda kayalık pay artıyor (katsayı +0,25),
  sığ pay azalıyor (-0,26; kalın moren ve göl çökeli). Kıta buzunun yayılımı bu modele girdi olarak lazım.



Kaynakça: `belge/arastirma/GORUNUM.md` → "Kaynaklar".


## Görünüm türleri (9 Aralık, görünüm profilinin 4. adımı; sahibi: "Devam")

`gorunum.py` (~20 s): her pikselde bileşenlerin birleşimi; uygulamada Yeryüzü > Görünüm, kartta Yeryüzü bölümünün ilk
satırı (tür, tarif, "Dünya'da: ..."). Sahibinin kararları (6 Aralık): ~60 tür, insan izi yok.

**Yöntem.** Önce özel görünümler öncelik sırasıyla: buz örtüsü, volkan dağları (tektonik yay kuşağı), fiyortlu kıyı
(son buzul çağı buzu + dağ + kıyıya < 40 km + rölyef > 800 m), buzul oyması dağlar (sirk, buzul dili ya da buz + 1.500 m),
delta, göllü kazınmış kalkan (buz altında açık kristalin kaya, ova ya da tepe), moren (buzul çökeli), turbalık ve taşkın
bataklığı (hayvan katmanının sulak alanı, en soğuk aya göre), kum denizi (kumul), tuzla, çölde nehir vadisi ve geniş nehir
ovası (alüvyon + büyük nehre yakınlık), lös, serpantin (ofiyolit), karst (açık kireçtaşı ya da mermer + nem oranı ≥ 0,3),
bazalt yaylası, granit kaya tepeleri (açık granit ya da kalkan + kurak ya da savan), kanyon (yatay tortul + rölyef > 500 m +
büyük nehre < 10 km), mesa (yatay tortul + kurak + rölyef > 250 m), yüksek yayla (1.800 m üstü ova ya da masa; çöl, bozkır,
çayır). Tutmazsa genel tür: yer şekli (ova, tepe, masa, dağ; Hammond) × örtü yapısı (`uretim/bitki/yapi.py`) × biyom ve
iklim. Sınıf haritası `ince.yumusak_argmax` ile tek piksellik gürültüden arındırılır.

Bileşenlerin her biri gerçek Dünya'da ayarlı (yer şekli, kayalık, bitki yapısı, yüzey çökeli, toprak); bileşimin eşikleri
(1.800 m yayla, 500 m kanyon rölyefi, 0,3 karst nem oranı...) seçimdir ve gözle sınanır. Gerçek Dünya atlasında karşılığı yok.

**Bilinen zayıflıklar:** göl haritası ince ızgarada yok (`_bitki_ince.npz` göl katmanı boş), göllü kalkan göl yoğunluğuna
bakmıyor. Mevsimsel orman ovası boş kaldı (Dünyam'da biyomun ormanlık ova kesimi çok küçük). Uygulamanın kart ve balonu ince
ızgaranın kutusu dışında (kıtanın en uç kıyıları) tür vermez; bitki ve toprak için de böyle.

**Dünyam'da türler (kara payı, alan ağırlıklı):**

| tür | pay | Dünya'da |
|---|---|---|
| Uzun otlu çayır | %4,8 | Ukrayna bozkırı, Amerikan prerisi |
| Moren ve buzul ovası | %4,6 | Kuzey Almanya ve Polonya ovası, Wisconsin |
| Karışık orman ovası | %4,5 | Baltık ülkeleri, Büyük Göller çevresi |
| Dikenli çalılık ovası | %4,4 | Sahel, Kalahari'nin kenarı |
| Kayalık çöl tepeleri | %3,9 | Sina, Sahra'nın Hoggar eteği |
| Karst platosu | %3,9 | Kras, Yucatán, Nullarbor |
| Kum denizi | %3,9 | Rub al Hali, Büyük Doğu Ergi |
| Savan platosu | %3,5 | Brezilya Planaltosu, Adamawa |
| Savan tepeleri | %3,5 | Doğu Afrika yaylası, Brezilya Cerrado'su |
| Tayga ovası | %2,9 | Batı Sibirya'nın güneyi, Kanada'nın içi |
| Buzul oyması yüksek dağlar | %2,8 | Alpler, Patagonya Andları |
| Taşlı çöl platosu | %2,7 | Tademait, Arabistan platosu |
| Mesa ve büte | %2,5 | Colorado Platosu, Monument Valley |
| Geniş nehir ovası | %2,5 | Po ovası, Ganj ovası, Mississippi |
| Çıplak kurak dağlar | %2,5 | Atlas'ın güneyi, Zagros, Sina |
| Basamaklı bazalt yaylası | %2,5 | Dekkan, Columbia Platosu, Etiyopya yaylası |
| İğne yapraklı tepeler | %2,4 | Orta Sibirya, Laponya |
| Ormanlı plato | %2,4 | Ozark Platosu, Guyana masa dağları |
| Soğuk plato | %2,3 | Putorana, Labrador |
| Kuru ağaçlık ovası | %2,2 | Miombo ormanları, Cerrado |
| Ormanlı tepeler | %2,0 | Kara Orman, Ardenler |
| Bozkır tepeleri | %2,0 | Orta Anadolu, Kazak tepeleri |
| Turbalık ve bataklık ovası | %2,0 | Batı Sibirya ovası, Hudson Körfezi ovası |
| Savan ovası | %2,0 | Serengeti, Llanos |
| Buz örtüsü | %1,8 | Grönland'ın içi, Antarktika |
| Ağaçlıklı kuru dağlar | %1,8 | Doğu Afrika dağları, Batı Ghatlar'ın kuru yüzü |
| Kısa otlu bozkır | %1,7 | Kazak bozkırı, Moğolistan |
| Volkan dağları | %1,5 | Kamçatka, Orta And volkanları, Java |
| Kaya tepeli granit düzlüğü | %1,5 | Zimbabve, Namibya, Mojave |
| Ormanlı dağlar | %1,4 | Karpatlar, Appalaşlar |
| Tundra ovası | %1,3 | Yamal, Kuzey Alaska kıyı ovası |
| Ilıman orman ovası | %1,3 | Orta Avrupa ovası, Ohio Vadisi |
| Taşkın bataklığı | %1,3 | Pantanal, Sudd, Okavango |
| Bozkır platosu | %1,1 | Büyük Ovalar'ın batısı, Ustyurt |
| İğne yapraklı dağlar | %1,1 | Kanada Kayalıkları, Ural |
| Yüksek çayır yaylası | %1,0 | Etiyopya yaylası, Lesotho |
| Lös tepeleri | %1,0 | Çin Lös Platosu, Nebraska Kum ve Lös Tepeleri |
| Tundra tepeleri | %1,0 | Kuzey Kanada, Kola |
| Ormanlı tropik tepeler | %0,8 | Kongo Havzası'nın kenarı, Kalimantan |
| Tundra dağları | %0,8 | Kuzey Ural, Brooks Sıradağları |
| Tuzla | %0,7 | Tuz Gölü, Bonneville, Uyuni |
| Karstik dağlar | %0,7 | Dinar Alpleri, Toroslar |
| Bulut ormanlı tropik dağlar | %0,7 | And doğu yamaçları, Borneo dağları |
| Göllü kazınmış kalkan | %0,7 | Kanada Kalkanı, Finlandiya |
| Makili tepeler | %0,6 | Toskana, Ege kıyısı |
| Makili kıyı ovası | %0,5 | Andalusya ovaları, Kaliforniya Merkez Vadisi'nin kenarı |
| Kayalık yüksek dağlar | %0,5 | Himalaya, Pamir |
| Yağmur ormanı ovası | %0,4 | Amazon, Kongo Havzası |
| Fiyortlu kıyı dağları | %0,4 | Norveç kıyısı, Güney Şili |
| Makili dağlar | %0,4 | Toroslar'ın güneyi, Sierra Nevada (Kaliforniya) |
| Ilık orman ovası | %0,2 | Güney Çin, Güneydoğu ABD kıyı ovası |
| Serpantin tepeleri | %0,2 | Klamath Dağları, Troodos |
| Delta | %0,2 | Nil, Mekong, Ganj deltaları |
| Soğuk yüksek çöl | %0,2 | Batı Tibet, Altiplano |
| Kanyonlu plato | %0,1 | Büyük Kanyon, Fish River Kanyonu |
| Yüksek bozkır yaylası | %0,1 | Moğolistan yaylası, Orta Anadolu |
| Alpin çayırlı dağlar | %0,1 | Kafkaslar, Kayalık Dağlar |
| Soğuk yarı çöl | %0,1 | Gobi, Büyük Havza |
| Çakıllı çöl ovası | %0,0 | Sahra'nın reg ovaları, Atacama'nın içi |
| Çölde nehir vadisi | %0,0 | Nil vadisi, Dicle-Fırat |
| Mevsimsel orman ovası | %0,0 | Hindiçin, Gran Chaco'nun nemli kesimi |
