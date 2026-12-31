# Hayvanlar

Yaşam bölümü → **Hayvanlar**. İki okuma: **Kaç tür** (Dünyam'ın kendi hayvanları, aşağıda) ve **Topluluklar** (§1).

## Dünyam'ın kendi hayvanları (24 Aralık)

Sahibi: "kastım dünyama özgün hayvanlar", örnek ekranlardan sonra "Onaylıyorum, atlasa eklemeye başla". 120 tür: 118 yaşayan,
2 sönen (dev ada kemirgeni, Plesiogulo). Kaynak sahibin `athinker24/goc-ve-evrim-simulasyonu` reposu: türün bedeni, 4 milyon
yıllık (bugün 5,65; aşağıda) göç tarihi, resmi. Tür adı vücut şablonudur, gerçek fosilin tarihi ve yeri değildir. Türlerin nerede yaşadığı
o repoda **bu atlasın** iklim, biyom ve arazisinden, bütün türlere aynı kuralla hesaplandı (`tools/atlas/faz_yayil.py`; dönemler
`atlas-faz-01..12.md`, `atlas-faz-13.md`, `-14`, `-15-17`); eski haritası ve iklimi kullanılmadı.

**17 dönem (28 Aralık; `donem.py`).** Sahibi atlasın bugününü insanın çağı yaptı: "Onaylıyorum, tarihleri kaydır ve insanı haritaya koy". Tür
reposunun "bugün"ü 12. dönemin sonuydu; burada 1,65 milyon yıl önce. Oradaki her tarih burada 1,65 milyon yıl eskir. 13-17. dönemlerde yeni ve
sönen tür yok; sahibinin varsayımıyla insan da kimseyi söndürmedi. Bugünkü yerler, sayı haritası ve besin zinciri değişmedi (bit bit denetlendi).
13-16. dönemin yerleri 12.'ninkiyle aynı ya da çok yakın, 17.'nin son buzulu daha sığ (−99 m).

| dosya | ne |
|---|---|
| `tur_al.py` | tür reposundan alır: metinler, tarih cümleleri (`OLAY`, dönem belgelerinden elle), yer maskeleri, resimler. Tür reposunun hesap çıktıları ister (`--yer`), yalnız tür değişince koşulur |
| `tur/turler.json`, `tur/yerler.npz` | alınan veri (izlenir; ızgara 888 × 678, ~11 km). Bu ikisi repoda olduğu için `tur.py` tek başına koşar |
| `tur.py` | `data/tur.json`, `hayvan_tur.png` (sayı haritası), `tur_bugun.bin`, `tur_kara.bin`, `tur/<id>.bin`; ~15 sn, sonra `ortak/sade.py` |
| `donem.py` | 17 dönemin adı, deniz düzeyi, hangi iklim koşusundan geldiği; bütün hayvan üreticileri okur |
| `iz.py` | yerler güncel mi: atlasın parmak izi (`python uretim/hayvan/iz.py`) |
| `deniz_al.py` | 23 deniz hayvanını tür reposundan alır: künye, tarih, besin zinciri, ölçü, yer maskeleri, resimler; yalnız tür ya da resim değişince |
| `tur/deniz.json`, `tur/deniz_yerler.npz` | alınan deniz verisi (izlenir; ızgara 1325 × 1038, 0,08°) |
| `deniz.py` | `data/deniz_bugun.bin`, `deniz_kara.bin` ve deniz türlerinin `tur/<id>.bin` dosyaları, avcı balinanın avlanma payı (`data/dolasim.png`'yi okur); `tur.py` çağırır |
| `gol_al.py` | 6 göl hayvanını tür reposundan alır (künye, tarih, geçmişteki göller, resimler); yalnız tür ya da resim değişince |
| `tur/gol.json`, `tur/gol_yerler.npz` | alınan göl verisi (izlenir) |
| `gol.py` | göl türlerinin bugünkü yeri (`data/su.json`'dan) ve `tur/<id>.bin` dosyaları; `tur.py` çağırır |
| `tur/kunye.txt` | 120 hayvanın yaşayışı, elle (`tur.py` okur) |
| `beslenme.py` | besin, av ve düşman kuralları (`tur.py` okur) |
| `tur_kesim.mjs`, `tur_kesim.py` | boy karşılaştırmasının resimleri ve ölçüleri (`tur/boy.json`); yalnız resim değişince. İlki npm paketi ister, repo dışında koşulur |
| `data/tur/<id>.webp`, `<id>-k.webp`, `<id>-s.webp` | resim (800 × 600), küçük resim (240 × 180), arka plansız hayvan (en çok 420 piksel) |

- **Sayı** yalnız tasarlanan 118 türü sayar; ekranda böyle yazar. "Hiç" orada hayvan olmadığı anlamına gelmez. En çok 20,
  karanın %3'ünde hiç, %22'sinde 1 ile 2, %8'inde 11 ve üstü.
- **Dönem haritası** dönemin en soğuk anını gösterir (17: son buzul, 20 bin yıl önce), "Bugün" bugünkü iklimi. Ayrı tür olmadan
  önceki dönemlerde atasının yeri çizilir, kartta "atası" yazar.
- **VARSAYIM:** buzul dipleri (−50 ile −60 m, 2,55 milyon yıldan sonra −95 ile −119 m; atlasın kendi buzu yalnız ~8 m'yi
  açıklıyor); açılan deniz tabanının iklimi en yakın karanınki; sekiz tür (Hexaprotodon, dev nehir timsahı, Euceratherium, pençeli
  yüksek tarayıcı, Hyaenodon, Dorcatherium, doğu Sivatherium'u, doğu kolobini) soğuk dönemi hesabın göstermediği küçük bir
  sığınakta atlattı (sahibinin kararı).
- Açılan tabandaki yer, tek hücrelik çizgiler çıkardığı için 7 × 7 hücrenin çoğunluğuyla düzeltilir; alanlar ham maskeden.
- **Boy** (sahibi: "4 ve 5 i de yap", "Asıl görsel hayvanın görseli olsun sonra kolay erişilebilir şekilde boyut seçeneği olsun"; resmin
  altındaki "Resim / Boyu" düğmesi): hayvan, arka planından ayrılmış resmiyle 170 cm'lik insanın yanında, aynı ölçekte. Ölçü tür
  künyesinden ya da resim tarifinden (aralığın ortası); beş türde yazılı değildi, kütleden TAHMİN edildi ve ekranda yazar (iki çöl
  sıçrayıcısı, dev ada kemirgeni, kısa yüzlü dev sırtlan, kuzey kemik dişli kuşu). Resimdeki karşılığı gözle okundu (~%5 hata).
- **Künye** (`tur/kunye.txt`; sahibi: "Uzun uzun açıklamalar yerine daha kompakt şekilde daha çok bilgi veren şeyler", "Sesi ve zayıf yanı iyi
  şeyler mesela bunlar hepsinde olsun"): etkin vakit, topluluk, yurt, avlanma ya da korunma, hız, ömür, yavru, ses, zayıf yan, ürkeklik ve insana
  tehlike (1 ile 5). Tür reposunda yazılı olan korundu; kalanı yaşayan benzer hayvanlardan TAHMİN, sesler tasarım; ekranda yazar.
  Homotherium sürü avcısı (eski faz belgeleri yalnız sayıyordu; tarif ve sahibinin onayı sürü).
- **Besin zinciri** (`beslenme.py`): GÖZLEM DEĞİL, ÇIKARIM; ekranda yazar. Besin ve erişilen yer (düz yer, yamaç, ağaç, su, yuva)
  elle; av ile avcı bugün aynı yerde yaşıyorsa (birinin yerinin en az %8'i) ve beden uyuyorsa eşleşir. Beden sınırları VARSAYIM,
  Owen-Smith ve Mills 2008 ile Carbone 1999'a yaslanır. Büyük etoburun alt sınırı kütlesinin onda biri; tür reposunun kural
  kitabındaki %45 sınırı vaşağa dev tavşanı, Huracan'a hiçbir avı bırakmadığı için kullanılmadı. Yırtıcıların birbirini avlaması yok.
- Haritadaki küçük hayvan resimleri 24 Aralık'ta sahibinin isteğiyle kaldırıldı ("Haritada kart çıkma işi kalksın"); geri konmaz.
- **"Yeni vardığı yer"** (göç haritası, `hayvan.js` `YENI`): türün (ayrılmadan önce atasının) önceki dönemlerin hiçbirinde
  14 hücre (~150 km) yakınında yaşamadığı yer. Eşik görüntü seçimi. Olayı yazılmamış dönemin cümlesi ("Yeri daraldı" gibi)
  haritadaki alandan çıkar.
- Atlasın iklimi, biyomu ya da arazisi değişirse yerler ESKİR: tür reposundaki hesap yeniden koşulmalı. `iz.py` (25 Aralık) atlasın
  parmak izini yerlerin alındığı günkü izle karşılaştırır; tutmuyorsa uygulama hayvan ekranlarında "yerleri eski" yazar, `tur.py`
  uyarır. Hesap yenilenmeden `turler.json`'daki `iz` elle değiştirilmez.
- Topluluğun "en belirgin türleri": toplulukta yaygın ve yurdunun çoğu orada olan dört tür (iki payın çarpımı).

### Deniz hayvanları (26 Aralık)

Sahibi: "Denizcilik önemli olacak evet. O zaman fazlardan deniz için d birşeyler yapalım", "Başka türler de ekleyelim ya. Deniz gibi bir
yere. Ahtapotumsular mesela", örnek ekranlardan sonra "Onaylıyorum, dala ekle". 23 tür: 12 memeli, 2 balık, 3 ahtapot, 2 kabuklu kafadan bacaklı, 1 sürüngen, 1
denizyıldızı akrabası, 2 eklem bacaklı. Yerleri tür reposunda bu atlasın deniz sıcaklığı, derinliği ve kıyısından hesaplandı; dönem
belgeleri orada (`atlas-deniz-faz-01..12.md`, `atlas-deniz-ek-tarih.md`).

- **VARSAYIM:** bütün sıcaklık ve derinlik sınırları; dar kıyı payı (dibe bağlı dört türde, 0,08° hücre türün dalış derinliğinden derinse
  onda biri sayılır, kıyı ayısında 11. dönemden sonra beşte biri); buzul dipleri (yukarıda).
- **Tasarım kararı** (hesaptan çıkmadı): kıyı ayısının 40 m'ye dalması, acı su balinasının tatlı suya dayanması, dev köpekbalığının
  küçülmesi, besin zinciri. Künyelerin çoğu yaşayan benzer hayvanlardan tahmin, sesler tasarım; ekranda yazar.
- Göç eden üç balinanın haritası **yazlığını** gösterir; kış sıcaklığı kışladığı yerdendir. Dört balık grubu (hamsi ve sardalya, ringa ve
  morina, orkinos, ırmağa giren balıklar) yalnız bugün için, yalnız kartta yazar.
- Çizilen yer bugünkü karanın içine iki hücre taşar: ince kıyı ile ızgara kıyısı arasında boşluk kalmasın. Alanlar ham maskeden.
- **Sınırlar:** hesap penceresi 52°B ile 54°D, 74°K ile 9°G; açık deniz türlerinin yeri dışarıda da sürer. Haritada
  kenar solar, kartta ve sayfada yazar, alan "en az" diye verilir (`kenar`; sahibi: "Bu kusurları düzelt"). "Kaç tür" haritası denizi
  boyamaz, sayı denize dokununca çıkar. Dev deniz kaplumbağasının son buzul haritasındaki ekvator boşluğu eşik etkisidir (yaz suyu
  19,9 °C, sınır 20 °C). Deniz buzu hesapta yok.
- **Dişli avcı balinanın avlanma payı** (`deniz.py`, `avlanma`; sahibi: "Bu kusurları düzelt"): tür reposu yerini yalnız 200 m'den derin suya
  kuruyor, bu yüzden sekiz avının dördüyle (yunus ve üç küçük balina) haritada ortak yeri yoktu. Yeri 13 dönemin hepsinde deniz içinden
  100 km kıyıya doğru genişler, 8 °C'den soğuk kış suyuna girmez. 100 km tür reposunun av denetimindeki pay (`deniz_ortusme.py`),
  **VARSAYIM**. Bugün 34,3 yerine 37,3 milyon km²; yerinde bulunduğu pay yunusta %49, batı balinasında %27, doğuda %28, acı su
  balinasında %52. Tür reposunun dönem belgelerindeki alanlar paysızdır. Yöntem sınaması: bugünkü derin su kuralı yeniden kurulunca 453.672
  hücrenin 8'i farklı çıktı.
- **Geçici resim:** Desmostylus ve dev deniz kaplumbağası; yeni resimleri gelince `deniz_al.py` yeniden koşulur.
- Deniz sıcaklığı, derinliği ya da kıyı değişirse bu yerler de ESKİR. `iz.py` kara iklimini, araziyi ve biyomu izler; yalnız deniz sıcaklığını ya da
  akıntıyı değiştiren bir işi YAKALAMAZ, elle hatırlanmalı.

### Göl hayvanları (26 Aralık)

Sahibi: "Nehir değil de göller için birşeyler yapılabilir", örnek ekranlardan sonra "Ekle". 6 tür: yüzen flamingo (tropik tuz gölü), keseli su avcısı,
uçamayan dalgıç kuş, boynuz kabuklu kaplumbağa (tropik tatlı göl), dev solungaçlı semender (Doğu gölü ve denize inen 1.420 km ırmağı), dev kuğu (yazın
kuzeyin 53 gölü, kışın adadaki göl). Geçmişteki göller tür reposunda bu atlasın su hesabıyla çözüldü (`atlas-gol-tarih.md`).

- Bugünkü yer her koşuda `data/su.json`'dan kurulur: göl ya da ırmak değişirse `tur.py` yeniden koşulur. Dört gölün yeri `gol.py` `YER`'de; kuğunun
  gölleri `gol.json` `yazlik` (kışın donan, en çok yedi ayı 0 °C altında).
- **VARSAYIM:** semenderin ırmağı 17 dönemde de bugünkü yatağında. Geçmiş göl alanları yaklaşık.
- **Tasarım kararı:** kaplumbağanın yumurtasını çürüyen saza gömmesi, kuğunun buzulda göçü bırakması, besin zinciri. Flamingonun ve kuğunun boyu kütleden tahmin.
- Kış ve yaz havanın sıcaklığıdır, suyun değil. "Kaç tür" haritası gölleri saymaz, sayı göle dokununca çıkar.

## Topluluk haritası

`uretim/hayvan/hayvan.py` üretir (`data/hayvan.png`, `hayvan_veri.png`, `hayvan.json`); `veri.yml` ÜRETMEZ, elle koşulur (`python uretim/hayvan/hayvan.py`, ~1 dk;
`uretim/bitki/_bitki.npz`, `uretim/su/_su.npz` ve `uretim/buzul/_iklim_bugun025.npz` hazır olmalı).

Harita hangi **tür topluluğunun** bu iklim ve araziyle uyuştuğunu gösterir. Kartta 24 Aralık'a kadar Dünya'dan tipik
hayvanlar vardı, yerlerine Dünyam'ın kendi türleri geçti. Yüzdeler alan ağırlıklı.

## 1. Topluluklar

Taban biyomdur (`uretim/bitki/bitki.py`, BIOME1). Üstüne iki yerel yaşam alanı biner:

- **Dağ:** yükseklik ≥ 2200 m ve yumuşatılmış eğim ≥ 120 (`toprak._egim`).
- **Sulak alan, nehir:** debi sınıfı ≥ 2 (≥ 200 m³/s) nehir yatağı bir hücre genişletilmiş ve göl
  kıyısı (1.5 hücre), 1200 m altında ve eğim < 80. Taslakta bütün nehirler alınınca karanın %17'si
  çıkıyordu; şimdi %7.

| topluluk | biyomlar | pay | Dünya'da tipik |
|---|---|---|---|
| Ilıman orman | ılık yaprak dökmeyen, ılıman yaprak döken, serin karışık, soğuk yaprak döken | 39.1 | kızıl geyik, yaban domuzu, boz ayı, kurt |
| Bozkır sürüleri | bozkır | 12.3 | yaban atı, saiga, bizon, step kartalı |
| Savan sürüleri | tropikal kuru orman ve savan, kurak çalılık, kuru ağaçlık | 10.3 | zebra, antilop, fil, aslan |
| Dağ | (yerel) | 9.3 | yaban keçisi, kar leoparı, yak |
| Maki | maki | 8.0 | yaban keçisi, kertenkele, kartal |
| Sulak alan, nehir | (yerel) | 7.2 | balıkçıl, flamingo, su samuru |
| Kuzey ormanı | tayga | 5.4 | sığın, kurt, vaşak, samur |
| Tropik orman | tropikal yağmur ve mevsimsel orman | 3.0 | primatlar, papağan, jaguar |
| Tundra göçmenleri | tundra | 2.8 | ren geyiği, kutup tilkisi, lemming |
| Buz | buz ve kutup çölü, buzul | 2.0 | (kıyıda fok) |
| Çöl | sıcak ve soğuk çöl | 0.4 | deve, çöl tilkisi, jerboa |

## 2. Tür zenginliği (24 Aralık'tan beri Dünyam'da gösterilmiyor)

Yerine "Kaç tür" haritası geçti; `hayvan_zengin.png` kalktı. Formül Gerçek Dünya atlasında kullanılıyor
(`gercek/uret`), `hayvan.json`'daki sınıflar ve `hayvan_veri.png` G, B kanalları duruyor.

Kaba ölçekte en iyi açıklayıcı su-enerji dengesi: gerçek buharlaşma (AET) ve birincil üretim; sıcak
bölgelerde su, soğukta enerji sınırlar (Hawkins vd. 2003, Ecology). Dağlık, parçalı arazi türleşmeyi
artırır (Rahbek vd. 2019, Science).

    R = ss(AET, 50, 1200)^0.6 × (0.35 + 0.65 ss(T, −8, 18)) × (1 + 0.45 ss(yükseklik std, 50, 700 m)) × (1 + 0.15 sulak) / 1.3

Yükseklik std 7×7 hücrelik pencerede. Sınıf eşikleri 0,30 / 0,77 / 0,82 / 0,92 (18 Aralık; aşağıda): çok düşük %58,6,
düşük %35,7, orta %3,1, yüksek %0,6, çok yüksek %0,1, buz %1,9 (alan ağırlıklı, ince ızgara). Önce 0,2 adımla yüksek ve çok
yüksek %18,6'ydı.

Dünya sağlaması (kaba normaller, `hayvan.py` → `DUNYA`): Ekvador And yamacı 1.00, Himalaya eteği 1.00,
Amazon 0.83, Kongo 0.82, Serengeti 0.55, Akdeniz 0.48, Orta Avrupa 0.34, Kazak bozkırı 0.15, Yakutsk
0.03, Kuzey Kanada tundrası 0.03, Sahra 0.00. Sıralama gözlenen küresel desene uyuyor (And ve Himalaya
eteği dünyanın sıcak noktaları, Avrupa tropiklerin çok gerisinde).

## Sınırlar

- Topluluklar biyomdan türetildiği için biyom sınırları keskin; gerçekte geçiş kuşakları var.
- Ada etkisi (izole adada az tür, endemizm) ve göç engelleri (Büyük Duvar gibi) yok.
- "Kaç tür" gerçek sayıdır ama yalnız tasarlanan 118 türü sayar. Göreli endeks olan eski "Tür zenginliği" artık yalnız Gerçek Dünya
  atlasında (§2).
- Topluluk haritasında deniz yok; denizin kendi türleri "Deniz hayvanları" bölümünde.

## İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`uretim/ortak/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.

## Sulak alan kuralı GLWD ile (8 Aralık, `bitki-duzeltme`)

Gerçek Dünya'da önce RESOLVE'un sel basan otlaklarıyla karşılaştırılmıştı; o bir sulak alan haritası değil. Global Lakes and
Wetlands Database v2 (Lehner vd. 2025, 33 sınıf, ~500 m; taşkın ovası, göl kıyısı, bataklık, delta, mangrov, tuzlu bataklık
sayıldı; turbalık, geçici sulak alan, tuz düzlüğü, çeltik sayılmadı) ile: pikselin yarısından çoğu sulak alan olan yer karanın
%5,5'i. Gözlenen sulak alan en çok çok düz arazide (eğim < 5: %22), 100 m altında (%18) ve büyük nehre 5 km'de (%21).
Kural: büyük nehir ya da göl kıyısında eğim < 20 (önce 80) ve < 1200 m, YA DA eğim < 5 ve < 100 m ova (`SULAK_*`).
GLWD ile kesişim / birleşim %10,3 → %17,1, sulak alan payı %4,3 → 5,3 (gözlem 5,5). RESOLVE topluluk uyumu 0,3 puan düştü.
Dünyam: sulak alan topluluğu %6,6 → 5,6; Tuzak Çanağı'nda %12 → %10, bozkır sürüleri %37 → %38.

Zenginlik sınıf eşikleri (18 Aralık, sahibi iki haritayı yan yana görüp seçti: "B: Dünya'ya ayarlı"): formül gerçek Dünya'da
tür sayılarının sırasını iyi veriyor (Spearman 0,86), ama 0,2 adımla sınıflar fazla yüksekti (yüksek ve çok yüksek %32, gözlem
%6). Eşikler gözlenen sınıf paylarına ayarlandı: 0,30 / 0,77 / 0,82 / 0,92 (`ZENGIN_ESIK`). Gerçek Dünya'da sınıf uyumu %51,1 →
%63,9 (z3, |enlem| < 70°, buz hariç, alan ağırlıklı; `yasam_kiyas.py` maskesiyle hesaplanan öneri %65). Dünyam'da yüksek ve çok
yüksek %18,6 → %0,7: Dünyam'ın kıtası ılıman ve kuzey ağırlıklı, Dünya'nın zengin yerleri tropik yağmur ormanı. Gözlem tarafı
0,2 adımla kalır (`gercek/uret/yasam_gozlem.py` `GOZLEM_ESIK`).

## Renkler (9 Aralık)

Sahibi bütün sınıflı katmanlar için: "Hiç biri güzel gözükmüyor. Okunabilir de değil"; araştırma ve plan
`belge/arastirma/KATMAN_TASARIMI.md`. 3. aşamada görselle seçtiği "Yeni paleti al": biyom, örtü yapısı ve hayvan topluluğu
Görünüm'ün doğal renk ailelerinde; aynı ailedeki sınıflar yakın tonlarda (`*_RENK` sözlükleri). Tür zenginliğinin renk
geçişi değişmedi (sahibi: "Şimdiki").
