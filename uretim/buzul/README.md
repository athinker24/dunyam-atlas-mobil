# BUZUL — Dünyam'ın buzul geçmişi

Tektonikten sonraki katman. Göller ve nehirler bunun üstüne kurulacak.
Sahibi araziyi çizerken buzul düşünmedi ("oluyorsa sıkıntı yok"): buradaki
her şey motorun iklimi ve arazi hesabından türetildi, elle konmadı.
Başka bir oturum ya da yapay zekâ için kısa okuma bu dosya; sayılar
`uretim/buzul/izler.json`'da (makine için), haritalar `uretim/buzul/*.png`.

## Kıta buzu (7 Aralık; sahibi: "kıta buzu olsun", sonra "önerini yap")

27 Eylül kararı ("ovalarda kıta buz örtüsü yok") **geçersiz**. Kış girdabı k 16 (6 Aralık, `dunyam.json` → `_kis_girdabi`)
kuzeye kış karı taşıyınca buzul doruğunda örtü kendiliğinden kuruluyor; tohum ya da soğuk başlangıç yok.
`uretim/buzul/kita_buzu.py` (buzul.py'nin SIA'sı, yükseklik ve kütle dengesi geri beslemesiyle zaman içinde; ~0,53° kaba ızgara,
kontrol senaryosu: buzul doruğu iklimi 25 bin yıl, sıfırdan) doruğun buz kalınlığını `uretim/buzul/kita_doruk.npz`'e yazar
(git'te). `izler.py` buzul çağının kütle dengesini ve akış yönünü bu örtünün yüzeyinden (yatak + buz) hesaplar;
örtünün ucunu ince arazide buz dilleri çizer (kaba kenar yarım kaba hücre Gauss, 30 m altı yok).

| | dağ buzulu (eski main) | kıta buzu, k 16 (`kita-buzu`) | kıta buzu, rüzgâr ayarı (`deney-ruzgar`) | rüzgâr ayarı + iki jirli akıntı (`akinti-iki-jir`, 7 Aralık) | + muson 0,4 (`col-kusagi`) | + fırtına kapalı (`col-kusagi`) |
|---|---|---|---|---|---|---|
| buzul doruğunda kara buzu | %6,0 | %11,4 (kaba modelde %10,8) | %6,4 (kaba %5,5) | %5,5 (kaba %4,7) | %7,1 | %8,8 |
| 50°K kuzeyi | %19 | ~%36 | ~%20 | ~%16 | | |
| büyük buzul dili (≥300 km²) | 521 | 1037 | 697 | 558 | 545 | 612 |
| moren seti gölü adayı | 133 | 161 | 115 | 103 | 115 | 110 |
| fiyort | 25 | 51 | 32 | 17 | 16 | 21 |
| bugünkü dağ buzu | %3,0 | %3,0 | %1,5 | %1,5 | %1,5 | %1,7 |

`deney-ruzgar` (DENEME): rüzgâr ve nem bütçesi gerçek Dünya'ya göre yeniden ayarlanınca (`dunyam.json` → `_ruzgar_ayari`,
`eddy_baro_k` 16 → 6) buzul çağının kuzey kışı kurudu (40-50°K Kasım-Mart 143 → 93 mm) ve örtü yarıya indi; yalnız
Mor ve kuzey dağlarının üstünde kalıyor. İki jirli akıntıda (kuzeybatı kıyısına sıcak akıntı)
örtü biraz daha küçük; kaba modelde doruk 1,76 → 1,50 milyon km². Aşağıdaki paragrafın sayıları k 16 koşusundandır; bu ayarda doruktan bugünkü
iklimle kalan (seçilmeyen) örtü kaba modelde %8,4 yerine %4,4 (iki jirle %3,8), "buzsuz başlarsa" koşusu yinelenmedi.

**Bugünkü buz** dağ buzulu yaklaşığından (bugünkü iklim, çıplak arazinin kütle dengesi): karanın %3,0'ı; kıta buzu modelinin
"bugünkü iklim, buzsuz başlarsa" sonucuyla (%3,2) aynı. Kıta buzu modelinde doruktan bugünkü iklimle erime karanın %8,3'ünde
DURUYOR (30 bin yıl koşuldu, 12 bin yıldan sonra değişmiyor; dağların üstünde, yatak ortalama 2.000 m, buz ortalama 1.340 m,
toplam 2,6 milyon km²). Bu kalıcı kol **seçilmedi**: modelde izostazi yok (buzun yükü yatağı çökertir, yüzey alçalır, örtü
kararsızlaşır) ve bugünkü iklim sabit (Holosen'in başındaki yörünge kaynaklı yaz ısınması yok; Kordilyera buz örtüsü aynı
enlemde, dağlar üstünde, tamamen eridi). Seçilseydi bugünkü iklimin, Köppen'in, suyun ve bitki örtüsünün buzla yeniden
kurulması gerekirdi. Ayrıntı `belge/arastirma/GORUNUM.md` (gorunum-arastirma dalı).

Yeniden üretmek: `python uretim/buzul/kita_buzu.py` (KITA_SEN=kontrol; ~30-60 dk) → `python uretim/buzul/izler.py` →
`(cd uretim/buzul && python izler_ciz.py)` → uretim/su/README.md'deki su zinciri → bitki, toprak, tarım, hayvan.

## Karar (27 Eylül)

| ne | değer | neden |
|---|---|---|
| buzul çağı soğuması | −6 °C (deniz seviyesi küresel ortalama) | Dünya'nın son buzul maksimumu −6.1 °C (Tierney vd. 2020, Nature 584) |
| eksen eğikliği, buzul çağında | 22° (bugün 28°) | yazları serinleten Milankoviç tetikleyicisi; −6 °C tek başına buzu %4.9'da bırakıyor, 22° ile %6.7 |
| deniz seviyesi, buzul çağında | −120 m | Dünya'nın son buzul maksimumu |
| ovalarda kıta buz örtüsü | ~~yok~~ **var (7 Aralık, yukarı bak)** | 27 Eylül'de motorun kurallarıyla çıkmıyordu; kış girdabından sonra çıkıyor |

Seçenekler (görsel 9 Aralık'ta silindi; `ciz.py` yeniden çizer, `gorsel/`'e): bugün, −6 °C, −6 °C + 22°, −8 °C.

## Neden yalnız dağ buzulu

Kar çizgisi (yıllık kütle dengesinin sıfır olduğu yükseklik) çok yüksek:

| enlem | bugün | buzul çağı |
|---|---|---|
| 60°K | 2.110 m | 1.150 m |
| 55°K | 3.340 m | 2.080 m |
| 50°K | 4.140 m | 2.790 m |
| 45°K | 4.850 m | 3.280 m |
| 35°K | 4.710 m | 3.420 m |
| 0° | 4.870 m | 3.900 m |

Dünya'da Alpler'de (46°K) bugün ~2.900 m. İki sebep: 28°'lik eğiklik
yazları ısıtıyor, ve kuzey ovaları çok kurak (55°K'de yılda 220-300 mm).
Kar yağmayan yerde buz birikmez. Sonuç Sibirya ya da Orta Asya'nın son
buzul çağına benzer: dağlar buzla dolu, ovalar kuru ve soğuk bozkır.

## Buz ne kadardı

- Buzul çağı doruğunda karanın **%6.7**'si buz (alan ağırlıklı), bugün **%2.2**.
- En büyük buzullar: Duvar'ın güney yüzü (47.600 km², 470 km boyunda,
  2.800 m kalınlığa kadar; bugünkü Patagonya buz alanlarının birkaç katı),
  2 (45.700 km²), 1 (18.000 km²). 300 km² üstü 684 buzul dili.
- Bugün hâlâ buzla örtülü: Duvar'ın yüksek kesimi, 1, 2 ve 5'in tepeleri.

## Bıraktığı izler (`gorsel/buzul_haritasi.png`, yakını `gorsel/buzul_kuzey.png`)

- **Moren seti gölleri** (Garda, Como, Maggiore türü): büyük vadi
  buzullarının dilinde, oluğun ağzında. 172 aday: 26 büyük (besleyen buzul
  ≥ 10.000 km²), 58 orta, 88 küçük. Büyüklerin 21'i Duvar'ın iki yüzünde (4'ü kuzey yüzde plato kenarında), 3'ü 2'de, 2'si 1'de. Duvar'ın
  **güney** yüzündekiler 500-900 m'de, güneydeki ovaya açılıyor: İtalyan
  gölleri ile Po ovasının birebir karşılığı. **Kuzey** yüzündekiler plato
  kenarında 1.000-2.000 m'de; plato kurak, bunların bir kısmı çıkışsız ve
  tuzlu olabilir. Hangisinin su tuttuğu göl/nehir aşamasında su dengesiyle
  belirlenecek.
- **Fiyortlar:** 12, hepsi kuzey kıyısında: 2'nin kıyısında 8 (F1-3, F5-7,
  F10-11), 1'in çevresinde 4 (F4, F8, F9, F12). 1'in batısındaki uzun dar
  körfez (F4) bir fiyort olarak okunuyor.
- **Sirkler:** ~3.000 hücre, en çok Duvar (849), 5 (532), 2 (342), 1 (340),
  4 (309). Bugün buzsuz olanlar sirk gölü (tarn) adayı.
- **U vadileri:** buzlu vadilerin hepsi; kazıma şiddeti buz hızının
  karesiyle ölçeklendi (Herman vd. 2015), en güçlüsü Duvar'ın güney yüzü.
- **4 (Alp benzeri):** ~11°K'de kaldığı için buzul çağında bile küçük
  vadi buzulları var, büyük göl yok (1 orta, 1 küçük aday). Gerçek Alpler
  46°K'de.
- 6, 7, 8, 10, 11, takımada ve güneydeki alt kıta: buzul yok denecek kadar az.

## Zaman çizelgesi (tasarım, tektonikle bağlı)

1. **~3 milyon yıl önce:** Duvar ve 1 çarpışmayla 5.000 m'yi aşınca
   kar çizgisinin üstüne çıktı; ilk dağ buzulları.
2. **Buzul döngüleri:** eğiklik 22° ile 28° arasında salınıyor (Dünya'da
   22.1°-24.5°, 41 bin yıllık); düşük eğiklikte buzul çağı, yüksekte buzul
   arası. Her döngü vadileri biraz daha derinleştirdi.
3. **Son buzul doruğu, ~20 bin yıl önce:** yukarıdaki harita. Deniz 120 m
   aşağıda; kuzey kıyısında sahanlık kara.
4. **18-11 bin yıl önce, erime:** diller geri çekildi, moren setlerinin
   arkasında göller doldu; deniz yükseldi ve buzun oyduğu kıyı olukları
   fiyort oldu.
5. **Bugün:** eğiklik 28°, buzul arası. Buz yalnız en yüksek dağlarda.

## Yöntem ve sınırlar

- İklim: motorun kendisi (`uretim/buzul/iklim_kos.py`), 0.5 derecede,
  soğutulmuş / eğikliği değişmiş / deniz seviyesi düşmüş dünyada koşuldu.
  Kaynak araziye (~0.088°) 5.2 K/km lapse ile indirildi.
- Kütle dengesi (`uretim/buzul/buzul.py`): PDD, σ = 5 K (Reeh 1991); kar payı
  −2..+4 °C arası (uygulamanın kar kovasıyla aynı eşikler); erime kar 3,
  buz 8 mm uretim/su/K/gün; eriyen karın %60'ı yeniden donar.
- Buz (`uretim/buzul/akis.py`): dengeli hâl akı yönlendirmesi. Kütle dengesi D8
  akış yönünde aşağı toplanır, akı sıfıra inince buzul biter; kalınlık
  SIA'nın dengeli akı bağıntısından. Tam SIA (`buzul.py`) 7000 m'lik dik
  dağlarda adımı çok küçülttüğü için kullanılmadı. Sınırlar: buz yüzeyinin
  yükselmesinin kütle dengesine geri beslemesi yok (bu arazide dağ buzulu
  için küçük), buz yanlara yayılmıyor (piedmont lobları dar), buz rafı yok.
- İzler: `uretim/buzul/izler.py`; D8 bir buz alanını birçok dile böldüğü için
  80 km içindeki göller ve fiyortlar birleştirildi. Göllerin yalnız YERİ ve
  TÜRÜ belli; su tutup tutmadığı, derinlik ve kıyı çizgisi göl aşamasında.

Yeniden üretmek (~4 dk):

```bash
python uretim/buzul/iklim_kos.py --res 0.5 --cikti uretim/buzul/_iklim_bugun.npz
python uretim/buzul/iklim_kos.py --res 0.5 --dT -6 --deniz -120 --egiklik 22 --cikti uretim/buzul/_iklim_6e22.npz
python uretim/buzul/izler.py && (cd uretim/buzul && python izler_ciz.py)
```

## Kıta buzunun yayılımı (6 Aralık, deney)

`uretim/buzul/kita_buzu.py` → `uretim/buzul/gorsel/kita_buzu.png`. Buzul geçmişinin kütle dengesi ve sığ buz akışı (`uretim/buzul/buzul.py`; PDD,
Glen yasası) olduğu gibi; buzul doruğu iklimi -6 °C ve eğiklik 22° (`_iklim_6e22.npz`), deniz -120 m. Izgara hız için
~0,53° (0,18°'de 62 bin yıl 6 saati aşıyordu).

**Neden kendiliğinden çıkmıyor:** kuzey ovaları (55-66°K, <800 m) buzul doruğunda yılda ~240 mm yağış alıyor, en sıcak
ay ~2,5 °C; çıplak ovada kütle dengesi medyanı -2,4 m/yıl. Ama üstünde 1 km buz olsa yüzeyin %61'inde, 2 km olsa %92'sinde
denge artı. Yani buz örtüsü iki kararlı: kurulursa kendini taşır, sıfırdan kurulamaz (yükseklik ve kütle dengesi geri
beslemesi). Dünya'nın büyük örtüleri de tek bir doruğun değil birkaç döngünün ürünü.

**Senaryolar (gezegen çapında kurallar; bölgeye özel değil):**

| senaryo | kural | buzul doruğunda kara buzu | bugün kalan |
|---|---|---|---|
| kontrol | buzul doruğu iklimi, sıfırdan | %5,0 | %3,1 |
| soğuk başlangıç -2 / -3 / -4 / -6 K | 15 bin yıl daha soğuk evre (yağış %7/K az), sonra doruk | %8,4 / 10,4 / 13,2 / 15,4 | %3,7-5,7 |
| tohum 1 km | önceki döngülerden kalan 1 km buz, sonra doruk | %12,7 | %5,1 |
| tohum 2 km | önceki döngülerden kalan 2 km buz, sonra doruk | %19,6 | %6,0 |

Doruk evresinin sonunda alanlar oturmuş (son bin yılda değişim < %1). Hiçbir senaryoda Ak Kalkan'ın içi ve Tuzak Çanağı
buzla örtülmüyor: kuru ve yazı sıcak. Buz kuzey kıyısını, 2'nin Çanak Sıraları'nın kuzeyindeki ovalarını ve Boz Kalkan'ı,
1'in kuzeybatı ucunu ve dağ kuşaklarını tutuyor. "Tohum 2 km" hikâyedeki "kuzey kıyılarında buz örtüsü"ne en yakın olanı.

**Değerlendirme (sahibi: "kuralları bozup şişirmeye girer mi"):** kontrol temiz. "Tohum" senaryoları şişirme: sonucu
serbest bir sayı belirliyor (1 km → %12,7, 2 km → %19,6) ve başlangıç durumu fiziksel değil (tropikler dahil her yer 2 km buz).
Bölgeye özel değil ama istenen yayılımı elde etmek için çevrilebilen bir düğme. Soğuk başlangıç -4 ve -6 K da şişirme: buzul
doruğundan (-6 K) daha soğuk bir başlangıç (-10, -12 K) demek; üstelik yörünge kaynaklı soğuma yaz mevsimine düşer, burada
bütün yıla eşit uygulandı. -2/-3 K savunulabilir ama büyüklüğü Dünyam'ın yörüngesinden türetilmedi (motorda devinme ve
dışmerkezlik yok). Dürüst sonuç: bugünkü motorla kıta buzu çıkmıyor. Ya kurgu kararı olarak, bedeli yazılarak alınır
(akıntılar gibi elle tanımlı bir dosya), ya da fiziksel yoldan aranır: (1) eğiklik döngüleriyle, yalnız yaz soğumasıyla çok
döngülü benzetim; (2) motorun bilinen kusuru (CLAUDE.md §8: kış yağışı kıta içine ulaşmıyor) gerçek Dünya doğrulamasıyla
düzeltilirse kuzeye daha çok kar düşer; bu her yeri etkiler (bozkır dahil).

**Sınırlar:** kaba ızgara; erime 8 bin yıl ve sonunda %3-6 buz kalıyor (sıfırdan bugünkü iklimle buzul geçmişinin bulduğu
%2,2'den fazla): seçilen senaryo ince ızgarada ve daha uzun erimeyle yeniden koşulmalı. Buz-albedo geri beslemesi
modelde yok (bilerek; Dünya doğrulamasında kendini besleyen döngü).

