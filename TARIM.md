# Tarım: en uygun ekinler ve verimlilik

Arazi sekmesi → **Tarım**. `tarim/tarim.py` üretir (`data/tarim*.png`, `tarim*_ekin.png`, `tarim*_veri.png`,
`tarim.json`); `veri.yml` ÜRETMEZ, elle koşulur (`python tarim/tarim.py`, ~15 dk; `bitki/_bitki_ince.npz`,
`toprak/_toprak_ince.npz`, `su/_su.npz`, `buzul/_iklim_bugun025.npz` hazır olmalı). `--ciz` yalnız görselleri
önbellekten (`tarim/_tarim_ekin.npz`, git'te değil) yeniden yazar.

## 5 Aralık: ekin modeli

Sahibi: "Bizim dünyanın tarım hesaplaması üzerine çalışalım… daha detaylı", araştırmadan sonra: "Gerçek dünya
16-17. yy teknolojisi olarak düşünüyorum genel olarak. En uygun ekin diye olsun. İkinci ve üçüncü de olsun.
Yıllar arası değişkenliğe çok gerek yok. Genel olsa yeter." Araştırma `tarim/ARASTIRMA.md`.

Eski model (dört etken: ısı, su, toprak, arazi; tek bir "ekin"; yıllık ortalamalar) yerine 22 ekin tek tek
değerlendirilir. Yöntem GAEZ v4'ün (FAO ve IIASA, Fischer vd. 2021) sadeleştirilmiş sürümü, ekin gereksinimleri FAO
EcoCrop'tan; her sayının kaynağı `tarim/ekinler.py` içinde, kaynak olmayan seçimler "vr" (varsayım) diye işaretli.

**Ekinler (22):** buğday, arpa, çavdar, yulaf, mısır, çeltik, sorgum, darı; patates, tatlı patates, manyok, yam;
nohut ve mercimek, bakla ve bezelye, börülce; pamuk, keten; zeytin, üzüm, hurma, muz, şeker kamışı. 16-17. yüzyılın
ekinleri (mısır, patates, manyok Kolomb değişiminden sonra yayılmıştı); kahve, çay, kakao yok.

**Teknoloji düzeyi (16-17. yüzyıl):** GAEZ'in düşük girdi düzeyi (geleneksel çeşit, gübre ve ilaç yok, el ve hayvan
gücü) toprak puanında, ıslaklık kayıplarında ve eğimde; nadas GAEZ orta girdisininki (düşük girdinin üçte biri,
yaklaşık üç tarlada bir nadas; hayvan gübresi ve ekim nöbeti).

### Hesap (tarim/ekin.py)

1. **Aylıktan dekada** (yılın 36'da biri): sıcaklık periyodik ara değer, yağış ay içinde eşit, potansiyel
   buharlaşma Oudin (`su/akim.py` ile aynı), gündüz ve gece sıcaklığı uygulamanın `gunlukHazirla` modeli.
2. **Su dengesi:** kar kovası ve toprak kovası (toprak türünün su tutması, GAEZ Ek 6-7); başvuru dengesi 100 mm.
3. **Göstergeler:** büyüme sezonu LGP (5 °C üstü ve gerçek buharlaşma ≥ 0,4 × olası), LGPt5, LGPt10, sıcaklık
   toplamları, kalıcı donmuş toprak indeksi (Nelson ve Outcalt), **yılda ürün sayısı** (GAEZ Tablo 3-6, 3-7).
4. **Ekin başına, her ekim dekadı için:** sıcaklık (EcoCrop yamuğu, optimum ortasına yakınlık eşitlik bozar), don
   (EcoCrop öldürücü sıcaklık, Recocrop'un ±1 °C rampası, gece sıcaklığına), çiçeklenmede sıcak (buğday, arpa,
   çavdar, yulaf 31 °C; çeltik, mısır 35 °C), su (GAEZ: 1 − Ky(1 − ETa/ETm), bütün döngü ve çiçeklenme; ekinin suyu
   toprağı aşan suyu da kullanır), ekimde toprak nemi. En iyi ekim dekadı seçilir. Kışlık buğday, arpa, çavdar:
   dinlenme (5 °C altı, en çok 200 gün), kış dayanımı (kar örtüsü korur), vernalizasyon (GAEZ Ek 4-4). Çok yıllıklar
   (zeytin, üzüm, hurma, muz, şeker kamışı) yıl boyu: kış öldürücü sıcaklığı, zeytinde kış serinliği, hurmada ısı
   birimi.
5. **Hücre çarpanları:** ıslaklık (zararlı, hastalık, işlenebilirlik; GAEZ 'b', 'c', 'd'), toprak (GAEZ düşük
   girdi SQ1 × SQ3 × f(SQ4..SQ7): besin, kök derinliği, drenaj, tuz (FAO 29 Maas ve Hoffman), pH), eğim (ekin
   grubuna göre; eşikler eski arazi etkeninin sahibinin onayladığı değerinden), kalıcı donmuş toprak.
6. **Puan** = ekinin uygunluğu (6 Aralık'tan beri ağırlıksız). **En uygun ekin** = en büyük uygunluk × değer × yılda
   hasat. Değer gerçek Dünya'da gözlenen ekin tercihinden kestirildi (buğday 1, mısır 1,22, çeltik 1,72, kök ve
   baklagiller 0,54-0,89; `ekinler.DEGER`); yılda hasat aynı ekinin örtüşmeyen ikinci döngüsü, hücrenin çoklu ekim
   sınırına kadar. Eskiden ürün ağırlığıydı (tahıl 1, kök 0,95...): ilk iki ekin ekilebilir alanın %73'ünde 3 puan
   içindeydi, seçimi küçük sayısal farklar belirliyordu. Nadas puana girmez, kartta bilgi.
7. **Gerçek Dünya sınamasından gelen düzeltmeler (6 Aralık):** besin terimine ekin toleransı (asit, kum, kireç),
   patateste gece sıcaklığı, serin ve sıcak ekinlerde sıcak mevsim derece-günü, çeltikte teras eşiği, sızma kaybı,
   set içi birikim ve su altında nötrleşen pH. Yöntem, denenip elenenler ve sayılar `tarim/GERCEK_EKSIKLER.md`.

### Gerçek Dünya sınaması (tarim/dunya_sina.py)

Aynı kod WorldClim 2.1 (10′) aylık iklimiyle Dünya'da: 16-17. yüzyılda bölgesinin bilinen ana ekinlerinden biri en
uygun üç ekin içinde mi? **33 noktanın 31'i** (Ukrayna, Paris, Polonya, Moskova, Finlandiya, İskoçya, Konya,
Sevilla, Po, Nil ve Mezopotamya sulamalı, Pencap, Niamey, Kano, İbadan, Kongo, Etiyopya, Bengal, Kuzey Çin, Wuhan,
Cava, Nagoya, Dekkan, Manaus, Kenya, Kansas, Iowa, Pampa, Batı Avustralya; Yakutsk ve Sahra'da hiçbir ekin).
Tutmayan ikisi: And yaylasında patates ve Meksika yaylasında mısır; EcoCrop genel çeşidi veriyor, yaylaya uyarlanmış
yerel çeşitler yok (GAEZ'de "tropik yayla" çeşitleri ayrı). Dünya haritasında en uygun ekin: buğday %48, yam
%14, darı %8, arpa %7 (kara alanı, toprak her yerde Luvisol varsayıldı, eğim kapalı). Desen: Avrupa ve Kuzey Amerika
buğday, bozkır arpa, Sahel darı, Sudan kuşağı ve Hindistan mısır ve sorgum, Güney Çin ve Japonya çeltik, nemli
tropik yam ve manyok.

6 Aralık düzeltmelerinden sonra yine 31/33 (tutmayanlar Wuhan, yağmurla çeltik; Titikaka, yayla patatesi).

Bilinen sınırlar: yüksek dağa uyarlanmış çeşit yok; ekin değeri 2010'un modern tercihinden (arpa ve çavdar 1600'e göre
geride, mısır ileride); ıslaklık tabloları
GAEZ'in yalnız birkaç örneğinden genellendi; toprak türü başına tek tipik özellik; sulama suyu sınırsız sayılıyor
(sulamalı seçenekte çeltik kurak vadilerde öne çıkabilir); yıllar arası değişkenlik yok (sahibinin kararı).

## Dağılım (Dünyam, kara, alan ağırlıklı; 6 Aralık)

Sınıf eşikleri GAEZ'in uygunluk sınıfları (en yüksek ulaşılabilir verimin yüzdesi, GAEZ belgesi s. 128): çok uygun
80-100, uygun 60-80, orta 40-60, marjinal 20-40, çok marjinal 10-20; 10'un altı elverişsiz (ekin haritasında
"ekilmez"). Puan en uygun ekinin uygunluğu.

| sınıf | sulamalı | yalnız yağmur | 5 Aralık (sulamalı) |
|-|-|-|-|
| Elverişsiz (< 10) | 24.2 | 24.5 | 25.9 |
| Çok düşük (10-20) | 5.7 | 5.9 | 8.1 |
| Düşük (20-40) | 19.5 | 20.3 | 17.5 |
| Orta (40-60) | 22.8 | 22.9 | 19.0 |
| Yüksek (60-80) | 17.9 | 17.9 | 17.7 |
| Çok yüksek (80-100) | 8.1 | 6.9 | 10.2 |
| Buz | 1.7 | 1.7 | 1.7 |

Kara ortalaması 37.8 / 37.0. En uygun ekin (sulamalı, kara payı): buğday %34.6, mısır %18.6, çeltik %9.9, yulaf %3.2,
zeytin %2.4, sorgum %1.3, bakla ve bezelye %1.0, üzüm %0.9, arpa %0.7, nohut %0.6; elverişsiz %24. 5 Aralık'ta buğday
%23.5, patates %10.1, nohut %6.9, arpa %6.5, bakla ve bezelye %4.7, çeltik %4.3, manyok %3.4, mısır %1.1 idi: patates,
nohut ve manyok ağırlık eşitliği yüzünden, uygunluktaki küçük farklarla öne çıkıyordu; şimdi gözlenen tercihle
sıralanınca harita tahıllara toplandı. Arpanın düşmesi (%6.5 → %0.7) değerinin 2010 verisinden gelmesinin bedeli:
bugün arpanın yerini çoğu kurak bölgede buğday almış.

Koşu ~26 dk (3,0 milyon ince kara hücresi, iki varyant; çeltiğin set içi kovası döngüyü uzattı).

## Eski model (1 Ekim - 4 Aralık, artık kullanılmıyor)

Sahibinin sorusu ("verimlilik yalnız toprak türüyle belirlenmez") buradan cevaplanır. Yaşanabilirlikteki
gıda etkeninde toprak yalnız bir çarpandı; burada tarımın kendi dört etkeni var. Alan ağırlıklı yüzdeler.

### Etkenler (her biri 0-1)

| etken | ne ölçer | formül |
|---|---|---|
| Isı | büyüme sezonu, sıcak ay, kalıcı donmuş toprak | `ss(GDD5, 750, 1650) × (1 − ss(en sıcak ay, 38, 41)) × (1 − 1.0·ss(yıllık ort., −1, −9))` |
| Su | yağmurdan nem oranı, kurak ay, yıkanma | `ss(AET/PE, 0.16, 0.55) × (1 − 0.5·ss(kurak ay, 7, 12)) × (1 − 0.3·ss(yağış, 2500, 4500))` |
| Toprak | WRB türünün tarımsal sırası | `ss(verim, 0, 0.65)`; verim `yasam.TOPRAK_VERIM` (Çernozem 1, Acrisol 0.45 → 0.77) |
| Arazi | sürülebilirlik ve ekin sınırı | `(1 − ss(eğim, 60, 300)) × (1 − ss(yükseklik, 2500, 4500))` |

`ss` pürüzsüz basamak. Birleşim **karekök(en zayıf etken × dört etkenin geometrik ortalaması)**: ortalama
telafi etmez (derin toprak kuraklığı kapatmaz), saf minimum ise tek iyi etkeni yok sayardı. Kartta en
zayıf etken "Sınırlayan" diye yazılır.

İki varyant, ayarlarda iki seçenekli:
- **Nehirle sulamalı** (varsayılan): nehir ve göl kıyısında su eksiği kapanır (nehir erişimi
  `yasam.su_agirligi`, geniş ve yumuşak profil; kurak ay cezası da orada azalır).
- **Yalnız yağmur**: sulama yok. Nil ve Mezopotamya burada çöle düşer.

**Ayar (3 Aralık).** Isı, su ve toprak eşikleri gerçek Dünya'da gözlenen tarım alanı (Potapov vd. 2021) ve FAO/IIASA GAEZ v4 ile
bölgesel çapraz doğrulamayla ayarlandı (`gercek/uret/tarim_kalibre.py`, ayrıntı `gercek/README.md` "Tarım katmanı" ve DURUM.md; Gerçek
Dünya atlası `gercek-dunya` dalında). Eski değerler: ısı 800-2600, en sıcak ay 34, donma cezası 0.7; su 0.25-0.70, kurak ay 4-9; toprak
0.05-0.9. Eğim (60-300) ve yükseklik (2500-4500) eşiklerine dokunulmadı: Dünyam'ın kurgusal arazisine göre ayarlı (gerçek ETOPO için 150-800
gerekti). Sonra ham puan, GAEZ'in yağmurla uygunluk dağılımına tekdüze bir dönüşümle kalibre edilir (`tarim/tarim_donusum.json`, Dünya'nın
ham puan dağılımından türetildi; sıralama değişmez): puan ve sınıflar Gerçek Dünya atlasıyla aynı ölçekte, yani karşılaştırılabilir.
Etkisi: kara ortalaması 39 → 48, Çok yüksek %8 → %16, Yakutsk 14 → 0, Sahra ve Tibet 0, Ukrayna ve Çin ovası 100. Dürüst not: ayar gerçek
Dünya içindir; kurgusal Dünyam için doğrulanabilecek bir gözlem yok.

Sınıflar (puan): Elverişsiz 0, Çok düşük 15, Düşük 35, Orta 55, Yüksek 78, Çok yüksek 92, Buz. Eşikler seçimdir.

### Dağılım (kara, alan ağırlıklı)

| sınıf | sulamalı | yalnız yağmur |
|---|---|---|
| Elverişsiz | 21.2 | 21.2 |
| Çok düşük | 3.7 | 3.7 |
| Düşük | 7.9 | 8.3 |
| Orta | 32.7 | 34.0 |
| Yüksek | 9.4 | 10.5 |
| Çok yüksek | 23.4 | 20.5 |
| Buz | 1.9 | 1.9 |

Kara ortalaması 57.3 / 56.4. En zayıf halka payı: Isı %38, Toprak %35, Su %18, Arazi %9.

**Çok yüksek payı neden büyük:** %23.4'ün 14.8 puanı Fluvisol (alüvyon), yani Büyük Duvar'ın
güneyindeki önülke ovası; bu ova karanın %17.4'ü (Dünya'da Fluvisol ~%3) ve sahibinin isteğiyle
verimli (`TOPRAK.md`). Ovanın dışında çok yüksek payı %8.6; Dünya'da "çok uygun" kara ~%10-15.
Eşikle düşürmek ovayı cezalandırırdı, o yüzden eşik değişmedi.

### Dünya sağlaması

Kaba normallerle (ezbere; `yasam.DUNYA_ORNEKLERI`), sulamalı / yalnız yağmur:

| bölge | puan | beklenen |
|---|---|---|
| Po, Kuzey Çin, Paris | 100 / 100, 100 / 83, 95 / 95 | çok verimli: doğru |
| Ukrayna (Çernozem) | 91 / 82 | çok verimli: doğru |
| Ganj ovası | 100 / 81 | iki ürün, verimli: doğru |
| Nil, Mezopotamya | 100 / 1, 96 / 1 | yalnız nehirle: doğru (çıkış noktası) |
| Etiyopya yaylası | 92 | teff ve tahıl yaylası: doğru |
| Yunnan | 60 | teraslı pirinç, yıkanmış toprak: orta |
| Amazon (Oksisol) | 54 | fakir, yıkanmış toprak: düşük-orta sınırı |
| Kanada kalkanı | 16 | az tarım: doğru |
| Yakutsk | 14 | kalıcı donmuş toprak: çok düşük |
| Sahra, Tibet | 1, 0 | doğru |

### Düzeltmeler (1 Ekim)

- **Yakutsk 32 → 14:** kalıcı donmuş toprak ısı etkenine eklendi (yıllık ortalama −1 °C'de başlar,
  −9 °C'de %70 kesinti). Sıcak yaz GDD'yi doldursa da kök bölgesi ve drenaj kısıtlı.
- **Amazon 65 → 54, Yunnan 71 → 60:** toprak eşlemesi 0-0.8 yerine 0.05-0.9; yıkanmış tropik toprak
  (Acrisol, Ferralsol) daha belirgin sınırlıyor, Çernozem ve Luvisol değişmedi.

Düzeltilemeyen, kapsam dışı: gübre, makine, ekin türü ve yılda ürün sayısı modelde yok. Burada yalnız doğal elverişlilik var, gerçek verim değil.

### İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`yasam/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.

Tarım haritası 2 Aralık'tan beri sürekli puandır: `tarim.png` paletli, indeks = puan + 1, renkler viridis (sahibi seçti); sınıflar kart ve lejant payları için duruyor.
