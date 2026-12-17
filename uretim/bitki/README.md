# Bitki örtüsü

Doğal (potansiyel) bitki örtüsü: insan dokunmasaydı iklimin kuracağı biyom.
Üretici `uretim/bitki/bitki.py` (~1,5 dk), çıktı `data/bitki.png` + `data/bitki.json` + `data/bitki_veri.png`.
`bitki.png` paletli (renkler dosyada), harita dokusunun ~0,033° ızgarasında (`uretim/ortak/ince.py`; aşağıda "İnce
ızgara"); sınıf sınırları yumuşak argmax ile. Kartın değerleri aynı ızgarada `data/bitki_veri.png`'de (R = kod, G = nem
oranı×200, B = en soğuk ay + 100 °C). Kaya haritasını da okur (ofiyolitte serpantin çalılığı, aşağıda); kayadan sonra koşulur.
Uygulamada Arazi sekmesi → **Bitki örtüsü**; dokununca kartta biyom, ne olduğu,
Dünya'daki örnekleri ve nedeni (en soğuk ay, nem oranı).

**Veri iş akışı (veri.yml) bunu üretmez**: iklim değişirse
`python uretim/su/akim.py uretim/buzul/_iklim_bugun025.npz` sonrası `python uretim/bitki/bitki.py`
elle koşulur (iklim dosyası `uretim/buzul/iklim_kos.py` ile, `uretim/su/README.md`).

## Yöntem (27 Eylül)

BIOME1 (Prentice vd. 1992) biyoiklim sınırlarından uyarlanmış kural tablosu;
eşikler `uretim/bitki/bitki.py` başındaki tabloda. Değişkenler kaynak arazi
çözünürlüğünde (~0.088°), su modeliyle aynı yoldan:

- en soğuk ay ve en sıcak ay ortalaması (sıcaklık yükseklikle 5.2 K/km düşer,
  ağaç sınırı kendiliğinden çıkar);
- GDD5 ve GDD0: 5 ve 0 °C üstü gün-derece (aylık ortalamadan);
- alfa = gerçek / olası buharlaşma (su modelinin Oudin PE'si ve 150 mm toprak
  kovası). BIOME1'de Priestley-Taylor alfası; aynı büyüklük.

Hiç erimeyen kar buz sayılır. Göl ve deniz boş.

Eşikler 17 Aralık'ta makalenin tablosuyla denetlendi (aşağıda "BIOME1 denetimi").

## Sonuç (kara alanına göre, ince ızgara, 17 Aralık)

| biyom | pay |
|---|---|
| Soğuk çöl ve yarı çöl | %16,0 |
| Bozkır (serin otlak) | %14,4 |
| Tayga | %11,7 |
| Serin karışık orman | %9,1 |
| Tundra | %8,2 |
| Kuru ağaçlık ve açık orman | %7,8 |
| Kurak çalılık ve dikenli savan | %6,2 |
| Tropikal kuru orman ve savan | %5,6 |
| Sıcak çöl | %4,9 |
| Ilık yaprak dökmeyen orman | %4,1 |
| Ilıman yaprak döken orman | %3,1 |
| Tropikal yağmur ormanı | %2,7 |
| Maki ve sert yapraklı çalılık | %2,3 |
| Buz ve kutup çölü | %1,9 |
| Tropikal mevsimsel orman | %1,1 |
| Soğuk yaprak döken orman | %0,9 |
| Serpantin çalılığı | %0,1 |

`bitki.py` her koşuda bu tabloyu basar; `data/bitki.json` `biyomlar` aynı payları taşır. 27 Eylül'deki ilk tablo (ılık yaprak
dökmeyen orman %27, soğuk çöl %0,4) o günün iklimindendi; sonra iklim (30 Kasım'dan beri Dünya değerleri, 12-30°K çöl kuşağı),
arazi ve aşağıdaki düzeltmeler değişti. Köppen'le denetim bölümündeki eşleşme tablosu da 27 Eylül'ündür; o günkü
düzeltmelerin gerekçesi olarak duruyor, bugünkü payları göstermez.

## BIOME1 denetimi (17 Aralık, sahibi: "Bunları düzeltelim")

27 Eylül'de makaleye erişilemediği için eşikler denetlenmemişti. Asıl makalenin açık kopyası (HAL) bot korumalı; karşılaştırma
Tablo 1 ve 2'yi aynen basan Szelepcsényi vd. 2022 ile yapıldı (Hungarian Geographical Bulletin 71(1): 3-19, Tablo 1-2).

**Eşikler (Tablo 1).** On üç bitki işlev tipinin sınırları, bir tanesi dışında kodla aynı. Yazım hatası serin ot/çalıdaydı:
makalede GDD5 ≥ 500, kodda GDD0 ≥ 500 yazılmıştı; düzeltildi. Bilerek farklı olan tropik sınırı (15,5 yerine 18 °C, aşağıda 5.
madde) olduğu gibi kaldı. Etki küçük ve doğru yönde:
- Dünyam: biyomu değişen kara %0,045, neredeyse tamamı bozkırdan tundraya (GDD5'i 350-500 arası, GDD0'ı 500 üstü otlak).
  Eski eşikle koşu yayındaki veriyi bayt bayt verdi; fark yalnız bu düzeltmeden.
- Gerçek Dünya (WorldClim 10', Ramankutty ve Foley 1999, yangın kuralı olmadan): biyom uyumu %54,52 → %54,54; değişen kara
  %0,04, orada gözlem %45 tundra, %31 yarı çöl, %18 bozkır. Gerçek Dünya atlası aynı kodu kullanır; döşemeleri yeniden
  üretilmedi (ham veri ~4 GB), fark bu ölçekte görünmez.

**Biyom birleşimleri (Tablo 2).** Baskınlık sırası (tropik ağaç, ılık ağaç, ılıman ve boreal ağaçlar, sert yapraklı, sıcak
ot, serin ve soğuk ot, sıcak çöl, soğuk çöl) kodla aynı. İki birleşim kodda yok, değiştirilmedi:
- Serin iğne yapraklı orman (COCO: serin iğne yapraklı + boreal iğne yapraklı + boreal yaz yeşili, ılıman yaz yeşili yok)
  kodda tayga. Gerçek Dünya'da bu iklim karanın %3,3'ü; gözlem %37 karışık orman, %35 boreal iğne yapraklı, %7 ılıman iğne
  yapraklı. Tayga denmesi gözlemle %35 uyuyor, serin karışık orman denseydi %44 (toplam uyumda yaklaşık +0,3 puan).
- Soğuk karışık orman (CLMX: serin iğne yapraklı + boreal yaz yeşili, boreal iğne yapraklı yok) kodda serin karışık orman.
  Gerçek Dünya'da karanın %0,55'i; gözlemin en büyük payı otlak (%38), uyum %18.
İkisini değiştirmek yeni biyom ya da sınıf kaydırma demek; bitkiden aşağı bütün katmanlara (toprak, tarım, hayvan, görünüm)
dokunur. Sahibin kararına bırakıldı.

**Bilerek yapılan sapmalar** (BIOME1'de yok, gerekçeleri aşağıdaki bölümlerde): tropik sınırı 18 °C; Köppen düzeltmeleri;
tropik ormanların nem oranıyla ayrılması; yangın kuralı; yer düzeltmesi; serpantin çalılığı; en sıcak ayı 10 °C altı ya da
GDD5'i 350 altı otlağın tundra sayılması.

## Köppen'le denetim (27 Eylül, sahibi: "savan çok mu oldu", "tekrar kontrol et, dünyamın bilgilerine uygun")

Biyom, motorun kendi Köppen sınıfıyla (`uretim/iklim/motor/koppen.py`, aynı ince ızgarada,
aynı aylık sıcaklık ve yağıştan) sınıf sınıf karşılaştırıldı. Bulunan dört
tutarsızlık ve düzeltmesi (`bitki.siniflandir` sonu):

1. **ET'nin yarısı bozkırdı.** BIOME1'in serin otu yalnız GDD0 >= 500 ister;
   Köppen ET'de (en sıcak ay < 10 °C) GDD5 medyanı 62, Tw 6.5 °C iken bozkır
   çıkıyordu. En sıcak ay < 10 °C ya da GDD5 < 350 olan otlak tundra: ET →
   %81 tundra, %10 buz. Kuzey kıyısı artık tundra.
2. **İlk savan düzeltmesi tropikte yanlıştı.** Yazı kurak ölçütü kendi
   hesabımla aranıyordu; tropikte kurak mevsim en sıcak aylara düştüğü için
   Aw'nin yarısı ve BSh'nin %92'si maki olmuştu (güneydeki şeritler de
   buradandı). Düzeltme yalnız Köppen Cs'de uygulanıyor.
3. **Cs dışında maki.** Sert yapraklı çalı (BIOME1) yağışı yazın olan kurak
   yerde (BSh, kurak Cw) Akdeniz makisi değil: yeni ad "Kurak çalılık ve
   dikenli savan" (Sahel, Caatinga benzeri).
4. **Am savan çıkıyordu.** Köppen Am muson ormanı iklimidir; nem oranı
   burada düşük (Am medyan 0.74 < 0.80), çünkü motorun yağışı Dünya'nınkinin
   iki katı mevsimsel (CLAUDE.md §8): yağış birkaç ayda boşalıp akışa
   gidiyor. Am → tropikal mevsimsel orman.

İkinci denetim (sahibi işaretli bölge: "iklim olarak çok az kısmı savan ama
tamamen kurak bitki örtüsü yazmışsın"):

5. **Tropik sınırı 18 °C (Köppen A).** BIOME1 tropik bitkileri en soğuk ay
   15.5 °C'den başlatır; kışı 15.5-18 °C olan C iklimleri (Cwa, Cwb, Cfa)
   tropik sayılıp savan çıkıyordu, atlasın iklim haritası oraya C diyor.
   Köppen'in 18 °C sınırı da sıcak isteyen (megaterm) bitkilerden türetildi.
6. **Kurak çalılık yalnız Köppen B'de.** İklimi kurak olmayan (Cw, Dw) ama
   nem oranı ormana yetmeyen yerde (0.28-0.65) yeni sınıf "kuru ağaçlık ve
   açık orman" (Hindistan'ın kuru yaprak döken ormanı, bushveld); Cf/Df (her
   ay yağışlı) yerde orman. İşaretli bölgede kurak örtü %52 → %12 (yalnız
   BS'de), savan %40 → %22 (bölgenin Aw payı %25). Görsel
   9 Aralık'ta silindi, git geçmişinde.

Denetim sonrası eşleşme (Köppen sınıfının kara alanında biyom payı):

| Köppen | pay | biyom |
|---|---|---|
| Am | %2.9 | %100 mevsimsel orman |
| Aw | %9.0 | %88 savan ve kuru orman, %12 mevsimsel orman |
| BSh | %1.5 | %81 kurak çalılık, %19 savan |
| BSk | %11.2 | %85 bozkır (plato), %6 tundra (yüksek) |
| Csa / Csb | %8.2 / %6.8 | %61 / %49 maki, gerisi ılık yaprak dökmeyen (daha nemli Akdeniz: pırnal, defne ormanı) |
| Cwa | %13.5 | %70 ılık yaprak dökmeyen, %21 ılıman yaprak döken, %9 kuru ağaçlık |
| Cwb | %10.9 | %89 ılık yaprak dökmeyen (yayla ormanı, Yunnan benzeri) |
| Dw* | %10.3 | karışık ve yaprak döken orman, tayga; %13 bozkır |
| Df* | %10.6 | yaprak döken, karışık, tayga; %13-21 bozkır (orman-bozkır geçişi) |
| Ds* | %4.4 | tayga ve bozkır (yazı kurak kıta içi) |
| ET | %6.7 | %81 tundra |
| EF | %1.3 | %100 buz |

Dünyam'a özgü kalanlar (hata değil): tropikal yağmur ormanı %0 (`k_itcz`
kararı, Af yok); ılık yaprak dökmeyen ormanın büyük olması Cw'nin baskınlığından
(motor sınırı: yağış çok mevsimsel, Cf azınlık); Dfc'nin %13'ü bozkır (Tc
−26 °C, nem oranı 0.62: permafrostun tuttuğu su hesaba girmiyor, gerçekte
Yakutya karaçam ormanıdır). Karşılaştırma görseli 9 Aralık'ta silindi, git geçmişinde.

## Yangınla ayakta kalan otlak (30 Kasım, deney-dunya-k5)

BIOME1 potansiyel örtüdür, yangını bilmez. `bitki.py` `yangin_otlagi`: Tc < 5 °C bir orman hücresi, nem oranı < 0.90,
en az bir büyüme ayında (T > 5 °C) yağış < potansiyel buharlaşmanın yarısı ve ~50 km pencerede yükseklik farkı < 300 m ise
bozkır (11) olur. Dayanak: yangınsız dünyada kapalı orman %27 → %56 (Bond, Woodward ve Midgley 2005); uzun otlu çayır 625-1200 mm
yağışta yangınla otlak kalır, orman yangından korunan yarlarda tutunur (USDA FEIS). 0.90 ve 300 m çıkarımdır, ölçülmüş eşik değil.
Kapatmak: `YANGIN = False`. Etki (deney-dunya-k5): kara bozkır payı %4.4 → %9.6, çoğu orman-otlak geçiş şeritlerinde.

**8 Aralık: bütün enlemlere genişledi** (sahibi, gerçek Dünya karşılaştırmasından sonra: "Bu yangın olayını ekleyemez miyiz
modele?", sonra "1 olsun"). `yangin_maske`: bir orman hücresi (tropik yağmur ve mevsimsel, ılık, ılıman, karışık, kuru ağaçlık;
tayga ve soğuk yaprak döken hariç) nem oranı < 0.90, kurak mevsimin birikimli su açığı (yağış eksi potansiyel buharlaşma, iki
yıl dönülür; `su_acigi`) yıllık potansiyel buharlaşmanın %25'inden derin, en az bir büyüme ayında yağış < PE/2 ve rölyef
< 300 m ise yanar. Yerine kışa göre açık örtü gelir (`yangin_hedef`): Tc ≥ 18 tropik kuru orman ve savan, 5-18 kuru ağaçlık ve
açık orman, < 5 bozkır. Gerçek Dünya'da (`gercek/README.md` → "Bitki ve hayvanlar"; Ramankutty ve Foley 1999 ve RESOLVE ile):
biyom uyumu %48,2 → 48,8, topluluk %59,6 → 59,7. Kazanç küçük: aynı iklimde orman ile savan iki kararlı durum, hangisinin
olduğunu yangın geçmişi belirler (Staver vd. 2011). Su açığı mm yerine orana bağlı, çünkü sabit −300 mm serin iklimde çok sert:
Tuzak Çanağı'nın bozkırını %44'ten %34'e indiriyordu; oranla %44'te kalıyor.

## İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`uretim/ortak/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.
Yangın maskesi kaba ızgarada (rölyef penceresi) hesaplanıp büyütülür, ince ızgarada yanan orman sınıflarına uygulanır; açık örtü ince Tc ile seçilir (8 Aralık).

## Gerçek Dünya sınamasından iki düzeltme (8 Aralık, `bitki-duzeltme`; sahibi: "Bitki ve hayvan şeylerini düzeltme işine")

Aynı kurallar WorldClim ile gerçek Dünya'da koşulup Ramankutty ve Foley 1999'un potansiyel bitki örtüsüyle karşılaştırıldı
(`gercek/README.md` → "Bitki ve hayvanlar").
- **Tropik ormanlar nem oranıyla.** BIOME1'in örtüşme kuralı (α 0.80-0.95 arası mevsimsel orman) gözlenen yağmur ormanının
  %36'sını buluyordu; gözlenen yağmur ormanının α medyanı 0.92. Şimdi α ≥ 0.80 yağmur ormanı, 0.70-0.80 mevsimsel orman,
  0.45-0.70 kuru orman ve savan.
- **Sıcak çöl yalnız Köppen BWh.** BWk soğuk çöl ve yarı çöl (kurak çalılıktaki 7. düzeltmeyle aynı ölçüt). BIOME1'in sıcak
  çöl çalısı yalnız en sıcak aya bakıyordu.
Gerçek Dünya biyom uyumu (yangın kuralıyla birlikte) %48,8 → %54,1, kappa 0,45 → 0,50; RESOLVE topluluk uyumu değişmedi
(%59,7 → 59,6). Dünyam: yağmur ormanı %0,5 → 2,5, mevsimsel orman 2,0 → 0,8, sıcak çöl 6,9 → 4,1, soğuk çöl 12,8 → 15,6
(12-30°K kuşağı yine çöl, bir kısmı soğuk çöl etiketiyle); Tuzak Çanağı aynı (bozkır %44).
Denenip seçilmeyen: çölün nemli kenarı kurak çalılık (α ≥ 0.10; RF'ye göre +2 puan, RESOLVE'a göre −1,5, Dünyam'da sıcak
çöl neredeyse biter); ılık yaprak dökmeyen orman için daha yüksek Tc eşiği (kazanç yok).

## İnce yağış ve piksel başına su dengesi (8 Aralık, `ince-yasam`; sahibi: "İnce yağışı yaşam katmanlarına ver, düzelt")

Yaşam katmanları (bitki, toprak, tarım, hayvan) aynı ~0,033° ızgaradaydı ama yağış ve nem oranı su modelinin ~10 km'lik
ızgarasından ara değerdi; Yağış ve Köppen katmanları 7 Aralık'tan beri hücre içinde yeniden dağıtılmış ince yağışı
kullanıyordu (`doku._yagis_carpan`: rüzgâr yönüne göre yamaç 0,7-1,3 ve yükseklik). Islak ve kuru yamaç bitki örtüsünde
ayrılmıyordu. Şimdi `uretim/ortak/ince.py` `iklim`: aynı çarpan (rüzgâr `uretim/buzul/_iklim_bugun025.npz` U, V; `iklim_kos.py` yazar)
ve su dengesi (PE, AET, nem oranı, kalıcı kar) her pikselde (`su_dengesi`, `uretim/su/akim.py` ile aynı kova). Yangın kuralının
nem oranı, su açığı ve kurak ayı da ince; rölyef penceresi kaba ızgarada kaldı. Çarpansız denemede piksel başına su dengesi
eski ara değeri veriyor (nem oranı farkı medyan 0,000). Sonuç: biyomu değişen kara %3,8; sınır pikseli payı %4,6 → %6,9
(Köppen %5,6); nem oranının 3 piksellik yerel değişkenliği 0,004 → 0,012. Paylar en çok 0,1 puan oynadı. Fark en çok yağışla
sınırlanan geçişlerde (çöl, çalılık, savan kenarı); nemli bölgede yağış potansiyel buharlaşmayı zaten aştığı için ±%30
çarpan nem oranını pek değiştirmiyor, orada sınırlar sıcaklıktan (yükseklikten) geliyor.

## Serpantin çalılığı (8 Aralık, kaya haritasından)

Ofiyolitin serpantinit toprağı (magnezyum çok, kalsiyum az, nikel ve krom) kapalı ormana izin vermez: iklim orman
kaldırsa da bodur ağaç, çalı ve bu toprağa özgü otlar (Brady vd. 2005; Kruckeberg 2002; Klamath, Yeni Kaledonya,
Balkanlar). Kural: açıktaki ana kaya ofiyolitse (`toprak.kaya_oku`, gevşek örtü yok) orman ve ağaçlık biyomları (1-9, 16)
yeni biyom 17 "Serpantin çalılığı" olur; otlak, çöl, tundra değişmez. Karanın %0,1'i. Hayvanlarda maki topluluğuna sayılır
(`hayvan.py` `BIYOM_TOPLULUK`), toprakta Leptosol. Kartın "Neden" satırı bu biyomda da iklimi yazar (ana kaya nedeni
kartta Kaya satırında).

## Yangın otlağı eşiği gerçek Dünya'da (6 Aralık)

`dogrulama/yangin_ayar.py`: bitki katmanının kuralları gerçek Dünya'nın gözlenen iklimiyle (WorldClim 2.1, 0,25°) ve aynı su
dengesiyle koşuldu, RESOLVE Ecoregions 2017 biyomlarıyla (uzman çizimi) karşılaştırıldı. Ramankutty ve Foley 1999 potansiyel
bitki örtüsü kullanılmadı: ekili alanı %50'yi aşan hücreleri (tam Büyük Ovalar ve Ukrayna) BIOME modeliyle doldurulmuş.

Yangın kuralının uygulanabildiği alanda (orman sınıfı, kışı soğuk, düz; 9,6 milyon km²) RESOLVE'a göre %25 otlak, %75 orman:

| koşul | otlak yakalanan | orman doğru | dengeli isabet |
|---|---|---|---|
| kurak ay şart, eşik 0,80 | %52 | %92 | 0,72 |
| kurak ay şart, eşik 0,90 (bugünkü) | %57 | %78 | 0,68 |
| kurak ay şart, eşik 0,95-1,00 | %58 | %76 | 0,67 |
| kurak ay yok, eşik 0,95 | %85 | %35 | 0,60 |

Bölgeler (gözlenen iklim): Büyük Ovalar 536 mm, nem oranı 0,78, RESOLVE %93 otlak; Orta Avrupa 724 mm, 0,93, %100 orman;
Doğu ABD 1054 mm, 0,95, %81 orman; Macar Ovası 554 mm, 0,77, RESOLVE'da orman (Panon karışık ormanları).

**Sonuç:** gerçek Dünya eşiğin YÜKSELTİLMESİNİ desteklemiyor; tersine 0,80 biraz daha iyi. Nem oranı ~0,9'u aşan, kurak ayı
olmayan serin iklim gerçek Dünya'da ormandır. Kış girdabı seçeneklerinde Çanak'ın nem oranı 0,94-0,98'e çıkıyor ve kurak ayı
kalmıyor: orada orman ölçülmüş sonuç, kuralın kusuru değil. 0,80 eşiğiyle Dünyam'da (0,5°) bugünkü poligon bozkırı %35 → %32,
k 8 engelli %16 → %14.

**0,25° sınaması (atlasın çözünürlüğü; mevsimli, engelli girdap):** Tuzak Çanağı yağışı yayındaki 436 mm (kış 39) → k 8: 545 (104),
k 16: 701 (177). Köppen: yayındaki Dwb 40, BSk 33, Dwc 13; k 8 Dwb 30, Dwc 20, Dfb 19, BSk 9; k 16 Dfb 26, Dwb 26, Dwc 18, BSk 0.
Biyom (kaba ızgara kuralları): bozkır %43 → %18 → %13, nem oranı 0,75 → 0,91 → 0,97. Çanak serin olduğundan küçük bir su
artışı bile onu ormana çeviriyor; 0,25°'te de sonuç aynı yönde.


## Örtü yapısı (9 Aralık, sahibi: "1 2 3 ü yap"; görünüm profilinin 2. adımı)

Biyom neyin yetiştiğini söyler, görünümü ise örtünün yapısı belirler: kapalı orman, açık ağaçlık, çalılık, otlak, tundra
örtüsü, seyrek bitki, çıplak. Yedi sınıf Ramankutty ve Foley 1999'un (RF) potansiyel bitki örtüsünün yapısal ayrımından
(`yapi.py`). Kural biyomdan başlar, biyomun içini nem oranı (alfa) ve 5 °C üstü sıcaklık toplamıyla (GDD5) böler.

**Gerçek Dünya'da ayar** (`yapi_ayar.py gercek/_ham/yapi` → `yapi_ayar.json`): WorldClim 2.1 10' iklimine aynı Dünyam
biyom kodu uygulandı (`ince.su_dengesi`, Köppen, yangın kuralı), RF'nin 5' haritası 10'a çoğunlukla indirildi, eşikler
koordinat taramasıyla RF yapısına en iyi uyacak biçimde seçildi. Alan ağırlıklı uyum: varsayılan eşiklerle %61,8,
ayarlı %65,2. Ormanı açık ağaçlığa bölen iki eşik (alfa, GDD5) ayarda etkisiz kaldı: biyom tek başına aynı uyumu veriyor,
yani yapı ayrımının neredeyse tamamı biyomdan geliyor. Sınıf payları (gözlem / model) ve sınıfın doğru bulunma oranı:

| sınıf | RF | model | doğru |
|---|---|---|---|
| Kapalı orman | %44,3 | %42,5 | %78 |
| Açık ağaçlık | %14,3 | %14,1 | %43 |
| Çalılık | %4,4 | %3,9 | %18 |
| Otlak | %10,8 | %10,7 | %49 |
| Tundra örtüsü | %5,3 | %5,3 | %69 |
| Seyrek bitki | %8,8 | %12,2 | %57 |
| Çıplak | %12,1 | %11,3 | %80 |

Zayıf yan çalılık: RF'nin sık çalılığı (maki, şaparal) iklimle ayrılmıyor, çoğu açık ağaçlık ya da seyrek bitkiye düşüyor.
Paylar tutuyor, yer yer tutmuyor.

**Çıktı:** `data/bitki_yapi.png` (paletli, 1-7) ve `bitki_veri.png`'nin R kanalı artık biyom + 32 × yapı (uygulama
`p[0] & 31` biyom, `p[0] >> 5` yapı). `bitki.json` `yapilar` (ad, ne, örnek, renk, pay). Uygulamada Bitki lejantında
"Biyom" (varsayılan) ve "Örtü yapısı" düğmeleri; kartta örtü yapısı satırı.

**Denenip bırakılan (9 Aralık):** toprakta işe yarayan koşullu tablo yöntemi (`uretim/toprak/toprak_ayar.py`; biyom, nem
oranı, en soğuk ay, GDD5, kurak mevsim kutuları, RF'nin dağılımı) yapıya da denendi. Kendi verisinde uyum %71 (çalılık
%34 doğru), ama bölge dışı sınamada (batı yarıküre doğuyu, doğu batıyı tahmin eder) %61 ve %67; kural aynı yarılarda %63
ve %68. Kazanç ezber; kural daha iyi genelliyor, kaldı. Sık çalılığın yeri iklimden çok yangın, toprak ve kullanım
geçmişine bağlı (şaparal, maki); bu girdiler Dünyam'da yok.

## Yer düzeltmesi: düz biyom sınırları (9 Aralık, sahibi: "Bitki katmanındaki düz biyom sınırlarını da düzelt")

**Sorun.** Dünyam'ın iklimi düz ovalarda pürüzsüz ve enleme bağlı. Biyom eşikleri (örneğin yaprak döken orman için en
soğuk ay ≥ -15 °C) orada cetvelle çizilmiş eş sıcaklık çizgisine oturuyordu: kuzeybatı ovasında karışık orman ile tayga
arasında yüzlerce kilometrelik düz kenarlar. Gerçekte bu sınırlar düz ovada da girintili çıkıntılıdır, çünkü yerel
koşullar sınırı oynatır.

**Kural** (`yer_duzeltmesi`, gezegen çapında, mevcut veriden): biyom seçimine giren aylık sıcaklığa bir düzeltme eklenir.
İklim değerlerinin kendisi ve öbür katmanlara giden `_bitki_ince.npz` değişmez.
- **Bakı:** ekvatora bakan yamaç ılık, kutba bakan serin (`YER_BAKI` 25 °C / eğim, en çok ±1,5 °C; orta enlemde güney ve
  kuzey yamaç farkı ~1-3 °C, Geiger vd., *The Climate Near the Ground*).
- **Yerel çukurluk:** kışın soğuk hava vadi tabanına çöker; yalnız en soğuk aya, ~15 km çevreye göre 100 m başına 0,8 °C,
  en çok ±2 °C.
- **Zemin:** kumul ve buzul çökelinde iğne yapraklı öne geçer (−1,0 ve −0,8 °C eşdeğeri), alüvyonda ve löste yaprak
  döken (+0,8, +0,6). Örtüsüz yerde ana kaya: kireçtaşı, mermer, bazalt, andezit bazca zengin (+0,5..+0,8), granit,
  gnays, kuvarsit, kumtaşı asitli (−0,2..−0,7). Kuzey orman ile yaprak döken orman geçişinde bilinen zemin etkisi.
- **Nehir vadisi:** debisi ≥ 100 m³/s nehirlerin boyunda +1 °C, ~10 km'de söner (korunaklı, besinli; Rus ovasında vadi
  ormanları). Düz ve tek kayalı ovada sınırı kıran etken bu: yaprak döken orman nehir boyunca dil dil kuzeye uzanır.
- **Yangın:** düzeltmenin biyomunu değiştirdiği piksel, düzeltmesiz hâli yanmıyorsa yanmaz (nehrin ılıttığı tayga dilleri
  yaprak döken ormana dönüp yangın kuralıyla otlağa çevriliyordu). İlk denemede nehir boyunun tamamı yangından muaf
  tutuldu; bozkır %14,3'ten %13,1'e indiği için bırakıldı.

**Sonuç:** düzeltmenin dağılımı karada %5-95 aralığında −0,9..+1,1 °C. Biyom payları en çok 0,3 puan değişti (tayga %12,2
→ %11,9, soğuk çöl %15,7 → %16,0); sınırlar loblu ve dilli. Katsayılar kaynaklardaki büyüklüklerden seçildi, gerçek
Dünya'da ayarlanmadı: gerçek iklim verisi bu yerel çeşitliliği zaten içerir, Gerçek Dünya atlasındaki bitki modeli
düzeltmesiz koşar.

## Renkler (9 Aralık)

Sahibi bütün sınıflı katmanlar için: "Hiç biri güzel gözükmüyor. Okunabilir de değil"; araştırma ve plan
`belge/arastirma/KATMAN_TASARIMI.md`. 3. aşamada görselle seçtiği "Yeni paleti al": biyom, örtü yapısı ve hayvan topluluğu
Görünüm'ün doğal renk ailelerinde; aynı ailedeki sınıflar yakın tonlarda (`*_RENK` sözlükleri). Tür zenginliğinin renk
geçişi değişmedi (sahibi: "Şimdiki").

**Göl maskesi (10 Aralık):** ince ızgarada göl, uygulamanın çizdiği `data/su.json` çokgenleridir (`ince.Izgara.goller`).
Önceden kaba su ızgarasının göl maskesi büyütülüyordu; basamaklı kenarı çokgenden taşınca haritada göl kıyısında boş şerit
kalıyordu (sahibi: "Göllerin asıl şekli ile uygulamadaki şekli bazen eşleşmiyor"). Paylar en çok 0,03 puan değişti.
