# Görünüm profili: eksik bileşenlerin araştırması (6 Aralık)

Sahibi: "Yer şekillerine, kayalık oranına, iklime, bitki örtüsüne vesaire göre bir profil çıkartalım. Çünkü mesela iki aynı
iklimde yer tamamen farklı gözükebilir." Sonra: "Önce bizde olmayan ama gerekli olan şeyleri araştır, sonra bunları nasıl
belirleyeceğimizi bulalım." Bu belge yalnız araştırma ve plan; kod yok.

## Çerçeve

Aynı fikrin bilimsel karşılığı Sayre ve USGS'nin ekosistem sınıflamaları: **Küresel Ekolojik Arazi Birimleri** (2014) iklim,
yer şekli, kaya türü (litoloji) ve arazi örtüsünü üst üste koyar (250 m'de 47.650 bileşim, 3.923 birim);
**World Terrestrial Ecosystems 2020** daha sade: 18 iklim bölgesi × 4 yer şekli (ova, tepe, dağ, masa) × 8 örtü sınıfı,
431 tür (278'i doğal). Görsel tarafı İngiltere'nin **Peyzaj Karakteri Değerlendirmesi** (Natural England 2014): yer şekli,
arazi örtüsü ve yerleşim desenine göre "karakter türleri" haritalanır ve sözle tarif edilir.

Dünyam'da olanlar: iklim (Köppen, kuraklık, kar ayları), bitki örtüsü (16 biyom), toprak (15 tür; Leptosol ve "buz ve çıplak
kaya" kayalığa işaret eder), su (nehir, göl, delta, kapalı havza), yükseklik (~0,033° ince ızgara, sahibin 16k haritası),
buzul geçmişi (`BUZUL.md`), tektonik model ve hikâyesi (`tektonik/HIKAYE.md`, yerler ve yaşlarla).

Eksikler, etki sırasıyla: **(1)** yer şekli sınıfı (veri var, sınıflama yok), **(2)** kaya türü, **(3)** yüzey çökelleri,
**(4)** kayalık oranı ve toprak kalınlığı, **(5)** bitki örtüsünün yapısı, **(6)** özel yer şekilleri (bileşimden çıkar),
**(7)** insan izi. Her biri için: gerçek Dünya'da neye bağlı, hangi veri ve yöntem var, Dünyam'da nasıl belirlenir, nasıl
sınanır.

---

## 1. Yer şekli sınıfı

**Ne:** Bir bölgenin genel biçimi (ova, dalgalı ova, tepeler, alçak dağ, yüksek dağ, masa ya da plato, çanak) ve bir
noktanın yerel konumu (sırt, yamaç, vadi tabanı, düzlük, çukur).

**Bilinen yöntemler:**
- *Hammond (1964)*: bir pencerede üç ölçüt. (a) Eğimi %8'in (~4,6°) altında kalan alanın payı: A > %80, B %50-80, C %20-50,
  D < %20. (b) Yerel yükseklik farkı (en yüksek eksi en alçak, altı sınıf). (c) Profil: düz alanın pencerenin alt yarısında
  mı (ova, vadi) üst yarısında mı (masa, plato) olduğu (%75 ve %50-75 eşikleri). 21 sınıf, 45 alt sınıf. USGS'nin MoRAP
  sürümü profili bırakıp yükseklik farkını 0-15, 16-30, 31-90, 91-150, > 150 m olarak böler (sonra > 400 m eklendi).
  Küresel otomatik sürüm Karagulle vd. 2017 (250 m), WTE 2020'nin dört yer şekli bundan.
- *Geomorfon (Jasiewicz ve Stepinski 2013)*: her hücrenin sekiz yöndeki ufku "yukarı, düz, aşağı" diye okunur, 498 desen
  10 yer şekline (doruk, sırt, omuz, mahmuz, yamaç, oyuk, etek, vadi, çukur, düzlük) indirgenir; ölçek kendiliğinden ayarlanır.

**Dünyam'da nasıl:** Hammond, ince yükseklikten, ~10-20 km'lik pencereyle (WTE gibi dört ana sınıf ve alt sınıflar). Yerel
konum için geomorfon, yine ince yükseklikten. Uygulamadaki "arazi ayrıntısı" süzgeci üretilmiş görüntüdür, girdi olmaz.

**Sınama:** Aynı kod gerçek Dünya'da ETOPO'yu Dünyam'ın ızgarasına (~3,7 km) indirip koşulur ve WTE 2020'nin yer şekli
katmanıyla (Karagulle) karşılaştırılır. Eşikler çözünürlüğe duyarlı (CLAUDE.md §7.2): yükseklik farkı kaba ızgarada az
ölçülür, eşikler o ızgarada ayarlanmalı.

**Risk:** Dünyam'ın gerçek ayrıntısı ~3 km'de biter; geomorfonun yerel biçimleri (sırt, oyuk) o ölçekte yalnız büyük
olanları yakalar. Hammond bölge ölçeğinde güvenilir.

## 2. Kaya türü (litoloji)

**Neden gerekli:** Aynı iklimde granit yuvarlak tepeler, kaya kümeleri (tor) ve tek başına yükselen kaya tepeleri
(inselberg) yapar; kireçtaşı karst (obruk, mağara, yer altına kaçan nehir), yatay kumtaşı mesa ve büte, bazalt lav akıntısı
basamakları. Yatay katmanlı arazide dayanıklı katmanlar (kumtaşı, kurakta kireçtaşı, lav ve sil) yar yapar, şeyl düzlük
(Columbia Üniversitesi, yapısal denetim notları). Tor ve inselberg kaya şablonuyla mı yoksa iklim ve taşınım geri
beslemesiyle mi oluşur tartışmalı (Strudley vd.; Arizona); kaya türü tek başına yetmez, iklimle birlikte okunmalı.

**Gerçek dağılım:** GLiM (Hartmann ve Moosdorf 2012): 16 ana sınıf (gevşek çökel, kırıntılı tortul, karbonat, karışık tortul,
piroklastik, evaporit, metamorfik, asit/ara/bazik plütonik ve volkanik; sınıf adları bellekten, makaleden doğrulanmalı).
Kara yüzeyinin %64'ü tortul (üçte biri karbonat), %13'ü metamorfik, %7'si plütonik, %6'sı volkanik, %10'u su ve buz.
Karstlaşabilir karbonat buzsuz karanın %15,2'si (WOKAM, Goldscheider vd. 2020); bunun %34'ü kurak, %28'i soğuk, %16'sı
ılıman, %13'ü tropik iklimde.

**Tektonik ortamdan kaya türü (genel jeoloji):**

| ortam | baskın kaya | Dünyam'daki karşılığı (HIKAYE.md) |
|---|---|---|
| kalkan (eski kıta çekirdeği, açıkta) | granit, gnays (metamorfik + asit plütonik) | Ak Kalkan (3400 MYÖ granit ve gnays), Boz Kalkan |
| platform (çekirdek üstü örtü) | yatay kumtaşı, şeyl, kireçtaşı | Kır Çekirdeği çevresi |
| eski orojen kökü | metamorfik + granit sokulumları | Ulu Dağlar (1080 MYÖ granitleri), Mavi Dağlar (420 MYÖ), Köz Masifleri (300 MYÖ) |
| genç orojen | kıvrımlı tortul, metamorfik, granit | Mor Sıradağları (50 MYÖ'den beri), Sarı Sıradağları (8 MYÖ) |
| volkan yayı | ara volkanik (andezit), piroklastik | Doğu Yay Dağları (60 MYÖ'den beri) |
| büyük magmatik bölge | bazalt basamakları | Kuzey Tuzakları (252 MYÖ, Tuzak Çanağı'nın tabanı), Kızıl Basamaklar (66 MYÖ, 3'ün ortası, Kızıl Kalkan'ın üstü) |
| yarık | bazalt + karasal tortul | Ata yarık bazaltları (720 MYÖ), Batı yarığı (195 MYÖ), Derin Göl Yarığı (30 MYÖ), Güneydoğu Kanalı (22 MYÖ'den beri) |
| edilgen kenar, sığ deniz platformu | karbonat + kumtaşı | Ata Okyanusu kıyıları (600 MYÖ), Yeni Mor kıyılarının kireçtaşı platformları (155 MYÖ), Batı Okyanusu kıyısı (185 MYÖ) |
| ön ülke havzası | molas (kumtaşı, çakıltaşı), kömür | Mor Ön Ovası (42 MYÖ), Sarı Ön Havzası, Köz ön ülke havzaları (305 MYÖ kömür) |
| ofiyolit (bindirilmiş okyanus kabuğu) | ultramafik kaya, serpantin (seyrek, cılız bitki) | Ata ofiyoliti (Mavi Dağlar'ın batı yamacı), Köz ofiyolitleri, Yeni Mor ofiyolitleri (Mor'un güney yamacı) |
| iç havza, kurak dönem | kızıl kumtaşı, evaporit (tuz) | Büyük Birlik içi (280 MYÖ), çarpışma sonrası tuz havzaları (205 MYÖ, 2'nin güneyi), Batı körfezi tuzları (125 MYÖ), Kum Havzası (28 MYÖ) |
| genç ova, delta | gevşek çökel | nehir ovaları, deltalar (`su/`) |

Dünya'da yaklaşık sınıf alanları: kratonik kalkan ~29 milyon km², platform ~67 milyon km² (Southam ve Hay 1981, Ulusal
Akademiler kaynağından); sınıflanmış güncel küresel il haritası Hasterok vd. 2022 (Earth-Science Reviews: kabuk türü ve son
orojeneze göre iller).

**Dünyam'da nasıl (üç seçenek):**
- *Kurallarla:* levha parçası (`levha_kimlik`), sınır türü ve uzaklığı (CCB, SUB, CRB...), volkan kuşakları
  (`data/tektonik.json`), hikâyedeki olayların yer ve yaşları ve yükseklikten (genç orojen yüksek, kalkan alçak ve düz)
  kaya illeri çizilir; her ilin içinde Dünya'daki karışım oranlarıyla alt dağılım. Hedef paylar Dünya'nınki
  (tortul ~%60, karbonat ~%15).
- *Sahibin elle çizimi:* sahibi Merak haritası üzerinde illeri boyar (en doğru, en çok emek).
- *Karışık:* kurallarla taslak, sahibi düzeltir.

Bu bir kurgu kararı: hikâye illerin çoğunu sözle anlatıyor ama sınırlarını çizmiyor.

**Sınama:** Kurallar gerçek Dünya'da Hasterok 2022 illeriyle koşulup GLiM ile karşılaştırılabilir (kural doğruluğu ölçülür);
Dünyam'da ölçülecek şey yalnız payların Dünya'ya benzerliği.

## 3. Yüzey çökelleri (kayanın üstündeki gevşek örtü)

**Neden gerekli:** Altta granit olsa da üstünde lös ya da kum varsa görünüm tamamen başka: lös yaylası (yarıklı, basamaklı
tarım), kum denizi, tuzla, buzul moreni, alüvyon ovası.

**Gerçekte neye bağlı:**
- *Kum denizi (erg):* Çöl kumullarının %95'ten fazlası kum denizlerinde. Kaynak gerekir: kuru nehir yatakları, deltalar,
  taşkın ovaları, buzul çıkış ovaları, kuru göl tabanları, kıyılar; kum denizi bu kaynakların rüzgâr altındadır; kaynağı
  tükenmiş ergler de var (Sahra'nın ortası). Temel kaynak McKee 1979 (USGS PP 1052).
- *Lös:* Klasik model: buzul öğütür, nehir çıkış ovasına taşır, rüzgâr savurur; kalınlık kaynaktan uzaklaştıkça azalır,
  çoğu buzul dönemlerinde birikir (Muhs ve Bettis 2003; Muhs 2014). Çöl kaynaklı lös de var (Çin Lös Platosu'nun bir kısmı).
  Bozkır ve çöl kenarı ayrı bir birikim rejimi sayılıyor; otlağın tozu tutması için doğrudan kaynak bulunamadı.
- *Tuzla, playa:* kapalı havza ve kurak iklim.
- *Buzul çökeli:* moren, çıkış ovası.

**Dünyam'da bir çelişki var:** `BUZUL.md`'ye göre ovalarda kıta buz örtüsü yok ("motorun kurallarıyla çıkmıyor; sahibi
yapay bir örtü istemedi"), yalnız dağ buzulları (buzul çağında karanın %6,7'si; 60°K'de kar çizgisi bugün 2.110 m, o zaman
1.150 m, kuzey ovaları yılda 220-300 mm ile çok kurak). `tektonik/HIKAYE.md` ise 2,6 MYÖ'de "kuzey kıyılarında buz örtüsü",
0,9 MYÖ'de "büyük buz örtüleri", 11.500 yıl önce "kuzeyde binlerce göl açığa çıkar" diyor. Görünüm için fark büyük: kıta
buzu olduysa kuzey Kanada Kalkanı ya da Finlandiya gibidir (kazınmış kaya, ince toprak, sayısız göl, moren ve esker);
olmadıysa buzul izi yalnız dağlarda ve eteklerinde (sirk, U vadi, moren, çıkış ovası). Hangisinin geçerli olduğu sahibinin
kararı; bugünkü `su/` ve toprak katmanları `BUZUL.md`'ye göre kurulu.

**Dünyam'da nasıl:**
- alüvyon: nehir koridorları ve deltalar (`su/`, zaten var);
- tuzla: kapalı havza (`su/`) × kuraklık;
- buzul çökeli: buzul çağı kar çizgisinin üstü ve dağ eteği çıkış ovaları (`buzul/izler.json`);
- lös: buzul çıkış ovalarının ve kuru göl tabanlarının rüzgâr altındaki otlak ve bozkır (rüzgâr `data/dolasim.png`'den);
  Mor Sıradağları'nın buzulları ve Tuzak Çanağı'nın kuru tabanı aday kaynaklar;
- kum denizi: kurak bölgede kum kaynağı (kuru nehir, delta, göl tabanı, kumtaşı) × rüzgâr altı.

**Sınama:** Gerçek Dünya'da aynı kurallar lös ve erg haritalarıyla kabaca karşılaştırılabilir; küresel lös haritalarının
tutarsız olduğu belirtiliyor (Darmstadt derlemesi), sayısal sınama zayıf olur.

## 4. Kayalık oranı ve toprak kalınlığı

**Ne:** Yüzeyde açıkta kalan kaya payı (%) ve kayaya kadar toprak kalınlığı.

**Gerçekte neye bağlı:** eğim (dik yamaçta toprak aşağı taşınır), konum (yamaç, vadi tabanı, ova; Pelletier vd. 2016
araziyi üçe ayırıp her birine ayrı model kurar), iklim (kurakta ayrışma yavaş; soğukta don kayayı parçalar, kaya yığını
oluşur), kaya dayanıklılığı (granit ve kuvarsit yavaş, şeyl hızlı), buzul aşındırması (kalkanlar).

**Veri:** Pelletier vd. 2016 (toprak, ayrışmış kaya ve çökel kalınlığı, 1 km; yamaç ürünü "deneysel, yüksek belirsizlik");
Shangguan vd. 2017 (kayaya derinlik, 250 m; ilk 200 cm'de kaya ufku olasılığı; derinliğin %59'unu açıklıyor).

**Dünyam'da nasıl:** Pelletier'in mantığı. Girdiler: eğim, yer şekli konumu (1'den), iklim (kuraklık, donma), kaya türü
(2'den), toprak türü (Leptosol sığ, "buz ve çıplak kaya"). Çıktı: toprak kalınlığı ve açık kaya payı. Dünyam'da kıta buzulu
olmadığı için buzul aşındırması yalnız dağlarda.

**Sınama ve ayar:** Aynı model gerçek Dünya'da Shangguan'ın "200 cm içinde kaya" olasılığıyla, Dünyam'ın ızgarasına
indirilerek ayarlanır.

## 5. Bitki örtüsünün yapısı

**Ne:** Biyom adı var, ama görünümü belirleyen ağaç örtüsü payı (kapalı orman, açık ağaçlık, çalılık, otlak, çıplak),
boy ve mevsimsellik (kışın yaprak döker mi, yazın sararır mı).

**Gerçekte:** Ağaç örtüsü yağışla: ~750-1000 mm altında ağaçları yağış sınırlar; 1000-2500 mm arasında orman ya da savan iki
kararlı durumdur ve yangın belirler (Afrika'da 1000-2000 mm); 2500 mm üstünde orman (Staver vd. 2011, Hirota vd. 2011,
Science). Eşikler bölgeye ve veriye göre değişir.

**Dünyam'da nasıl:** biyom + yıllık yağış + kurak ay sayısı → ağaç örtüsü sınıfı; mevsimsellik büyüme sezonundan
(`tarim/ekin.py` LGP) ve sıcaklıktan. İki kararlı kuşakta yangın modeli yok: orada biyomun kendi kararı kullanılır (seçim).

## 6. Özel yer şekilleri (bileşimden çıkar)

Bunlar ayrı veri istemez, 1-5'in birleşiminden kurallarla çıkar:

| görünüm | koşul |
|---|---|
| karst (obruk, mağara, taşlı arazi) | karbonat × yeterli yağış (kurakta zayıf) |
| basamaklı bazalt yaylası | bazalt × düzlük (Tuzak Çanağı) |
| granit tepeleri, kaya kümeleri, tek kaya tepeleri | granit × eski kalkan ya da masif × savan veya kurak iklim |
| mesa ve büte | yatay tortul × kurak × yükselme |
| kanyon, derin vadi | yükselen blok × nehir × dayanıklı kaya |
| volkan konileri, lav alanları | volkan kuşağı (`data/tektonik.json`) |
| buzul vadisi, sirk, moren | buzul çağı kar çizgisinin üstü (`buzul/`) |
| kum denizi, tuzla | 3'ten |
| taşkın ovası, delta, bataklık | su ağı (`su/`) |

## 7. İnsan izi (yerleşim, tarla deseni)

Kapsam dışı (sahibi, 6 Aralık): dünya insan öncesi düşünülüyor.

---

## Birleştirme

WTE'deki gibi: her nokta için eksenlerin bileşimi (yer şekli × konum × kaya ve yüzey × kayalık × bitki yapısı × iklim × su),
sonra adlandırılmış türlere toplanır (telefonda okunacak kadar: ~30-60), türlerin her birine kurallarla bir tarif cümlesi ve
Dünya'dan benzer bir yer (örneğin "Kapadokya gibi", "Toskana tepeleri gibi").

## Sıra ve zorluk

| sıra | iş | veri | zorluk | sınama |
|---|---|---|---|---|
| 1 | yer şekli (Hammond + geomorfon) | var | orta | WTE 2020 yer şekli (sayısal) |
| 2 | kaya türü illeri | hikâyede sözle | yüksek, kurgu kararı | GLiM payları |
| 3 | kayalık ve toprak kalınlığı | 1 ve 2'den | orta | Shangguan 2017 (sayısal) |
| 4 | bitki yapısı ve mevsim | var | düşük | ağaç örtüsü (Staver eşikleri) |
| 5 | yüzey çökelleri | var (su, buzul, rüzgâr) | orta | kaba (lös ve erg haritaları) |
| 6 | özel yer şekilleri ve adlandırma | 1-5'ten | orta | gözle |

## Sahibinin kararları

Verilenler (6 Aralık):

- **Kıta buzu olsun.** Kuzeyde buzul çağında kıta buz örtüsü vardı; `tektonik/HIKAYE.md` geçerli, `BUZUL.md` buna göre
  yeniden yazılacak. Bedeli: motorun kurallarıyla örtü çıkmıyor (−8 °C senaryosunda bile buz karanın %6,0'ı, yalnız dağlarda;
  kuzey ovaları yılda 220-300 mm ile çok kurak, Dünya'da da kurak Sibirya'nın çoğu buzsuz kaldı). O yüzden örtünün sınırı ya
  akıntılar gibi elle tanımlanan bir kurgu dosyası olur ya da motora gezegen çapında yeni bir kural girer (buzun kendi
  yüksekliğiyle kar çizgisini aşması, albedo geri beslemesi; motorda albedo bilerek yok). Sonra kuzeyde göller (`su/`),
  toprak ve buzul izleri yeniden kurulur.
- **Tür sayısı ~60.**
- **İnsan izi yok:** dünya insan öncesi düşünülüyor; profil yalnız doğal görünüm.

- **Kaya illeri elle çizilmeyecek** (sahibi: "çok bir bilgim yok"): hikâye ve etiketli haritadan kurallarla; taslak aşağıda.

## Kaya illeri taslağı (6 Aralık)

`gorunum/kaya_taslak.py` → `gorunum/kaya_taslak.png`. Uygulamaya girmez. Hikâyedeki her olay bir yere ve yaşa bağlandı,
konumlar sahibinin etiketli haritasından okundu. 32 il, 14 kaya grubu ve üstte genç alüvyon. 2. sürüm (sahibi ilk sürüme:
"çok kaba değil mi"; evet, sınırlar tohumlar arası düz çizgiydi ve dağlar araziye bakmayan borulardı):

- **Dağ illeri gerçek yükseklikten:** ince yükseklikte (~0,066°'ye küçültülmüş) yerel yükseklik farkı ve yükseklikle
  dağlık maske; her dağlık piksel 250 km içindeki en yakın sıradağ çizgisine gider. Eski, aşınmış dağlarda (Ulu, Mavi,
  Köprü) eşik düşük.
- **Alan illeri araziye göre yayılır:** tohumlardan en ucuz yol (Dijkstra); adım maliyeti eğimle ve dağlık pikselde artar,
  bir de düşük frekanslı, sabit tohumlu gürültüyle oynar (jeolojik sınırlar düz değildir; kural bütün kıtada aynı).
  Sınırlar böylece sırtlara oturur.
- **Şerit illeri** (volkan yayı, yarık omzu, Batı kıyısı) çizgi boyunca, genişliği gürültüyle değişen bant.
- **Genç alüvyon:** 1-2. kademe nehirlerin düz koridorları (15-30 km) ve deltalar (`data/su.json`).
- Her il yalnız kendi levhasında.

**Çerçeve farkı:** etiketli harita ve `tektonik/HIKAYE.md`'deki yer tablosu k5 kaydırmasından ÖNCEKİ çerçevede (kara 60°K..7°G).
Atlas tuvali 57 satır (~5,0°) kuzeyde: Mor'un sırtı haritada 35°K, atlasta 40°K. Betik bu farkı ekler. `CLAUDE.md` §6'daki
"60°K .. −7°K" de eski çerçeveyi yazıyor.

**Paylar (karanın alan ağırlıklı yüzdesi, 32,1 milyon km²; 3. sürüm):**

| grup | taslak | Dünya (GLiM) |
|---|---|---|
| tortul (yatay örtü, ön havza, tuz, kıvrımlı tortul, kireçtaşı, alüvyon) | ~49 | ~64 (karbonat bunun üçte biri) |
| kalkan, eski dağ kökü, granit, eski kıvrım, yeşil taş, ofiyolit | ~40 | ~20 (metamorfik 13, plütonik 7) |
| volkanik (bazalt, yay, yarık) | ~11 | ~6 |

Dünyam Dünya'dan daha kristalin ve daha bazaltlı. Sebebi hikâye: iki büyük taşkın bazaltı (Kuzey Tuzakları ~2,2 milyon km²,
Sibirya Tuzakları ölçeği; Kızıl Basamaklar ~1,3 milyon km², Dekkan'ın ilk yayılımı ölçeği) ve buzla kazınmış açıkta kalkanlar.
Bilerek yükseltilmedi; kalkan kenarları (Ak güney, Kızıl kuzey) Dünya'daki Rus Platformu gibi yatay tortulla örtülü sayıldı
(hikâyede 900 MYÖ düzlükler, 640 MYÖ sonrası sığ denizler).

**İkinci kayalar (3. sürüm, sahibi: "illerin içine ikinci kayayı da ekle"):** her ilin içine hikâyedeki olaylardan
gelen ikinci ve üçüncü kayalar (`IKINCI` tablosu; paylar seçim). Yerleşimi kaya türüne göre: granit sokulumları yuvarlak
lekeler (20-80 km); yeşil taş kuşakları, ofiyolitler ve kireçtaşı katmanları ilin uzun ekseni boyunca şeritler; örtünün
altındaki temel kaya yerel yükseklik farkının büyük olduğu vadi ve yarlarda (pencere); dayanıklı granit doruklarda; tuz en
alçak düzlüklerde. Örnekler: Ak ve Boz Kalkan'da %15 granit ve %10 yeşil taş (3000 MYÖ Yeşiltaş kuşakları); Mavi'de doruklarda
granit (420 MYÖ) ve şerit hâlinde Ata ofiyoliti (490 MYÖ); Mor'da kireçtaşı (155 MYÖ platformları) ve ofiyolit (70 MYÖ);
Tuzak Çanağı'nda vadilerde Kır Çekirdeği ve batıdaki kapalı çukurda tuz; Sarı Sıradağları'nda Zagros gibi senklinlerde
molas ve tuz domları.

3. sürümde paylar: tortul ~49 (kireçtaşı 6,9), kristalin ~40 (granit 7,8), volkanik ~11. Kireçtaşı Dünya'nın (~15) yarısı.

**Kalan kabalıklar:** Batı kıyısı yarık şeridi neredeyse görünmüyor (çizgi kıyının denize düşen yerinde); Sarı yayı ve
Güney omzu hâlâ çizgiye bağlı; Ulu Dağlar'ın dağlık maskesi küçük. Dağların çizgileri etiketli haritadan gözle okundu,
birkaç on km sapabilir. İkinci kayaların yeri gürültüden: istatistik olarak makul, tek tek konumları anlam taşımaz.

**4. sürüm (8 Aralık, `kaya-illeri` dalı, main'in üstünde; sahibi: "kaya yerleşimi işine geri dönelim"):**
- **Tektonik modelin çizgileri:** Mor ve Sarı Sıradağları'nın ekseni etiketli haritadan gözle okunmuş çizgi yerine
  `data/tektonik.json`'daki çarpışma sınırı (atlas çerçevesinde, k5 kaydırması gerekmiyor). Mor'un çizgisi sıradağın güney
  eteğinde, çarpışma dikişinde; dağlık pikseller 300 km içinde ona bağlanıyor. Güney omzu `Güneydoğu Kanalı` yarığına bakan kıyı.
- **Kıyı şeritleri:** yarık kenarları (Batı kıyısı, Güney omzu) çizgi çevresinde bant yerine eksenin yakınındaki kıyıdan içeri
  90-130 km (gürültüyle). Batı kıyısı %0,1 → %0,3, yarık grubu %0,5.
- **Ulu Dağlar:** aşınmış eski dağ için eşik düşük (yerel fark 200 m, yükseklik 150 m), arama 350 km: %0,3 → %0,9.
- **Alüvyon debiyle:** koridorun yarı genişliği kolun o kesimdeki debisinden (4 km + 6 km × log10(Q / 300 m³/s), en çok 25 km),
  300 m³/s altı kol alüvyon bırakmaz, yalnız alçak rölyefte (~25 km'de fark < 250 m). Önce 1-2. kademenin bütün kollarına
  15-30 km veriliyordu ve platoların içinde damar damar alüvyon çıkıyordu: %9,2 → %2,5.
- **Kayaçların doğrultusu:** şerit hâlindeki ikinci kayalar (yeşil taş, ofiyolit, kıvrımlı kireçtaşı) en yakın dağ, dikiş ya da
  yarık çizgisine paralel bantlar; çizgi kıvrıldıkça kıvrılır (bant aralığı ~90 km, kireçtaşında ~200 km). Önce ilin uzun
  ekseni boyunca tek yönlü gürültüydü, tarama çizgisi gibi görünüyordu.
- **Doğu Yay Dağları (çelişki giderildi, 8 Aralık):** tektonik modelin Doğu Hendeği volkan kuşağı açık denizdeydi, hikâyedeki
  Doğu Yay Dağları karada. Sahibi: "Dağlar karada kalsın, tektonik modeli düzelt". `levhalar.py` ön yay kuralıyla hendek kıyıya
  ~100 km'ye geldi (`TEKTONIK.md` → "Ön yay kuralı"); il artık kuşağın cephesini izler (`("kusak", "Doğu Hendeği")`) ve
  yarımadanın doğu kıyısı boyunca uzanır (önce etiket çizgisinin kuzey ucunda küçük bir alandı).
- Toprak kalınlığı (`toprak_kalinlik_dunyam.py`) yeni kaya haritasıyla yeniden koşuldu.
- **Uygulamada (8 Aralık):** Yeryüzü > Kaya katmanı; betik `data/kaya.png`, `kaya_veri.png`, `kaya.json` da yazar
  (grup açıklamaları ve Dünya örnekleri `GRUP_BILGI`).
- **Ad standardı (8 Aralık, sahibi: "bazılarında taş ismi, bazılarında kuşak, yay yazmışsın; bir standart belirle"):** grup adı
  yalnız kaya adıdır (litoloji; GLiM de sınıflarını böyle adlandırır, Hartmann ve Moosdorf 2012): Gnays ve granit, Şist ve gnays,
  Granit, Kuvarsit ve şist, Fliş, Kireçtaşı, Kumtaşı ve şeyl, Çakıltaşı ve kumtaşı, Kızıl kumtaşı ve kaya tuzu, Bazalt, Andezit ve
  tüf, Bazalt ve çakıltaşı, Yeşil şist, Serpantinit ve peridotit, Çakıl, kum ve kil. Oluştuğu ortam (kalkan, kuşak, yay, yarık)
  ayrı alanda (`GRUP` ikinci öğe, `kaya.json` `ortam`); ortamı il adı zaten taşır. Yukarıdaki tablo ortam → kaya eşlemesidir.
- **Mermer (8 Aralık, sahibi: "Bizde mermer hiç yok gibi"):** yoktu; yalnız bir açıklamada geçiyordu. Gezegen çapında kural
  (`OROJEN_YAS`, `MERMER_YAS` 30 My, `MERMER_CEKIRDEK` %35): kireçtaşı kendisinden sonra gelen bir dağ oluşumunda gömülürse
  mermere döner, yüzeye çıkması için dağın çekirdeği aşınmış olmalı. Eski dağ kökünde (grup kök) bütün kireçtaşı, daha genç dağda
  ilin kireçtaşının en yüksek %35'i mermer; 30 My'dan genç dağda (Sarı, Uzun Yarımada) mermer yok (Zagros gibi). Hikâyeden iki
  kaynak: Ata kenarı kireçtaşı (600 MYÖ) Mavi orojeninde (430 MYÖ; Mavi Dağlar'a ikinci kaya olarak kireçtaşı eklendi), Yeni Mor
  platformları (155 MYÖ) Mor çarpışmasında (50 MYÖ'den beri). Köprü Dağları'nın kireçtaşı da (95 MYÖ). Sonuç karanın %0,3'ü.
  Ulu, Kaynak, Çanak, Uzak dağlarında mermer yok: hikâyede dağ oluşumundan önce orada kireçtaşı birikmemiş. GLiM mermeri
  ana sınıf olarak ayırmıyor, ama üçüncü düzeyde başkalaşım işareti taşıyor (`sc....mt`, ör. `scshmt`, `scmxmt`): başkalaşmış
  karbonat buzsuz karanın %0,45'i, kireçtaşının %5,2'si (alan ağırlıklı, 1.235.259 çokgen). Bu alt sınır: birçok ulusal harita
  mermeri doğrudan metamorfik (`mt`) sınıfına koymuş ve orada kaynak kayası ayrılmıyor (Yunanistan %0,20, İtalya %0,11 çıkıyor,
  Carrara ve Kiklad mermerlerine rağmen). Kaba kutularda: Türkiye %0,92 (kireçtaşının %6'sı), Alpler %2,9, Apalaşlar %0,93,
  İskandinav Kaledonyaları %1,65 (oradaki karbonatın tamamı başkalaşmış). Dünyam %0,3 (kireçtaşının %4,2'si): oranı gerçeğin
  alt sınırına yakın, alanı ~2/3'ü.
- **Gerçek Dünya ile son karşılaştırma (8 Aralık, sahibi: "tutmayan oranlar varsa onları düzeltelim"):** altı kümede
  (gevşek, tortul, kireçtaşı, kristalin, bazik, volkanik; GLiM birinci düzey sınıfları ve taslağın grupları aynı kümelere)
  gerçek kıtaların aralığıyla (GLiM çokgen merkezleri, kaba kıta kutuları, buzsuz kara, alan ağırlıklı):

  | küme | Dünya | kıtaların aralığı | Dünyam önce | Dünyam şimdi |
  |---|---|---|---|---|
  | gevşek | %27,2 | %14,5 (K. Amerika) - %62,7 (Avustralya) | %2,5 | %35,9 |
  | tortul | %34,6 | %22,1 (Afrika) - %47,4 (Avrupa) | %38,0 | %23,1 |
  | kireçtaşı | %8,7 | %1,6 (G. Amerika) - %14,4 (Avrupa) | %7,2 | %5,1 |
  | kristalin | %21,2 | %6,2 (Avustralya) - %28,5 (Afrika) | %39,8 | %30,2 |
  | bazik | %4,6 | %2,6 (Avustralya) - %6,1 (Asya) | %9,7 | %3,6 |
  | volkanik | %3,7 | %0,7 (Afrika) - %5,7 (G. Amerika) | %2,7 | %2,0 |

  Üç küme aralık dışındaydı ve kök neden tekti: gevşek çökel yalnız büyük nehir koridorlarındaydı. Gerçekte ovaları, havza
  tabanlarını, çölleri örtüyor ve altındaki kalkanı, bazalt yaylasını gizliyor. Kural gerçek Dünya'da ayarlandı
  (`gevsek_ayar.py` → `gevsek_ayar.json`; lojistik, GLiM 'su' sınıfı, z3; doğruluk %77,6, kappa 0,44, gevşeğin %60'ı bulunuyor):
  eğim (en güçlü, eksi), havza dibi (eksi: dipte daha çok), yükseklik (artı: yüksek iç havzalar), çöl ve bozkır (artı), son buzul
  çağı buzu (eksi: Kanada ve İskandinav kalkanlarında buz örtüyü kazımış). Katsayı ve eşik Dünyam'a olduğu gibi uygulandı;
  pay Dünyam'ın arazisinden çıktı. Dünyam şimdi Afrika'ya benziyor (gevşek %36, tortul %22, kristalin %28,5); kristalin
  %30,2 ile en yüksek kıtanın 1,7 puan üstünde, bırakıldı. Dünyam'ın gevşek payını Dünya ortalamasına (%27) indiren eşik
  denendi: kristalin %33'e çıkıyor (daha kötü), Tuzak Çanağı yine %61 örtülü; seçilmedi.
  **Hikâyeyle çatışma:** Tuzak Çanağı'nın %70'i gevşek örtü (kapalı, çok düz havza: Kalahari, Çad gibi). Hikâyede taban
  bazalt yaylası; bazalt örtünün altında duruyor, kart "Örtünün altında: bazalt (ilin ana kayası)" yazıyor. Bölgeye özel
  istisna yok (sahibi, 30 Kasım).
- **Örtünün gösterimi (8 Aralık, sahibi: "Gevşek çökel çok gözüküyor… ilk bakışta bölgenin asıl kimliği olan kayalar belli
  olmuyor"):** dört seçenek görselle sunuldu (düz gri örtü, yalnız ana kaya, noktalı örtü, soluk örtü); sahibi "ana kaya,
  seçenekle yüzey"i seçti (İngiliz Jeoloji Kurumu da ana kaya ve yüzey çökeli haritalarını ayrı yayımlar). Uygulamada
  varsayılan `data/kaya.png` örtüsüz ana kaya, katman seçeneklerinde "Yüzey" `kaya_yuzey.png`. Paylar ikisi için ayrı
  (`pay_ana`, `pay`); gerçek Dünya karşılaştırması yüzeyle (GLiM de yüzeyi haritalar). Taslak görseli artık ana kaya.
- **İnce ızgara (8 Aralık, sahibi: "Çok kaba gözüküyor özellikle zoom yapınca"):** iki kaynak vardı. (1) Model ~7 km'de
  hesaplanıp büyütülüyordu: ikinci kayalar düz, yuvarlak lekelerdi. Artık il ataması kabada (Dijkstra), il sınırı ince
  ızgaraya yumuşak eğriyle taşınıyor (`ince_il`), ikinci kayalar, mermer ve gevşek örtü doğrudan harita dokusunun ızgarasında
  (~0,033°, ince yükseklik): dorukta granit, vadide pencere, çukurda tuz ince araziden; gürültüye bir ince oktav, 8 pikselden
  küçük parça yok. (2) Uygulama paletli katmanları yakında dört komşunun RENGİNİ karıştırıyordu (bulanık kareler); artık
  Köppen'deki gibi sınıf seçimi (`katSec`; bitki, toprak, tarım, hayvan da yararlanır). Denenip bırakılan: kaba haritanın
  sınırlarını ince arazide dayanıma göre oynatmak (küçük kayaları siliyor, dağlarda gürültü bırakıyordu).
  İnce örtüyle paylar değişti: gevşek %28,3 (Dünya %27,2), tortul %26,6, kireçtaşı %5,6, kristalin %33,0, bazik %4,3,
  volkanik %2,1. Kristalin yine en yüksek kıtanın (Afrika %28,5) 4,5 puan üstünde: kaba ızgarada daha çok düzlük örtülüyordu.

4. sürüm payları: tortul ~49 (yatay örtü 18,6, ön havza 8,7, kireçtaşı 7,1, tuz 6,7, kıvrımlı 4,1, alüvyon 2,5), kristalin ~40,
volkanik ~11. Kireçtaşı hâlâ Dünya'nın (~15) yarısı.

- **Tutarlılık turu (8 Aralık, sahibi: "hepsini yap"):**
  - *Volkan yayı:* tektonik modelin etkin kuşağı karada olan yerde (toprak aynı çokgenden Andosol koyuyordu) kaya haritasında
    kuşağın yalnız %26'sı andezitti, gerisi kalkan, tuz, molas. Artık kuşak çokgeni karada ana kayayı andezit ve tüf yapar
    (bazalt, yarık bazaltı, ofiyolit korunur). Doğu Hendeği'nin kuşağı da 25-31°K'de parçalıydı: hendeğin levha hareketine
    paralel kıvrıldığı kısa kesimler dönüşüm (OTF) sınıflanıyordu. Gezegen çapında köprü kuralı (`tektonik/uygulama.py`
    `KOPRU_KM` 350): baskın sınıfı dalma olan sınırda iki yanı aynı üst levhalı yayla çevrili kısa OTF dizisi de yay verir;
    ardışık kesimler cephe noktaları 90 km'den açılsa da birleşir. Doğu Hendeği yayı 4 parçadan 2'ye (güneydeki 2-4°K boşluğu
    uzun ve gerçek), doğu açığındaki 7 parça 3'e indi.
  - *Platform örtüsü:* kristalin %33,0 ile en yüksek kıtanın (Afrika %28,5) üstündeydi. Kalkanlar gerçekte her yerde açıkta
    değil; alçak, düz kesimlerde genç yatay tortul korunur (Rus Platformu Baltık Kalkanı'nın, Batı Sibirya Sibirya Kalkanı'nın
    üstünde). Kural: ALAN türü ilde kristalin ana kaya (kalkan, dağ kökü, granit, eski kıvrım), ~15 km'de yumuşatılmış yükseklik
    150 km'lik bölge ortalamasından 40 m alçak ve yerel fark 300 m'den küçükse kumtaşı ve şeyl. Dağ illerine uygulanmaz.
  - *Paylar şimdi (yüzey, alan ağırlıklı; Dünya GLiM):* gevşek %28,3 (27,2), tortul %29,9 (34,6), kireçtaşı %5,6 (8,7),
    kristalin %28,1 (21,2; kıtalar 6,2-28,5), bazik %4,4 (4,6), volkanik %3,7 (3,7). Kristalin kıta aralığının üst ucunda.
  - *Toprak ve bitki kayayı okuyor:* `toprak/toprak.py` açıktaki ana kayadan rendzik Leptosol (kireçtaşı, mermer), Vertisol
    (bazalt, kurak mevsimli düzlük), Solonchak (kurak tuz), Arenosol (çölde gevşek örtü), Leptosol (ofiyolit); `bitki/bitki.py`
    ofiyolitte ormanı serpantin çalılığına çevirir. Ayrıntı `TOPRAK.md`, `BITKI.md`.

**Hikâyede eksik ya da çelişen yerler (VARSAYIMLA dolduruldu; sahibi düzeltebilir):**
- *Kaynak dikişi:* 2000 MYÖ satırı "2'nin ortasında kuzey güney uzanan eski dikiş" diyor; 30 MYÖ satırı aynı dikişi Tuzak
  Çanağı'nın batısına koyuyor ("batısında 2 milyar yıllık Kaynak dikişi yeniden sıkışıp Kaynak Sırası'nı yükseltir") ve
  sahibin etiketli haritasında Kaynak Sırası orada. Hikâye kendi içinde çelişiyor; taslak 30 MYÖ satırını ve haritayı esas
  aldı. 2'nin ortasından geçen ikinci bir dikiş çizilmedi.
- *Derin Göl Yarığı (30 MYÖ):* hikâye yalnız "2'nin içinde, kuzeydoğu güneybatı" diyor. Adı derin gölden; 2'nin içindeki en
  derin göl (`su.json`, 617 m, 57°K 28,7°D, Boz Kalkan ile Kum Havzası arası) yarığın çukuru sayıldı: eksen gölün ortasından
  KD-GB, ~700 km, yarı genişlik ~55 km, kaya grubu bazalt ve çakıltaşı (karanın %0,1'i). Gölün kendi biçimi KD-GB uzanmıyor
  (doğu-batıya hafif uzun); göl ve yarık uyumu zayıf.
- *Kaçış Bloğu (26 MYÖ):* "2'nin güneydoğu köşesi Büyük Kaçış Fayı boyunca doğuya kayar"; levha haritasına küçük olduğu için
  konmamış (hikâye kararı, `HIKAYE.md`). Doğuya kayan blok ile kuzeyindeki 2 arasındaki fay sol yanal, kabaca doğu-batı;
  yeri Şerit Yaylası'nın doğu ucu ile Mor'un doğu ucu arası olmalı. Kaçış kaya türü değiştirmez (blok kendi kayasıyla kayar),
  o yüzden kaya haritasında ayrı il yok; yalnız bu not.
- *Mavi Dağlar kireçtaşı:* hikâye Mavi'de kireçtaşı anmıyor; 600 MYÖ Ata kenarı kireçtaşının 430 MYÖ dikişte kalması
  varsayıldı (Mavi'nin mermeri buradan). Hikâyede dayanağı yok.
- 1950 MYÖ Boz yayı "gömülü", 3000 MYÖ Yeşiltaş kuşakları kalkanların içinde: yüzeyde ayrı il değil.

## Yer şekli sınıflaması (6 Aralık)

`gorunum/yersekli.py` (yöntem), `yersekli_ayar.py` (gerçek Dünya'da ayar → `yersekli_ayar.json`), `yersekli_dunyam.py`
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

`gorunum/toprak_kalinlik.py` (model), `toprak_kalinlik_ayar.py` (gerçek Dünya → `toprak_kalinlik_ayar.json`),
`toprak_kalinlik_dunyam.py` (Dünyam → `toprak_kalinlik.png`, `toprak_kalinlik_veri.png` R = kayalık, G = sığ payı ×255).
Uygulamaya girmez.

**Hedefler (HWSD 2.0, harita birimindeki toprak bileşenlerinin payı):** kayalık payı = kayaya 10 cm'den az (Lithic ve
Nudilithic Leptosol; HWSD 2.0'da ayrı "kaya" birimi yok, çıplak kaya Nudilithic Leptosol); sığ toprak payı = kayaya 50 cm'den
az (bütün Leptosoller). HWSD 2.0'ın kök derinliği neredeyse ikili (29.538 bileşenden 228'i 50-100 cm); sürekli kalınlık
verisi (Shangguan vd. 2017, 250 m) 8,5 GB ve diske sığmadı. Kalınlık bu yüzden iki pay.

**Girdiler (iki dünyada aynı tanım, ~0,033°):** eğim, yerel yükseklik farkı, yer şekli (yukarıdaki), yükseklik, yıllık
yağış ve sıcaklık, en soğuk ay, kaba kuraklık, son buzul çağı buzu, kaya türü (gerçek Dünya GLiM 0,5°, Dünyam kaya taslağı;
6 küme: tortul, gevşek, kireçtaşı, kristalin, bazik, volkanik). Gerçek Dünya örneği: 730 bin piksel, 56°G-72°K, Grönland
hariç. Son buzul çağı buzu gerçek Dünya'da KABA bir elle çizim (ICE-6G parolalı); Dünyam'da yalnız dağ buzulları
(`buzul/_izler.npz`), çünkü kıta buzunun yayılımı henüz belirlenmedi.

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

## Kıta buzunun yayılımı (6 Aralık, deney)

`buzul/kita_buzu.py` → `buzul/kita_buzu.png`. Buzul geçmişinin kütle dengesi ve sığ buz akışı (`buzul/buzul.py`; PDD,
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

## Kıta içi kış yağışı düzeltmesi denemesi (6 Aralık)

Sahibi: "motorun bilinen kusuru düzeltilsin, deneyelim". Düzenek `dogrulama/` (motor gerçek Dünya'da: ETOPO 60″ arazi, kaba
akıntılar `dunya_kur.py`, Dünyam'ın params'ı aynen; WorldClim 2.1 ve Beck 1 km Köppen ile kıyas `kiyas.py`, 1°). Motor
değişikliği `motor/moisture.py` `eddy_baro_k` (varsayılan 0 = kapalı, bit bit eski): gezici girdapların nem taşıması
deniz seviyesine indirilmiş sıcaklığın kuzey-güney eğimiyle büyür (Stone 1972; fırtına yolları kışın güçlü).

**Gerçek Dünya (kara, alan ağırlıklı):**

| ayar | Köppen ana grup | tam sınıf | yıllık yağış r | kış, kıyıdan 0-300 / 700-1200 / >2000 km (model/gözlem) | B payı (Beck %33) |
|---|---|---|---|---|---|
| Dünyam'ın bugünkü params'ı | 0,488 | 0,209 | 0,29 | 0,64 / 0,10 / 0,02 | %68 |
| + eddy_baro_k 8 | 0,529 | 0,209 | 0,27 | 0,84 / 0,56 / 0,31 | %60 |
| + eddy_baro_k 16 | 0,556 | 0,221 | 0,23 | 1,13 / 0,87 / 0,53 | %55 |
| motor varsayılanı (korunum ve bulut düşme süresi kapalı) | 0,621 | 0,233 | 0,45 | 1,01 / 0,44 / 0,38 | %37 |

Yan bulgu: Dünyam'ın bugünkü params'ı (nem korunumu, bulut düşme süresi 2000 s) gerçek Dünya'da motor varsayılanından belirgin
kötü; bu ayarlar Dünya'da hiç sınanmamıştı. Fırtına terimi (`storm_c`) kıta içine etkisiz çıktı.

**Dünyam (0,5°):**

| ayar | sınıfı değişen kara | kara yağışı | ≥50°K Kasım-Mart yağışı | bozkır poligonu: yağış / BS | buzul doruğu buzu (sıfırdan) | bugünkü iklimle sıfırdan buz |
|---|---|---|---|---|---|---|
| bugünkü | | 798 mm | 133 mm | 550 mm / %19 | %5,0 | %0,8 |
| k 8 | %19 | 891 mm | 217 mm | 903 mm / %5 | %9,2 | %2,5 |
| k 16 | %25 | 1026 mm | 287 mm | 1283 mm / %1 | %16,2 | %5,4 |

k 16'da tohumsuz, şişirmesiz bir kuzey örtüsü çıkıyor (50°K kuzeyinin %58'i; -2 K soğuk başlangıçla %74): 2'nin kuzeyi,
1'in kuzeybatı ucu, Mor'un doğu ucu. Bedeli: Tuzak Çanağı'nın yağışı 2,3 katına çıkıyor ve bozkır kalmıyor (girdap nemi
kuru çukurlara da taşıyor, yalnız kışın değil yazın da); gerçek Dünya'da yıllık yağışın uzamsal korelasyonu 0,29 → 0,23;
bugünkü iklimde dağlarda buz (%5,4). Görsel `buzul/kita_buzu_kis.png`.

**Köppen haritası** (`dogrulama/koppen_kiyas.png`, 0,5°): değişim kuzeyde. Kuzey ve Tuzak Çanağı'nda BSk ve Dwb/Dwc'nin bir
kısmı Dfb/Dfc'ye döner (kurak kış kalkar), poligonda BSk neredeyse biter. Güneydeki çöller (BWk, BWh) yerinde kalır, yer yer
genişler. Ana gruplar: bugünkü A 8, B 36, C 18, D 26, E 12; k 8: 7 / 34 / 17 / 30 / 12; k 16: 7 / 32 / 18 / 31 / 12.

**Fizik dışı yanlar (dürüst döküm):**
- Yeni kuralın YÖNÜ fiziksel (girdap taşıması baroklinikliğe bağlı), BÜYÜKLÜĞÜ ayar: k 8'de etkin girdap difüzivitesi ~2,3e6,
  k 16'da ~4,3e6 m²/s; motor notundaki fiziksel değer ~1e6. k 16 gerçekçi değerin ~4 katını istiyor: eksik bir süreci
  (gezici siklonların kendisi) büyütülmüş difüzyonla telafi ediyor. eddy_baro_ref (5 K/1000 km) ve üst sınır (0,5) sayısal seçim.
- Dünyam'da kural mevsim seçmiyor: kara ağırlıklı kuzeyde deniz seviyesi sıcaklığının kuzey-güney eğimi yazın da kışınki kadar
  (medyan 4,8 / 4,5 K/1000 km; Dünya'da kış yazın ~2 katı). Çanak'ın yaz yağışının da artması buradan.
- Önceden var olan ve fiziksel mekanizması olmayan girdi: "İç Deniz mevsimsel genlik" (iç denize elle +4..+10,6 °C, 900 km;
  30 Kasım "çöl ve ada" isteği). Akıntılar elle yazılı (bilerek, CLAUDE.md 2.1). k_itcz 0,3 Dünya'da doğrulanmış 0,2'den
  büyük ve kuşaklar ITCZ ile katı kayıyor (CLAUDE.md 8).
- Buz modelinde buz-albedo yok (bilerek); "tohum" senaryoları şişirmeydi ve kullanılmıyor.

**Mevsim denemesi (eddy_baro_mevsim):** motorun sıcaklık alanında kuzey-güney eğimi mevsimle pek değişmiyor (35-65°K kış/yaz:
gerçek Dünya'da motor 1,2, Dünyam'da 0,94; WorldClim gözlemi 1,7), o yüzden sıcaklıktan türeyen kural kışı seçemiyor.
Mevsim, atmosfer üstü ışınımın kuzey-güney eğiminden alındı (45°K'de kış/yaz ~4,9; üs 0,33 ile gözlenen 1,7'ye iner;
yalnız eğiklik ve yıldan). Gerçek Dünya'da kıta içi yaz fazlası biraz azaldı (1200-2000 km: 1,53 → 1,37), kış biraz arttı.
Dünyam'da etkisi küçük: Tuzak Çanağı k 8'de 903 → 893 mm (yaz 593 → 545, kış 182 → 214), BS %5 → %6.

**Teşhis:** Çanak yağışı mevsimden değil yöntemden artıyor. Girdap karışımı (`grid.smooth`) nemi araziye bakmadan yayıyor: sırtlar
(Çanak Sıraları, Mor) engel değil. Kapalı çanak tanımı gereği nem çukuru olduğu için her karışım artışı oraya su taşıyor.
Gerçekte alçak seviye nem taşınımını sırtlar keser. Sıradaki fiziksel adım: girdap karışımına engellenme (sırt yüksekliğine
göre kısılan komşu karışımı); 23 Eylül'de çöl denemesinde benzeri yazılmıştı (`_col`).


**Engelli girdap denemesi (eddy_engel_m 1000, eddy_engel_serbest_m 600; mevsim 0,33):** girdap karışımı Gauss yerine iki yönlü
üstel süzgeçle, her hücre sınırında geçirgenlik exp(-max(0, |dz| - 600 m) / 1000 m). Gerçek Dünya (1°):

| ayar | Köppen ana | r | kış, kıyıdan 0-300 / 700-1200 / >2000 km | yaz 1200-2000 km |
|---|---|---|---|---|
| bugünkü | 0,488 | 0,29 | 0,64 / 0,10 / 0,02 | 1,10 |
| k 16 mevsimli, engelsiz | 0,553 | 0,23 | 1,22 / 0,96 / 0,57 | 1,37 |
| k 8 mevsimli, engelli | 0,516 | 0,27 | 0,79 / 0,43 / 0,13 | 1,07 |
| k 16 mevsimli, engelli | 0,542 | 0,24 | 0,97 / 0,71 / 0,26 | 1,11 |

Dünyam (0,5°):

| ayar | sınıfı değişen | kara yağışı | ≥50°K kış | Çanak (kış / yaz) | Çanak BS | buzul doruğu buzu | 50°K kuzeyi | bugünkü iklimle sıfırdan |
|---|---|---|---|---|---|---|---|---|
| bugünkü | | 798 | 133 | 550 (52 / 414) | %19 | %5,0 | %16 | %0,8 |
| k 16 mevsimli, engelsiz | %25 | 1032 | 303 | 1217 (349 / 669) | %2 | %16,0 | %58 | %5,4* |
| k 8 mevsimli, engelli | %20 | 869 | 180 | 671 (121 / 450) | %9 | %6,9 | %24 | |
| k 16 mevsimli, engelli | %25 | 989 | 219 | 838 (192 / 506) | %5 | %10,6 | %34 | %3,3 |

(*engelsiz mevsimsiz k 16.) Engel çanağı kısmen korur ama kuzeye giden kış nemini de keser: Dünyam'da kuzey ovalarına giden
nem de sırtların (Çanak Sıraları, Kaynak) üstünden geçiyor. Bozkır ile kıta buzu aynı nemi paylaşıyor; tek bir gezegen çapında
kural ikisini birden vermiyor. Görseller `buzul/kita_buzu_engel.png`, `dogrulama/koppen_kiyas_engel.png`.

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

## Kaynaklar

- RESOLVE Ecoregions 2017 (Dinerstein vd. 2017): https://ecoregions.appspot.com/
- USDA FEIS, ova otlaklarının yangın rejimi: https://research.fs.usda.gov/feis/fire-regimes/plains-grassland-and-prairie

- Stone 1978/1972, baroklinik girdap ısı ve nem taşıması (J. Atmos. Sci. 29): https://doi.org/10.1175/1520-0469(1972)029%3C0405:AASPOB%3E2.0.CO;2
- Beck vd. 2023, Köppen-Geiger 1 km (1991-2020): https://www.gloh2o.org/koppen/

- HWSD 2.0 (FAO ve IIASA 2023): https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v20/en/
- GLiM 0,5° (Hartmann ve Moosdorf 2012): https://doi.pangaea.de/10.1594/PANGAEA.788537

- Dikau vd. 1991, Hammond yer şekillerinin otomatik haritası: https://pubs.usgs.gov/publication/70027890
- Copernicus GLO-90 yükseklik (AWS açık veri): https://copernicus-dem-90m.s3.amazonaws.com
- Esri, geliştirilmiş Hammond katmanı: https://www.esri.com/arcgis-blog/products/defense/defense/new-global-layers-for-local-relief-and-landforms-added-to-the-living-atlas

- Sayre vd. 2014, Küresel Ekolojik Arazi Birimleri: https://www.usgs.gov/publications/a-new-map-global-ecological-land-units-ecophysiographic-stratification-approach
- World Terrestrial Ecosystems 2020: https://www.sciencebase.gov/catalog/item/6296791ed34ec53d276bb293
- Natural England 2014, Peyzaj Karakteri Değerlendirmesi: https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/691184/landscape-character-assessment.pdf
- Karagulle vd. 2017, küresel Hammond yer şekilleri: https://pubs.usgs.gov/publication/70193965
- Hammond ölçütleri, USGS 1991 raporu: https://pubs.usgs.gov/of/1991/0634/report.pdf
- Geomorfonlar (Jasiewicz ve Stepinski 2013), ESRI açıklaması: https://pro.arcgis.com/en/pro-app/3.5/tool-reference/spatial-analyst/how-geomorphon-landforms-works.htm
- GLiM, Hartmann ve Moosdorf 2012: https://doi.pangaea.de/10.1594/PANGAEA.788537
- WOKAM, Goldscheider vd. 2020: https://link.springer.com/article/10.1007/s10040-020-02139-5
- Hasterok vd. 2022, küresel jeolojik iller: https://ui.adsabs.harvard.edu/abs/2022ESRv..23104069H
- Kratonik alanlar (Southam ve Hay 1981), Ulusal Akademiler: https://www.nap.edu/read/1345/chapter/13
- Yapısal denetim ve yatay katmanlar: https://www.columbia.edu/~vjd1/structure_landforms_basic.htm
- Tor ve regolit kalınlığı kararsızlığı (Arizona): https://experts.arizona.edu/en/publications/regolith-thickness-instability-and-the-formation-of-tors-in-arid-/
- McKee 1979, küresel kum denizleri: https://pubs.usgs.gov/publication/pp1052
- Muhs ve Bettis 2003, lös: https://webarchive.library.unt.edu/eot2008/20081106191652/http:/esp.cr.usgs.gov/info/eolian/MuhsBettis2003GSAsp370.pdf
- Lös kökeni ve dünya dağılımı (Darmstadt): https://tuprints.ulb.tu-darmstadt.de/entities/publicationzv/65249b1e-0961-474c-aa84-cb5af93b0881
- Pelletier vd. 2016, toprak ve regolit kalınlığı: https://daac.ornl.gov/SOILS/guides/Global_Soil_Regolith_Sediment
- Shangguan vd. 2017, kayaya derinlik: https://doaj.org/article/ac24c35f17644e3a96eb1635c76e1166
- Kanada Kalkanı (buzul aşındırması, ince toprak, göller): https://thecanadianencyclopedia.ca/en/article/shield
- Staver vd. 2011 ve Hirota vd. 2011, ağaç örtüsü ve yağış: https://researchspace.csir.co.za/bitstream/handle/10204/4802/Staver_2011.pdf , https://gael.univ-grenoble-alpes.fr/sites/default/files/Mediatheque/Files/EC2%C2%B0C%20-%20hirota%26al_2011_science.pdf
