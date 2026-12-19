# Doğal tehlikeler katmanı: araştırma ve plan (18 Aralık 2026)

Sahibi: "Eklenilecek işe yarar başka bir katman" sorusuna verilen seçeneklerden "3 mantıklı" (doğal tehlikeler), sonra:
bileşenler "Deprem ve volkan, Tsunami, Tropik fırtına, Taşkın ve heyelan, Toprak kayması, sel, yangın, çığ, fırtına gibi şeyler
de olsun isterim"; görünüm "İkisi de" (birleşik harita ve tek tek tehlikeler); Gerçek Dünya "Evet, kurallar orada ayarlansın".

Bu belge yöntem önerisidir. Uygulanan bileşenlerin yöntemi ve sayıları `uretim/tehlike/README.md`'de (19 Aralık: on tehlikenin hepsi; NASA heyelan kataloğu ve ERA5 erişilemediği için heyelan makalenin sınıf paylarına, fırtına NCEP rüzgârına ayarlandı, çığ ve ani sel gözlemsiz). Sahibinin kalıcı istekleri geçerli: her kural gezegen çapında (bölgeye özel kural
yok), gerçek Dünya'da ayarlanır, paylar alan ağırlıklı, seçenekler görselle sorulur.

## 1. Ölçek ve tanım

Her tehlike için tek bir göreli sınıf: 0 yok, 1 çok düşük … 5 çok yüksek. Sınıf, aynı bölgede bir insan ömründe (yaklaşık
50 yıl) o olayın zarar verici biçimde yaşanma olasılığını kabaca sıralar; mutlak olasılık iddiası yok. Eşikler her tehlikede
gerçek Dünya gözleminin sınıf paylarına ayarlanır (tür zenginliğinde 18 Aralık'ta yapılan gibi): model Dünya'ya koşulup
gözlemle aynı paylara getirilir, sonra aynı eşikler Dünyam'a uygulanır.

Birleşik harita: her hücrede en yüksek sınıflı tehlike renkle (aile rengi), sınıf tonla; eşitlikte sıra deprem, tsunami,
volkan, tropik fırtına, taşkın, sel, heyelan, çığ, yangın, fırtına. Kartta bütün tehlikeler sınıflarıyla sıralı.

## 2. Bileşenler

Her bileşende: Dünyam'daki girdi, kural taslağı, gerçek Dünya gözlemi (sınama ve ayar), bilinen zayıflık.

### 2.1 Deprem
- **Girdi:** tektonik katman (`uretim/tektonik/levhalar.json`, `sinirlar.geojson`): sınır adımları, Bird sınıfı (SUB, CCB,
  OCB, CRB, CTF, OTF, OSR), göreli hız.
- **Kural:** sığ deprem üretimi sınır türü ve göreli hızla orantılı, sınırdan uzaklıkla azalır. Yöntemin dayanağı Bird ve
  Kagan (2004): sığ depremlerin %95'i yedi tektonik ortamdan birine düşer, her ortamın kendi kuşak genişliği, köşe büyüklüğü
  ve sismik bağlanması var; dalma ve kıta çarpışmasında bağlanma yüksek, okyanus sırtında düşük. GEAR1 (Bird vd. 2015)
  aynı fikri jeodezik deformasyon hızı haritasıyla (GSRM 2.1) kurar; atlasta bunun yerine levha modelinin sınır hızı
  kullanılır. Dalma zonlarında sismisite hızla doğrusal değil (Bird vd. 2009): katsayı ve üs gerçek Dünya'da ayarlanır.
- **Gözlem:** GEM Küresel Deprem Tehlike Haritası v2023.1 (Zenodo 10.5281/zenodo.8409647): 475 yıllık tekrar süresinde
  kaya zeminde en büyük yer ivmesi, ~6 km noktalardan ara değer; lisans CC BY-NC-SA 4.0.
- **Zayıflık:** GEAR1'in katalog yarısı (geçmiş depremlerin yumuşatılması) Dünyam'da kurulamaz, yalnız tektonik yarı kalır;
  CSEP'in ileriye dönük sınamasında tektonik tahminler depremleri fazla dar kuşaklara toplamıştı. Levha içi depremler
  (eski dikişler, yarıklar) yalnız kıta yarığı ve sınır kuşağıyla gelir.

### 2.2 Volkan
- **Girdi:** yay kuşakları (`data/tektonik.json` kuşaklar), kıta yarıkları, sıcak noktalar (`tarih.json`, Kızıl Basamaklar
  gibi genç taşkın bazaltları), kaya katmanının genç volkanik illeri.
- **Kural:** yay cephesi dalan levhanın ~100 km derinliğe indiği yerin üstünde: Syracuse ve Abers (2006) yay altı levha
  derinliğini 65 ile 130 km arasında ölçtü; Syracuse vd. (2010) derlemesinde yay ile hendek arası ortalama 240 km (sapma
  62 km). Atlasın yay kuşağı (CEPHE_KM 150, KUSAK_KM 280) bununla tutarlı; tehlike yay cephesinden geri yaya doğru azalır,
  yarıklarda ve okyanus ortası adalarında ayrı.
- **Gözlem:** Smithsonian Küresel Volkanizma Programı, son 11.700 yılda etkin volkanlar listesi.
- **Zayıflık:** tek tek volkan yerini model bilmez; tehlike kuşak olarak verilir. Volkan küllerinin rüzgârla taşınması yok.

### 2.3 Tsunami
- **Girdi:** dalma ve çarpışma sınırları (deprem kaynağı), deniz derinliği (`data/derinlik.png`), kıyı yüksekliği.
- **Kural:** kaynak, deprem bileşeninin dalma kesimleri; dalga hendeğe bakan kıyılara açık deniz yoluyla ulaşır (kaynaktan
  görüş hattı, uzaklıkla azalma), alçak kıyıda (ör. 10 m altı, kıyıdan birkaç km) tehlike. Davies vd. (2018) küresel
  olasılıklı tsunami tehlikesinde en yüksek değerleri Pasifik çevresinde, özellikle Japonya'nın doğu ve Güney Amerika'nın
  batı kıyısında buldu; kaynakların %80'i deprem.
- **Gözlem:** Davies vd. (2018) kıyı noktası tehlike eğrileri (Geoscience Australia) ya da NOAA NCEI tarihsel tsunami
  kayıtları.
- **Zayıflık:** heyelan ve volkan kaynaklı tsunamiler yok; kıyı biçiminin dalgayı büyütmesi kaba.

### 2.4 Tropik fırtına
- **Girdi:** aylık deniz yüzeyi sıcaklığı ve yüzey rüzgârı (`data/dolasim.png`, `uretim/iklim/uret.py`).
- **Kural:** doğum alanı Gray'in (1968) koşullarından motorun bildikleri: deniz yüzeyi ~26 °C üstü (kaynaklar 26 ile 26,5
  arası veriyor), ekvatordan en az ~5° uzak. Fırtına doğum alanından alize rüzgârıyla batıya, sonra kutba doğru taşınır;
  karaya çıktığı kıyıda en yüksek, iç kesimde birkaç yüz km'de söner.
- **Gözlem:** IBTrACS v4 (Knapp vd. 2010), bütün havzaların fırtına izleri.
- **Zayıflık (en zayıf bileşen):** motor bir genel dolaşım modeli değil; dikey rüzgâr kesmesi, orta troposfer nemi ve
  girdaplanma (Gray'in öbür koşulları, Emanuel ve Nolan 2004 GPI'sinin terimleri) hesaplanmıyor. Sonuç ancak kaba bir kuşak.

### 2.5 Orta enlem fırtınası
- **Girdi:** yüzey rüzgârı, sıcaklık eğimi (enlem boyunca), deniz ve kara dağılımı.
- **Kural:** fırtına yolları okyanus üstünde, sıcaklık eğiminin en dik olduğu kuşakta, batı rüzgârlarının kutup yanında
  (Avrupa fırtınaları jetin kutup tarafında oluşuyor); batı kıyılarında en güçlü, kıta içine doğru azalır.
- **Gözlem:** ERA5 yeniden analizinde yıllık en büyük rüzgâr hamlesi (ör. 10 m'de 20 yıllık hamle).
- **Zayıflık:** fırtına yolu ile sıcaklık eğimi ilişkisi basit değil (literatür bunu açıkça söylüyor); kural kaba.

### 2.6 Nehir taşkını
- **Girdi:** su zinciri (`uretim/su/`: akım, nehir ağı, rejim), ince yükseklik.
- **Kural:** büyük nehrin yanında, nehir seviyesinin birkaç metre üstüne kadar alçak ova (nehre göre yükseklik); akımın
  mevsimselliği (rejim) ve kar erimesi tehlikeyi büyütür. Hayvan katmanındaki sulak alan kuralı (GLWD v2 ile ayarlı) aynı
  tür bir ölçü.
- **Gözlem:** JRC/GloFAS küresel nehir taşkın haritaları v2.1 (Baugh vd. 2024; 10 ile 500 yıllık, ~90 m), ya da Dottori vd.
  (2016) 100 yıllık harita (~1 km).

### 2.7 Ani sel
- **Girdi:** yağış (aylık ve yoğunluk göstergesi olarak en yağışlı ay), eğim, havza büyüklüğü (su zincirinden), kaya ve
  toprak geçirgenliği, bitki örtüsü.
- **Kural:** küçük (birkaç yüz km²'ye kadar) ve dik havzalarda yoğun yağış; kurak iklimde çıplak yüzeyde daha sık (vadi
  selleri). Literatür sabit yağış eşiğinin yerden yere taşınamadığını söylüyor; bu yüzden yalnız göreli sınıf.
- **Gözlem:** küresel tutarlı ani sel haritası bulunamadı; NASA Küresel Heyelan Kataloğu ve EM-DAT olay kayıtları kaba
  sınama için. VARSAYIM: bu bileşen en az sınanabilen ikinci bileşen.

### 2.8 Heyelan (toprak kayması)
- **Girdi:** eğim, kaya dayanımı (kaya katmanı), faya uzaklık (tektonik), yağış, toprak kalınlığı.
- **Kural:** NASA LHASA yatkınlık haritasının etkenleri (Stanley ve Kirschbaum 2017): eğim, kaya, faya uzaklık, orman örtüsü
  değişimi, yola uzaklık; bulanık örtüşmeyle sezgisel ağırlıklar. Atlasta yol ve orman kaybı yok (17. yüzyıl), yerine
  yağış ve toprak kalınlığı.
- **Gözlem:** LHASA küresel yatkınlık haritası (30″) ve NASA Küresel Heyelan Kataloğu.

### 2.9 Çığ
- **Girdi:** kar örtüsü (`data/kar_*.png`, `kar_yil.png`), ince eğim, orman sınırı (bitki katmanı).
- **Kural:** kalıcı ya da mevsimlik karlı yamaçta eğim 30 ile 45° arası (SLF: kuru kar çığı 30° altında çok seyrek; İsviçre
  verisinde çığların %96'sı 30 ile 50° arası, çoğu 34 ile 45°), orman üstünde ya da çıplak yamaçta; yamacın altındaki vadi
  tabanı yol üstü olarak tehlikede.
- **Gözlem:** küresel çığ haritası bulunamadı. VARSAYIM: gerçek Dünya'da yalnız Alpler ya da Norveç gibi ulusal çığ arazisi
  haritalarıyla parça parça sınanabilir.
- **Zayıflık:** eğim çözünürlüğe çok duyarlı (CLAUDE.md §6); 30° eğim ancak en ince yükseklikle görünür.

### 2.10 Yangın
- **Girdi:** bitki katmanının yangın kuralı (`uretim/bitki/bitki.py` `yangin_maske`, 8 Aralık'tan beri gerçek Dünya'da
  ayarlı), biyom, kurak mevsim, su açığı.
- **Kural:** yakıt (bitki örtüsü yoğunluğu) ile kuraklığın çarpımı: yakıtla sınırlı kurak yerlerde yağış yangını artırır,
  enerjiyle sınırlı nemli yerlerde azaltır; en yüksek tehlike mevsimsel kurak savan, açık orman ve Akdeniz çalılığında.
- **Gözlem:** GFED5 yanan alan (Chen vd. 2023; 2001-2020 yılda buzsuz karanın %5,9'u yanıyor; Zenodo 10.5281/zenodo.7668423).
- **Zayıflık:** gerçek yanan alanın önemli kısmı insan kaynaklı (tarım ateşi) ve insan etkisi yangını da azaltıyor (otlatma,
  tarla); 17. yüzyıl için bu belirsiz.

## 3. Uygulama

Sahibinin seçimi "İkisi de": Yeryüzü altında yeni bir **Tehlike** katmanı; görünüm seçici "Birleşik | Deprem | Volkan |
Tsunami | Tropik fırtına | Fırtına | Taşkın | Sel | Heyelan | Çığ | Yangın" (on bir düğme telefonda sığmaz; açılır liste ya da
iki sıra, görselle sorulacak). Lejant süzgeci (sınıfa dokununca yalnız o) öbür sınıflı katmanlarla aynı. Uzak ölçekte genel
harita (`ortak/sade.py`), yakında ince ızgara.

### 3.1 Görselleştirme (19 Aralık)

Sahibi: "Görüntüler çok aşırı sade ve düz değil mi sanki? İnternette bu tarz şeylerin nasıl en iyi şekilde
görselleştirileceğini araştır". Bulunanlar:

- IAVCEI volkan tehlikesi haritaları veritabanı (volcanichazardmaps.org, "Design & Cartographic Elements"): sıralı tehlike
  düzeyi için sıralı renk (kırmızıdan sarıya ya da koyudan açığa, en koyu en yüksek); kırmızıdan yeşile ve gökkuşağı
  önerilmez (yeşil "güvenli" okunur, renk körlüğü); haritaların %44'ünde zemin kabartma, ışık sol üstten; birden çok
  tehlike ayrı ayrı panellerde.
- Schneider, M. vd. (2023), NHESS 23, 2505-2521 (Almanya deprem tehlikesi haritasının yeniden tasarımı): açıklığı tekdüze
  değişen sıralı palet (YlOrRd), gökkuşağı değil; beş ile yedi sınıf iyi ayırt edilir.
- Roth, Woodruff, Johnson (2010), The Cartographic Journal 47(2): saydamlıkla değer (value-by-alpha); düşük değer zemine
  karışır. Kabartma rengin üstüne saydamlıkla değil çarpımla bindirilir (Patterson ve Kelso'nun çizgisi; uygulamada
  KATMAN_TASARIMI §3.4).

Eski görünümün sorunu bunlarla ölçülünce: (1) çok düşük sınıf karanın %58'ini (deprem) beyaza yakın tek tonla boyuyor,
açık renk kabartmayı bastırıyordu; (2) tek renk tonlarının açıklık aralığı dardı; (3) birleşikte on renk dörder tonla
karışınca harita alacalıydı. Sahibine A (eski), B, C görselle sunuldu; seçim tek tehlikede B (çok düşük boyanmaz, gri
kabartmalı zemin, açıktan koyuya), birleşikte C (yalnız yüksek ve çok yüksek). Sürekli (sınıfsız) renk denenmedi: üretici
yalnız sınıf yazıyor; Schneider vd. sınıflı ile sürekli arasındaki tartışmanın çözülmediğini yazar.

## 4. Gerçek Dünya atlası

Sahibi: "Evet, kurallar orada ayarlansın". Bitki ve tarımdaki gibi model ile gözlem yan yana, kartta ikisi birden. Ham veri
(`gercek/_ham/`, git'te değil): GEM v2023.1 PGA, Smithsonian volkanları, IBTrACS v4, GloFAS taşkın, LHASA yatkınlığı, GFED5,
ERA5 rüzgâr hamlesi (büyük; belki yalnız iklim istatistiği), Davies vd. tsunami noktaları. Lisanslar ayrı ayrı denetlenecek
(GEM ticari olmayan).

## 5. Önerilen sıra

1. Deprem ve volkan (tektonik bugün tamam; en sağlam iki bileşen), gerçek Dünya ayarıyla.
2. Tsunami (deprem kaynağına dayanır).
3. Taşkın, sel, heyelan (su zinciri ve eğim).
4. Yangın (bitki katmanındaki kural hazır), çığ.
5. Tropik ve orta enlem fırtınası (motorun en zayıf girdileri; en son ve kaba).

Her adımda: gerçek Dünya'da ayar, Dünyam haritası, sahibine görselle sunma.

## 6. Kaynaklar

- Bird, P., Kagan, Y. Y. (2004). Plate-tectonic analysis of shallow seismicity. BSSA 94(6), 2380-2399.
- Bird, P., Jackson, D. D., Kagan, Y. Y., Kreemer, C., Stein, R. S. (2015). GEAR1: a Global Earthquake Activity Rate model
  constructed from geodetic strain rates and smoothed seismicity. BSSA 105(5), doi:10.1785/0120150058.
- GEM Global Seismic Hazard Map v2023.1, doi:10.5281/zenodo.8409647.
- Syracuse, E. M., Abers, G. A. (2006). Global compilation of variations in slab depth beneath arc volcanoes. G³.
- Davies, G. vd. (2018). A global probabilistic tsunami hazard assessment from earthquake sources. Geol. Soc. London Spec.
  Publ. 456, doi:10.1144/SP456.5.
- Gray, W. M. (1968). Global view of the origin of tropical disturbances and storms. Mon. Wea. Rev.
- Emanuel, K., Nolan, D. S. (2004). Tropical cyclone activity and the global climate system (GPI).
- Knapp, K. R. vd. (2010). The International Best Track Archive for Climate Stewardship (IBTrACS). BAMS 91, 363-376.
- Dottori, F. vd. (2016). Development and evaluation of a framework for global flood hazard mapping. Adv. Water Resour. 94.
- Baugh, C. vd. (2024). Global river flood hazard maps (GloFAS v2.1).
- Stanley, T., Kirschbaum, D. B. (2017). A heuristic approach to global landslide susceptibility mapping. Natural Hazards.
- Schweizer, J. vd. (2021). Snow avalanches (SLF ders kitabı bölümü).
- Chen, Y. vd. (2023). Multi-decadal trends and variability in burned area from the fifth version of the Global Fire
  Emissions Database (GFED5). ESSD 15, 5227-5259.
