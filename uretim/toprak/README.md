# Toprak türleri

WRB (Dünya Referans Temeli, FAO/IUSS 2015) referans grup adlarıyla, **bölgesel
(zonal) toprak** kavramına göre. Üretici `uretim/toprak/toprak.py` (~5 s), çıktı
`data/toprak.png` + `data/toprak.json` + `data/toprak_veri.png`. Uygulamada
Arazi sekmesi → **Toprak**; dokununca kartta tür, ne olduğu, Dünya'daki
örneği. Çizim yolu bitki örtüsüyle birebir aynı (`uretim/bitki/README.md`): paletli PNG,
2× yumuşak argmax büyütme, kabartma "multiply" ile çarpılır.

**Veri iş akışı (veri.yml) bunu üretmez**: iklim ya da bitki örtüsü
değişirse `python uretim/toprak/toprak.py` elle koşulur, `uretim/bitki/_bitki.npz`,
`uretim/su/_akim.npz`, `uretim/su/_su.npz`, `uretim/su/_disa.pkl` ve `data/tektonik.json`'a bağlı.

## Yöntem (28 Eylül)

Klasik Dokuchaev fikri, WRB'nin ilk düzeyinde hâlâ izi var: her iklim/bitki
kuşağının kendi karakteristik toprağı olur. Taban tablo biyom kodundan
(`uretim/bitki/_bitki.npz`) toprak koduna:

| biyom | toprak | neden |
|---|---|---|
| tropik yağmur/mevsimsel orman | Ferralsol | şiddetle yıkanmış, demir/alüminyum oksitli |
| savan, kuru orman, kuru ağaçlık | Lixisol | belirgin kurak mevsim, kilin B ufkunda birikmesi |
| ılık yaprak dökmeyen orman | Acrisol | nemli (sub)tropik, asit, düşük baz doygunluğu |
| ılıman yaprak döken orman, maki | Luvisol | kil birikmeli, yüksek baz doygunluğu (Akdeniz "kırmızı toprağı" ayrı WRB grubu değil) |
| serin karışık orman | Cambisol | genç, az gelişmiş orman toprağı |
| tayga, soğuk yaprak döken orman | Podzol | iğne yapraklı, asit, kül-gri yıkanma ufku |
| bozkır, yıllık yağış ≥ 400 mm | Chernozem | nemli step, derin siyah, humusça zengin |
| bozkır < 400 mm, kurak çalılık | Kastanozem | kurak step, kestane rengi |
| tundra | Cryosol | donmuş katman 100 cm içinde |
| çöl (sıcak/soğuk) | Calcisol | kurak, kireç birikmeli |

Chernozem/Kastanozem 400 mm sınırı Dünya'da ölçülen aralığın (Chernozem
400-550, Kastanozem 200-450 mm/yıl, kaynak: Wikipedia "Kastanozem", FAO
toprak portalı) ortasına yakın; iki tür arada geçiş yapar, keskin bir eşik
gerçekte de böyle keskin değil ama motor kesikli biyom kodundan başlıyor.

Taban tablonun üstüne, sırayla (sonraki önceki geçersiz kılar):

1. **Dağlık → Leptosol.** Eğim eşiği üstü (bkz. kalibrasyon). Sığ, taşlı dağ
   toprağı — her yüksek dağ zincirinde aynı, iklimden bağımsız.
2. **Volkan kuşağı → Andosol.** `data/tektonik.json`'daki yay volkanları ve
   yarık hatlarının etrafı (aynı geometri, tektonik katmanla ortak). Taze
   volkanik külden, hafif ama verimli.
3. **Kapalı havza → Solonchak.** `uretim/su/`'nun dışa akışsız göl/çukur maskesinden
   ~55 km (6 hücre) içi, kıyı köpüğü düşük yerler (`alfa < 0.5`, kurumuş
   kıyı). Tuz birikimi.
4. **Taşkın ovası → Fluvisol.** Büyük nehir (debi ≥ 50, `uretim/su/disa.py`'deki
   "büyük nehir" eşiğiyle aynı) çevresi, düz (eğim < 25 m/hücre). Genç,
   tortul, her taşkında yenilenir.
5. **Buz/kalıcı kar → toprak yok** (kod 15, "Buz / çıplak kaya"). Motorun
   buzul maskesinden (`uretim/su/_akim.npz` → `buzul`).

## Eğim ve çözünürlük tuzağı (CLAUDE.md §7.2)

İlk koşuda ham `np.gradient` doğrudan kullanıldı: Leptosol payı %35.2 çıktı
ve haritada düz platoların içinde bile tuz-biber gibi dağınık benekler vardı
— dağ sırtlarına değil, tek hücrelik gürültüye oturuyordu. Bu tam olarak
§7.2'nin tarif ettiği tuzak: ince ızgarada (~0.088°, adım ~9.5 km) ham eğim
pürüzlü, kaba bir eşik onu ayıklayamıyor.

Düzeltme: `_egim()` artık eğimi 2 hücrelik Gauss ile yumuşatıyor (kodun
başka yerlerinde kabartma ve `KaydirmaAlani` için kullanılan aynı yarıçap).
Yumuşatılmış alanda kara için yüzdelik dilimler: 50. = 42, 70. = 108,
80. = 183, 85. = 250, 90. = 344, 95. = 498 m/hücre. Eşik 85. yüzdelik
dilime (`EGIM_ESIK = 220.0`) kalibre edildi: Leptosol %13.9'a indi ve
benekler dağ sırtlarına, levha sınırlarına ve yüksek platolara oturdu.

%13.9 Dünya'nın gerçek Leptosol payından (~%10-12) biraz yüksek — bilerek:
bu dünyanın karası Dünya'dan bilerek daha dağlık (kara medyanı ~950 m,
Dünya'da 377 m; CLAUDE.md §6), o yüzden daha fazla dağ toprağı beklenir.

## Sonuç (kara alanına göre, 28 Eylül)

| toprak | pay |
|---|---|
| Acrisol | %20.7 |
| Luvisol | %14.3 |
| Leptosol | %13.9 |
| Kastanozem | %9.5 |
| Fluvisol | %9.4 |
| Lixisol | %8.0 |
| Podzol | %5.8 |
| Cambisol | %5.9 |
| Ferralsol | %3.0 |
| Chernozem | %2.8 |
| Cryosol | %2.5 |
| Buz / çıplak kaya | %1.9 |
| Andosol | %1.8 |
| Calcisol | %0.3 |
| Solonchak | %0.3 |

Acrisol'ün büyüklüğü `uretim/bitki/README.md`'deki gibi Cw'nin (ılık yaprak dökmeyen orman)
baskınlığından geliyor — motorun yağışı çok mevsimsel olduğu için Cf azınlık
kalıyor, biyom haritasında zaten böyleydi. Calcisol ve Solonchak küçük çünkü
bu dünyada gerçek sıcak çöl (BWh) ve kapalı havza azınlıkta.

## Alüvyon ovası (1 Ekim, sahibi: "duvarın güneyinin çok verimli olmasını istiyordum")

Duvar bir çarpışma dağı (Himalaya benzeri). Böyle bir dağın önündeki ova bir önülke
havzasıdır: dağdan inen nehirlerin tortusuyla dolar ve baştan sona alüvyondur (İndus-Ganj,
Po ovası, Mezopotamya). İlk sürümde alüvyon (Fluvisol) yalnız büyük nehrin 2 hücre
yanındaydı, ovanın geri kalanı iklimden Acrisol ya da Luvisol alıyordu; Duvar'ın güney
şeridi bu yüzden toprak 0.64'te kalıyordu.

Yeni kural (dağlık örtüsünden sonra, volkandan önce): yükseklik < 700 m, yumuşatılmış eğim
< 60 m/hücre, 4 hücrelik Gauss içinde nehir hücresi (debi >= 20 m³/s) payı >= 0.06 ve 2000 m
üstü araziye ~490 km (50 hücre) içinde olan kara Fluvisol. Eşikler bu ızgarada ölçülerek
seçildi: karanın %12.7'si, Duvar'ın güney şeridinin %36'sı. Fluvisol %9.4 → %17.4,
Acrisol %20.7 → %18.6. Yaşanabilirlikte Duvar'ın güney kuşağı kesintisiz "elverişli /
çok elverişli" oldu. Orada kalan sınır sıcaklık (yıllık ~20 °C, insan nişinin 13 °C
tepesinden uzak): fizik, değiştirilmedi.

## İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`uretim/ortak/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.

## Ana kaya (8 Aralık, sahibi: "hepsini yap")

Toprak beş etkenden oluşur: iklim, canlılar, topoğrafya, ana materyal, zaman (Jenny 1941). Buraya kadar yalnız iklim,
biyom ve topoğrafya vardı; artık kaya haritası (`uretim/kaya/kaya_taslak.py`, `data/kaya_veri.png`) da okunuyor
(`kaya_oku`, en yakın piksel; iki ızgaranın piksel boyu aynı, yalnız kutu farklı). Kurallar yalnız gevşek örtünün altında
kalmayan, açıktaki ana kayaya uygulanır; çöl Arenosol'ü tersine yalnız gevşek örtüde:

| ana kaya | koşul | toprak | Dünya'da |
|---|---|---|---|
| kireçtaşı, mermer | eğim >= dağlık eşiğinin 0,35'i ya da dağlık; çöl değil | Leptosol (rendzik), yeni kod 18 | Toroslar, Dinar Alpleri, Jura |
| ofiyolit | her yerde | Leptosol | Troodos, Klamath |
| bazalt, yarık bazaltı | eğim < eşiğin yarısı, nem oranı 0,2-0,8, zonal Lixisol/Luvisol/Cambisol/Chernozem/Kastanozem | Vertisol, yeni kod 16 | Dekkan, Sudan Cezire, Etiyopya |
| kaya tuzu | nem oranı < 0,5 | Solonchak | Hazar çevresi |
| gevşek örtü | sıcak ya da soğuk çöl biyomu, zonal Calcisol | Arenosol, yeni kod 17 | Sahra ergleri, Kalahari |

Sıra: zonal taban → Vertisol, Solonchak, Arenosol → dağlık Leptosol → rendzik Leptosol, ofiyolit Leptosol → alüvyon →
Andosol (volkan kuşağı) → kapalı havza → taşkın ovası → buz. Tarımın toprak puanı `uretim/tarim/ekinler.py` `TOPRAK_OZ` 16-18'den
(Vertisol: kötü drenaj, işlenmesi zor, besince zengin; Arenosol: su tutmaz, besince fakir; rendzik: sığ, kireçli).
Kaba ızgara (`_toprak.npz`) kayayı okumaz; yalnız ince ızgara.

Paylar (kara, ince ızgara; önce → sonra; Dünya FAO WRB kabaca): Calcisol 22,7 → 13,9 (~7), Arenosol 0 → 7,7 (~10),
Solonchak 0 → 1,0 (~2), Vertisol 0 → 0,4 (~2,5), Leptosol 3,6 → 3,5 + rendzik 1,4 (~13), Andosol 1,8 → 2,4 (volkan kuşağı
köprüleriyle; ~1). Vertisol az: bazaltın yarısından çoğu gevşek örtü altında ya da Tuzak Çanağı gibi çok kurak; Dünya'da
Vertisol bazalt dışında killi ovalarda da oluşur, burada yalnız bazalt sayıldı. Leptosol'ün Dünya'nın çok altında kalması
eski (dağlık eşiği §7.2 kalibrasyonu).

## Gerçek Dünya'da ayarlı taban (9 Aralık, sahibi: "Bu eksikleri, tam olmayanları, uyumluluk sorunları üzerine çalışalım")

**Sorun.** Bölgesel taban biyomdan sabit bir eşlemeydi (tayga Podzol, çöl Calcisol, savan Lixisol, tundra Cryosol).
Aynı eşleme gerçek Dünya'nın iklimine (WorldClim 2.1 10' üstünde Dünyam'ın biyom kuralları, `uretim/bitki/yapi_ayar.py`
`gercek_girdi`) uygulanıp SoilGrids 2.0'ın en olası WRB sınıfıyla (Poggio vd. 2021; z4'ten 10'a çoğunluk) karşılaştırılınca
alan ağırlıklı uyum %21 çıktı. Biyom başına gerçek toprak: sıcak çölde Arenosol %42, Leptosol %32 (eşleme Calcisol);
taygada Cambisol %35, Podzol %16, Cryosol %15 (eşleme Podzol); tundrada Cambisol %41, Cryosol %33; savanda Ferralsol %31,
Acrisol %18, Lixisol %6 (eşleme Lixisol). Dünyam'da Lixisol %12,9 ve Fluvisol %16,5 çıkıyordu; gerçek Dünya'da %1,2 ve %1,6.

**Yöntem** (`toprak_ayar.py` → `toprak_ayar.json`): koşullu tablo. Her (biyom, nem oranı, en soğuk ay, 50 km rölyefi,
gevşek örtü) kutusunda SoilGrids'in toprak dağılımı; seyrek kutuda sırayla gevşek örtü, rölyef, en soğuk ay, nem oranı
bırakılır. Seçim olasılık × sınıf ağırlığı en büyük, ağırlıklar gerçek Dünya paylarını tutturacak biçimde yinelemeyle
ayarlanır. Gerçek Dünya'da rölyef Gerçek Dünya atlasının yüksekliğinden, gevşek örtü kayadaki lojistik kuraldan
(`uretim/kaya/gevsek_ayar.py`); Dünyam'da ince yükseklik ve kaya haritasının örtüsü. SoilGrids'in 30 türü Dünyam'ın
türlerine birleştirildi (Phaeozem → Chernozem, Albeluvisol → Luvisol, Alisol → Acrisol, Nitisol ve Plinthosol →
Ferralsol, Gypsisol ve Durisol → Calcisol, Solonetz → Kastanozem, Umbrisol → Cambisol, Stagnosol ve Planosol → Gleysol);
üç yaygın tür yeni kod aldı: **Regosol (19), Histosol (20), Gleysol (21)** (tarımdaki özellikleri `uretim/tarim/ekinler.py`
`TOPRAK_OZ`). Fluvisol ve Andosol tabloya girmez (nehir ve volkan kuralıyla).

**Sınama:** uyum %21 → %49. Bölge dışı (batı yarıküre doğuyu, doğu batıyı tahmin eder) %29 ve %30: kazancın bir kısmı
bölgesel. Kutu alt sınırı 25, 100, 400, 1.500 denendi; bölge dışı uyum büyük kutuyla artmadı. SoilGrids'in kendisi de
makine öğrenmesiyle kestirilmiş bir haritadır; yerel doğruluğu sınırlıdır.

**Azonal kurallar** üstte kalır: Vertisol (bazalt), Solonchak (kaya tuzu, kapalı havza, kurakta göl ve tuzla çökeli),
rendzik Leptosol (kireçtaşı), Leptosol (ofiyolit), Andosol (volkan kuşağı). Yeni bağlar kaya haritasının yüzey çökel
türünden: **kumul kumu → Arenosol**, **kurakta göl ve tuzla çökeli → Solonchak**, **taşkın ovası = alüvyon türü ∩ büyük
nehrin yakını** (eski kural nehrin ~20 km çevresinin tamamını Fluvisol yapıyordu). Eski eğim eşiği kuralı (Leptosol)
ayarlı tabanda kapalı; dağ toprağı tablodaki rölyef kutusundan gelir.

**Önülke kuralı kapatıldı** (sahibi, görselle A/B seçimi: "B: kuralı kaldır"): 1 Ekim'de "Duvar'ın güneyi verimli olsun"
isteğiyle yüksek dağ önündeki nehirli ovanın tamamı Fluvisol yapılıyordu. Duvar yeni hikâyede yok; kuralla Fluvisol %9,6,
kuralsız %4,0 (gerçek Dünya %1,6). `TOPRAK_ONULKE=1` ile geri açılır; `TOPRAK_ESKI_TABAN=1` eski sabit eşlemeyle koşar.

### Rölyef penceresi yuvarlak (9 Aralık)

Sahibi telefonda toprak haritası için: "Çok elle kabaca boyanmış gibi". Kaynağı: 50 km rölyefi kare pencereli en büyük ve
en küçük süzgeçle ölçülüyordu; kare pencere rölyef sınıflarını kare basamaklara bölüyor, toprakta kare lekeler çiziyordu.
Pencere yuvarlak yapıldı (`toprak_ayar.rolyef_km`, ayar ve Dünyam aynı fonksiyonu kullanır) ve gerçek Dünya ayarı yeniden
koşuldu: uyum %49,4 (aynı), bölge dışı batı→doğu %29,4 → %29,8, doğu→batı %30,2 → %31,6.

## Renkler (10 Aralık)

Sahibi bütün sınıflı katmanlar için: "Hiç biri güzel gözükmüyor. Okunabilir de değil" (`belge/arastirma/KATMAN_TASARIMI.md`);
bugünkü renklerde topraklar neredeyse hep kahve tonundaydı. Görselle seçtiği "2: WRB, %30 sakin": WRB 2022 Ek 6'nın toprak grubu
renkleri (JRC atlaslarını izler), doygunluk %30 az (`TOPRAK_RENK`). Buz ve çıplak kaya beyaz; rendzik Leptosol mavimsi gri
(VARSAYIM: WRB'de ayrı renk yok).
Sonra sahibi: "Rengi biraz daha soluk olsa daha iyi olur": doygunluk %45 az.
