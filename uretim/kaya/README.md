# Kaya illeri

Tektonik hikâyeden kaya illeri ve 16 kaya grubu; uygulamada Yeryüzü > Kaya ("Ana kaya" ve "Yüzey"). Üretici `kaya_taslak.py`
(~1,5 dk): `data/kaya.png`, `kaya_yuzey.png`, `kaya_veri.png` (R = ana kaya + 1, G = il + 1, B = 200 + yüzey çökel türü, 0 örtüsüz), `kaya.json`;
`kaya_veri.npz` (kaba özet, `uretim/gorunum/toprak_kalinlik_dunyam.py` okur), `gorsel/kaya_taslak.png`. Gevşek örtü kuralı gerçek
Dünya'da ayarlandı: `gevsek_ayar.py` (Gerçek Dünya atlasının GLiM ve ETOPO döşemelerini ister) → `gevsek_ayar.json`.
Girdiler: `data/tektonik.json`, `levha.png`, `doku.png` (Köppen), `su.json`, `uretim/buzul/_izler.npz`, sahibin etiketli
haritası (il yerleri koda yazılı). Tektonik, hikâye ya da iklim değişince yeniden koşulur; sonra bitki, toprak, tarım,
hayvan (bitki ve toprak kayayı okur). Araştırma çerçevesi `belge/arastirma/GORUNUM.md` → "2. Kaya türü", "3. Yüzey çökelleri".

## Taslağın gelişimi (6-8 Aralık)

`uretim/kaya/kaya_taslak.py` → `uretim/kaya/gorsel/kaya_taslak.png`. Uygulamaya girmez. Hikâyedeki her olay bir yere ve yaşa bağlandı,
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

**Çerçeve farkı:** etiketli harita ve eski `girdi/tektonik/HIKAYE.md` yer tablosu (18 Aralık'ta silindi, yerine `tarih.json` `yer_adlari`) k5 kaydırmasından ÖNCEKİ çerçevede (kara 60°K..7°G).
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
  eteğinde, çarpışma dikişinde; dağlık pikseller 300 km içinde ona bağlanıyor. Güney omzu `Güneydoğu Kanalı` yarığına bakan kıyı. 18 Aralık'tan beri sınır ad ön ekiyle
  aranır: son paketin ikinci turunda kanal iki sınırda ("Güneydoğu Kanalı" Doğu Dil / Orta, "Güneydoğu Kanalı güney kolu" Doğu
  Dil / Uzun Yarımada); omuz Doğu Dil'in güney yarımadasının batı kıyısında, karanın %0,44'ü (önce %0,46).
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
  ~100 km'ye geldi (18 Aralık'tan beri kural yok: son paket hendeği kendisi kıyının 90 km açığına koyuyor); il artık kuşağın cephesini izler (`("kusak", "Doğu Hendeği")`) ve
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
    paralel kıvrıldığı kısa kesimler dönüşüm (OTF) sınıflanıyordu. Gezegen çapında köprü kuralı (`uretim/tektonik/uygulama.py`
    `KOPRU_KM` 350): baskın sınıfı dalma olan sınırda iki yanı aynı üst levhalı yayla çevrili kısa OTF dizisi de yay verir;
    ardışık kesimler cephe noktaları 90 km'den açılsa da birleşir. Doğu Hendeği yayı 4 parçadan 2'ye (güneydeki 2-4°K boşluğu
    uzun ve gerçek), doğu açığındaki 7 parça 3'e indi.
  - *Platform örtüsü:* kristalin %33,0 ile en yüksek kıtanın (Afrika %28,5) üstündeydi. Kalkanlar gerçekte her yerde açıkta
    değil; alçak, düz kesimlerde genç yatay tortul korunur (Rus Platformu Baltık Kalkanı'nın, Batı Sibirya Sibirya Kalkanı'nın
    üstünde). Kural: ALAN türü ilde kristalin ana kaya (kalkan, dağ kökü, granit, eski kıvrım), ~15 km'de yumuşatılmış yükseklik
    150 km'lik bölge ortalamasından 40 m alçak ve yerel fark 300 m'den küçükse kumtaşı ve şeyl. Dağ illerine uygulanmaz.
  - *Paylar şimdi (yüzey, alan ağırlıklı; Dünya GLiM):* gevşek %28,3 (27,2), tortul %29,9 (34,6), kireçtaşı %5,6 (8,7),
    kristalin %28,1 (21,2; kıtalar 6,2-28,5), bazik %4,4 (4,6), volkanik %3,7 (3,7). Kristalin kıta aralığının üst ucunda.
  - *Toprak ve bitki kayayı okuyor:* `uretim/toprak/toprak.py` açıktaki ana kayadan rendzik Leptosol (kireçtaşı, mermer), Vertisol
    (bazalt, kurak mevsimli düzlük), Solonchak (kurak tuz), Arenosol (çölde gevşek örtü), Leptosol (ofiyolit); `uretim/bitki/bitki.py`
    ofiyolitte ormanı serpantin çalılığına çevirir. Ayrıntı `uretim/toprak/README.md`, `uretim/bitki/README.md`.

**Hikâyede eksik ya da çelişen yerler (varsayımla dolduruldu; 18 Aralık'ta hepsi kapandı):**
- *Kaynak dikişi (çelişki 18 Aralık'ta paketle kalktı):* eski hikâye dikişi bir yerde "2'nin ortasında", bir yerde Tuzak
  Çanağı'nın batısında veriyordu; taslak batıyı esas almıştı. Son paket (`tarih.json`, "Kaynak dikişi") dikişi L biçimli
  veriyor: Kır Çekirdeği'nin batısında kuzey güney (Kaynak Sırası) ve kuzeyinde doğu batı (Uzak Sıra boyunca). İkisi de
  kayada il olarak var; ortadan geçen ikinci dikiş yok.
- *Derin Göl Yarığı (30 MYÖ; son pakette de yer yok; 18 Aralık sahibi görselle: "Bugünkü yer kalsın"):* hikâye yalnız "2'nin içinde, kuzeydoğu güneybatı" diyor. Adı derin gölden; 2'nin içindeki en
  derin göl (`su.json`, bugün 674 m, 57°K 29°D, Boz Kalkan ile Kum Havzası arası) yarığın çukuru sayıldı: eksen gölün ortasından
  KD-GB, ~700 km, yarı genişlik ~55 km, kaya grubu bazalt ve çakıltaşı (karanın %0,1'i). Gölün kendi biçimi KD-GB uzanmıyor
  (doğu-batıya hafif uzun); göl ve yarık uyumu zayıf.
- *Kaçış Bloğu (26 MYÖ):* son pakette ayrı levha (12, Büyük Kaçış Fayı `buyuk_kacis_fayi` ile, sol yanal, ~300 km).
  Kaçış kaya türü değiştirmez (blok kendi kayasıyla kayar), o yüzden kaya haritasında ayrı il yok.
- *Mavi Dağlar kireçtaşı:* 600 MYÖ Ata kenarı kireçtaşının 430 MYÖ dikişte kalması varsayıldı (Mavi'nin mermeri buradan).
  Son paket (`tarih.json`, Ata Okyanusu dönemi) "1 ve 2'nin edilgen kenarlarında kalın kıyı çökelleri … Mavi Dağlar'ın
  kıvrımlı kayalarını oluşturacaktı" diyor; kireçtaşı adı yok. 18 Aralık sahibi görselle: "Kireçtaşı kalsın".
- 1950 MYÖ Boz yayı "gömülü", 3000 MYÖ Yeşiltaş kuşakları kalkanların içinde: yüzeyde ayrı il değil.



Kaynakça: `belge/arastirma/GORUNUM.md` → "Kaynaklar".

## Yüzey çökel türleri (9 Aralık, sahibi: "1 2 3 ü yap"; görünüm profilinin 3. adımı)

Gevşek örtü tek renkti ("çakıl, kum ve kil"). Artık kökenine göre yedi tür (`ORTU_TUR`, `ortu_turu`), harita dokusunun
ızgarasında, gezegen çapında kurallarla, öncelik sırasıyla:

1. **Alüvyon:** nehir koridoru ve delta (eski kural), ayrıca yerel rölyefi `ova_fark`'tan küçük ova (kurakta da: yelpaze
   ve havza dolgusu).
2. **Göl ve tuzla çökeli:** kurak iklimde (BW, BS) tuz gölünün (`su.json`, `tuz`) 25 km çevresi ve çölde kapalı çukur dibi
   (60 km çevresinin ortalamasından 40 m alçak, rölyef < 80 m).
3. **Buzul çökeli:** son buzul çağı buzunun altı ve önündeki `buz_on_km` kuşak, rölyef `buz_on_fark`'tan küçükse
   (`uretim/buzul/_izler.npz`).
4. **Kumul kumu:** çölün (BW) kenarından `kumul_ic_km` içerisi, rölyef `kumul_fark`'tan küçük.
5. **Lös:** toz kaynağının (kum denizi ya da buz) `los_kaynak_km` çevresinde, tropik ve çöl dışında, alçak rölyef.
6. **Yamaç molozu:** yerel rölyef (~45 km pencerede en yüksek eksi en alçak) `yamac_fark` ve üstü.
7. **Karışık ova çökeli:** kalan.

Eşikler gerçek Dünya'da ayarlı (`yuzey_ayar.py` → `yuzey_ayar.json`; elle seçilen başlangıç değerleri `ORTU_AYAR_EL`).

Kodlama: `kaya_yuzey.png` paletinde 33-39 tür, 40-46 aynı türün il sınırındaki koyu tonu; `kaya_veri.png` B = 200 + tür;
`kaya.json` `ortu_turleri` (ad, ne, renk, pay). Renkler ana kaya paletinden ayrı, soluk bir aile (ilk denemede lös ile
kumtaşı, alüvyon ile kireçtaşı karışıyordu). Toprak türü okur (`toprak.kaya_oku(..., tur=True)`): kumul → Arenosol,
kurakta göl ve tuzla → Solonchak, taşkın ovası alüvyon türüyle sınırlı (`uretim/toprak/README.md`).

**Gerçek Dünya'da ayar (9 Aralık, sahibi: "Bu eksikleri, tam olmayanları, uyumluluk sorunları üzerine çalışalım").**
Gözlem GUM v1.0'ın 0,5° ızgarası (Börker vd. 2018; PANGAEA'daki 1,4 GB'lık arşivden yalnız ızgara ve sınıf adları uzaktan
okundu, `gercek/_ham/gum/`). Sınıf kodlarının anlamı yayıncı sayfası erişilemediği için öznitelik tablosunun
açıklamalarından çıkarıldı: A alüvyon, C yamaç, E rüzgâr (Ed, Eu kum; El, Ea lös), G buzul, L göl, P evaporit, O turba,
U ayrılmamış, Du buz (`yuzey_ayar.py` başındaki eşleme). Kapsam Dünyam'la aynı tutuldu: yalnız gevşek örtü kuralının
(`gevsek_ayar.py`) örttüğü hücreler. Bu kapsam önemli: ilk ayar GUM'un bütün hücreleriyle yapıldı, GUM dağlardaki yamaç
çökelini de saydığı için Dünyam'da alüvyonu örtünün %57'sine çıkarıp yamacı %3'e indirdi. Ölçüt doğruluk eksi pay
sapması (yalnız doğrulukla lös siliniyordu, tür başına isabetle %19'a şişiyordu). Nehir koridoru ve tuz gölü bu ızgarada
yok, o iki kol sınanmadı.

Gerçek Dünya'da (gevşek örtünün, alan ağırlıklı), gözlem / önceki elle eşikler / ayarlı ve türün doğru bulunma oranı:

| tür | GUM | önceki | ayarlı | doğru |
|---|---|---|---|---|
| alüvyon | %43,2 | %22,8 | %44,0 | %60 |
| kumul kumu | %37,0 | %33,6 | %41,2 | %68 |
| yamaç molozu | %6,7 | %11,6 | %3,9 | %7 |
| karışık | %4,9 | %19,9 | %3,2 | %4 |
| göl ve tuzla | %3,9 | %3,5 | %3,5 | %15 |
| lös | %2,7 | %8,2 | %2,7 | %1 |
| buzul | %1,6 | %0,5 | %1,6 | %36 |

Uyum %41 → %53 (her yere alüvyon demek %43). Paylar tutuyor; yerini kural yalnız alüvyon, kumul ve buzulda buluyor.
Lösün, yamacın ve karışık örtünün yeri bu girdilerle (Köppen, rölyef, buz) bulunamıyor: lös gerçekte rüzgâr yönüne ve
eski buzul akarsularına bağlı (Mississippi, Tuna, Huang He), bu ızgarada yok.

Not: Börker vd.'nin özetindeki köken payları (alüvyon ~%23, rüzgâr ~%21, buzul ~%20, yamaç ~%16) bütün buzsuz karanın
GUM'udur, kıta buzunun izleri ve dağ yamaçları dahil; Dünyam'ın gevşek örtüsüyle doğrudan kıyaslanamaz.

Dünyam'da ayarlı eşiklerle (gevşek örtünün): alüvyon %50,8, buzul %16,3, kumul %13,6, karışık %8,8, yamaç %5,6, lös %3,6,
tuzla %1,3. Buzul gerçek Dünya'nın aynı kapsamından (%1,6) çok yüksek. Dünyam'ın son buzul çağı buzu
(kıta buzu dahil, karanın %8,8'i; `uretim/buzul/README.md`) altında gevşek örtü kalan yerlerin tamamı buzul çökeli sayılıyor;
gerçek Dünya'da kıta buzunun izleri gevşek örtü kuralının eksi buz katsayısı yüzünden bu kapsamın çoğunlukla dışında. Kumul az: Dünyam'ın çöl kuşağında alçak düzlük Dünya'nınkinden az.

## Renkler (10 Aralık)

Sahibi bütün sınıflı katmanlar için: "Hiç biri güzel gözükmüyor. Okunabilir de değil" (`belge/arastirma/KATMAN_TASARIMI.md`).
Görselle seçtiği "Jeoloji geleneği": kaya grupları ve yüzey çökel türleri jeoloji haritalarının renk geleneğinde
(`GRUP_RENK`, `ORTU_RENK`); il sınırı tonu grubun koyusu olarak kaldı.
