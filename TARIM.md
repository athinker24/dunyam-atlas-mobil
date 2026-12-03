# Tarımsal verimlilik

Arazi sekmesi → **Tarım**. `tarim/tarim.py` üretir (`data/tarim*.png`, `tarim.json`); `veri.yml`
ÜRETMEZ, elle koşulur (`python tarim/tarim.py`, ~1 dk; `bitki/_bitki.npz`, `toprak/_toprak.npz`,
`su/_su.npz` ve `buzul/_iklim_bugun025.npz` hazır olmalı).

Sahibinin sorusu ("verimlilik yalnız toprak türüyle belirlenmez") buradan cevaplanır. Yaşanabilirlikteki
gıda etkeninde toprak yalnız bir çarpandı; burada tarımın kendi dört etkeni var. Alan ağırlıklı yüzdeler.

## Etkenler (her biri 0-1)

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

## Dağılım (kara, alan ağırlıklı)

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

## Dünya sağlaması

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

## Düzeltmeler (1 Ekim)

- **Yakutsk 32 → 14:** kalıcı donmuş toprak ısı etkenine eklendi (yıllık ortalama −1 °C'de başlar,
  −9 °C'de %70 kesinti). Sıcak yaz GDD'yi doldursa da kök bölgesi ve drenaj kısıtlı.
- **Amazon 65 → 54, Yunnan 71 → 60:** toprak eşlemesi 0-0.8 yerine 0.05-0.9; yıkanmış tropik toprak
  (Acrisol, Ferralsol) daha belirgin sınırlıyor, Çernozem ve Luvisol değişmedi.

Düzeltilemeyen, kapsam dışı: gübre, makine, ekin türü ve yılda ürün sayısı modelde yok. Burada yalnız doğal elverişlilik var, gerçek verim değil.

## İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`yasam/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.

Tarım haritası 2 Aralık'tan beri sürekli puandır: `tarim.png` paletli, indeks = puan + 1, renkler viridis (sahibi seçti); sınıflar kart ve lejant payları için duruyor.
