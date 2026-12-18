# DURUM: şu an (her oturumun başında oku, bitirirken güncelle)

Son güncelleme: 18 Aralık 2026. Kalıcı kurallar `CLAUDE.md`'de; 8 Aralık'a kadarki ayrıntılı geçmiş
`belge/gecmis/GUNLUK.md`'de (arşiv).

## Yayında: `tektonik-son` (18 Aralık main'e alındı, sahibi: "Maine al"; `main` (maden-arastirma) üstüne)

Sahibi: "Tektonik katmanı ekteki atlas_tektonik_son paketine göre yeniden kur…", aynı gün üç tur daha; dördüncü (son) tur:
"Ön yay kuralını kapat … Uyum farkları kabul … Eşik'te volkan yayı yok … 19°G'deki Doğu / Güney sınırı dönüşüm fayı … doğrula
… Anahtarlar, alan adları, levha kimlikleri ve tuval boyutu donduruldu. Zinciri koş." Ayrıntı `uretim/tektonik/README.md` "SON PAKET".
- **Girdi:** `girdi/tektonik/` paketin son sürümü (`PAKET.md`; `sinirlar.json` anahtar, ad, tur, ust, alt, kesim adı ve
  dalma alanı, dalma_kesimleri; `tarih.json` yer_adlari; `hendek_olcum.json`; `gecmis/`, `bloklar/`, taban yaşı). Eski 8k
  kimlik, uzak okyanus, hikâye tabloları ve `HIKAYE.md` silindi. Paket donduruldu: anahtar, alan adları, levha kimlikleri ve
  tuval boyutu değişmeyecek (ad ve açıklama metinleri değişebilir).
- **Model:** levha kimliği paketin tuvalinden olduğu gibi; ön yay kuralı kaldırıldı (kod silindi). Üst levha paketin `ust`
  alanından. Uyum 0,914 (paket 0,913); kalan sınır başına farklar ölçüm yönteminden, sahibi kabul etti. Yay kuşağı yalnız
  `dalma_kesimleri`'nde: Doğu Hendeği ve kolları, Ada Hendeği, Sarı çarpışmasının 6°K güneyi; Eşik'te yay yok (paket de öyle).
- **Taban yaşı:** 19°G'deki Doğu / Güney dönüşüm fayında yaş sıçraması yok (doğrulandı); karşılığı 17,4°D'de Güney Levhası
  içinde ~80 My'lik kuzey güney basamak (kırık kuşağı izi, yalnız Okyanus tabanı görünümünde).
- **Uygulama:** Levhalar katmanında üç görünüm (Levhalar | Kabuk blokları | Okyanus tabanı), lejant panelinde Geçmiş
  (zaman çubuğu, 91 yaş). Yeni veri `blok.png`, `taban_yasi.png`, `tektonik_gecmis.json`; `sw.js` v36.
- **Aşağı katmanlar:** kaya sınırları ve kuşağı paketin `anahtar`ıyla arar, bulunamazsa hata verir. Dördüncü turda kaya, bitki, toprak, tarım, hayvan, maden, görünüm, sade yeniden koşuldu (su zinciri gerekmedi; `derinlik.py` sahibin 16k haritasından, değişmedi). Kural kalkınca hendek kıyıdan biraz açıldı: Doğu Yay Dağları %1,42 → %1,15, Andosol %2,18 → %2,09, porfiri ve epitermal yataklar %1,63 → %1,39; Mor %1,97, Sarı %1,61, Güney omzu %0,44 değişmedi; biyom ve tarımda en çok 0,1 puan. Tuzak Çanağı bozkır biyomu %43,18, bozkır sürüleri %39,67 (değişmedi). Test 70/70.
- **VARSAYIM (sahibine söylendi):** blok renkleri (önizlemeye gözle yakın).

## Önceki: `maden-arastirma` (17 Aralık main'e alındı, sahibi: "Maine al"; `main` (bitki-biome1) üstüne)

Sahibi: "Mineral ve maden katmanı yapmayı düşünüyorum…", "Araştırmanı yap o zaman…", kararlardan sonra "Başla".
- **Araştırma:** `belge/arastirma/MADEN.md` (yatak türleri, tektonik ortam, iklim, korunma, 16-17. yüzyıl madenciliği,
  MRDS, yöntemler; §11 sahibinin kararları, §12 17. yüzyıl süzgeci, §13 kurulan katman, §14 ikinci sürüm).
- **Katman:** `uretim/maden/maden.py` (~1 dk; kaya, buzul ve su zincirinden sonra), `uretim/maden/README.md`. 16 aile,
  24 tür; maden illeri karanın ~%20'si, 876 yatak, 1.845 damar. Uygulamada Yeryüzü > Maden, üç görünüm "İller | Yataklar |
  Damarlar" (sahibinin seçimi). İller uzakta genelleştirilmiş, yakında alacalı ayrıntılı harita (aynı renkler); yataklar ve
  damarlar yakınlaştıkça küçükleriyle çoğalır; lejantta aileye dokununca haritada yalnız o kalır. 17. yüzyıl görünümü
  ikinci sürümde kalktı (sahibi: "modern-17.yy ayrımına gerek yok"). `sw.js` v35. Uygulama testi 69/69.
- **Lejant süzgeci bütün sınıflı katmanlarda** (sahibi: "Lejant harita işini aynı bu dalda, bitki, tarım, hayvan, vb işe
  yarayacak katmanların hepsine uygula"): bitki, toprak, kaya, görünüm türleri, tarım sistemi ve ekin, hayvan; sınıfa
  dokununca haritada yalnız o kalır (`uygulama/README.md` "Arayüz"). Sürekli ölçekler süzülmez. Test 69/69.
- **Gerçek Dünya:** laterit kuralı MRDS'ye karşı sınandı (`uretim/maden/gercek_sina.py`): iklim terimi 2,9 kat kaldıraç;
  yükseklik terimi kıyı lateritlerini kaçırdığı için gevşetildi. Öbür aileler hikâyeye dayandığı için sınanamadı.
- **VARSAYIMLAR (sahibine söylendi):** `IL_ORTAM` tablosu (illerin ortamı ve yaşı; Kaynak Sırası, Kızıl kenar kuşağı,
  Köz mikro kıtası yorum), Tuzak Çanağı altında ince tuzlu platform, damarların yeri ve doğrultusu, Ak Kalkan güney kenarında bantlı demir havzası
  (HIKAYE.md değişmedi), Köz kömürü ve Batı kıyısı petrolü, simgelerin yeri ve boyu.
- **Açık:** bataklık demiri ve kimberlit yalnız yatak (alan değil). Dal birleşti; sahibi GitHub → Branches'tan silebilir.

## Yayında: `bitki-biome1` (17 Aralık main'e alındı, sahibi: "Tamam maine al"; `main` (akinti-hareket) üstüne)

Sahibi: "Bunları düzeltelim" (bitki katmanının iki açık eksiği: BIOME1 eşikleri hiç denetlenmemişti, README'nin pay tablosu
27 Eylül'den kalmaydı). Ayrıntı `uretim/bitki/README.md` "BIOME1 denetimi".
- **Eşikler:** makalenin Tablo 1 ve 2'si, onları aynen basan Szelepcsényi vd. 2022'yle karşılaştırıldı (asıl makalenin açık
  kopyası bot korumalı). Tek yazım hatası: serin ot/çalı GDD5 ≥ 500 olmalıydı, kodda GDD0 ≥ 500 vardı; düzeltildi.
- **Etki:** Dünyam'da biyomu değişen kara %0,045 (bozkırdan tundraya); Tuzak Çanağı'nda bozkır biyomu %44,95 → %44,83, bozkır
  sürüleri %42,77 → %42,72. Gerçek Dünya'da biyom uyumu %54,52 → %54,54 (değişen yerde gözlem çoğunlukla tundra). Eski
  eşikle koşu yayındaki bitki verisini bayt bayt verdi.
- **Değiştirilmeyen, sahibin kararı:** BIOME1'in iki biyom birleşimi kodda yok. Serin iğne yapraklı orman (gerçek Dünya'da
  karanın %3,3'ü) tayga sayılıyor, soğuk karışık orman (%0,55) serin karışık orman. Birincisi serin karışık orman sayılsaydı
  gerçek Dünya uyumu ~0,3 puan artardı; ikisi de bitkiden aşağı bütün katmanlara dokunur.
- **Yeniden koşulan:** bitki, toprak, tarım (tarim.py, sistem.py), hayvan, gorunum.py, ortak/sade.py. Gerçek Dünya atlasının
  döşemeleri yeniden üretilmedi (aynı kodu kullanır, ham veri ~4 GB; fark %0,04).
- README pay tablosu güncel (ince ızgara); `bitki.py` her koşuda basar. Uygulama testi 69/69.

## Yayında: `akinti-hareket` (17 Aralık main'e alındı, sahibi: "Maine al"; 15-17 Aralık; `main` (tuval-16k) üstüne)

Sahibinin istekleri sırayla: "Akıntıları da hareketli hâle getirelim aynı Gerçek Dünya kısmında olduğu gibi", "Hız da
ekle", "Direkt gerçek dünyadaki yaptığın gibi iki başlık ikisi de ayrı olsun", "Hani bütün dünya sularını kaplayan akıntı
görüntüleri varya, o şekilde", "Çok kaba bu çizgiler", "Bariz şekilde dünyamdaki kıyıları takip etmiyor, ayrıca varyant da
yok hepsi aynı gözüküyor tek bir yönde gidiyorlar" (17 Aralık).

- **Dolaşım paneli iki ayrı gösterim:** Rüzgâr | Akıntı. Rüzgâr'da yalnız rüzgâr (zemin seçimi ve Hareketli düğmesi
  eskisi gibi). Akıntı'da parçacıklar bütün denizde kendiliğinden akar (Gerçek Dünya'daki şamandıra akıntısı gibi),
  zemin deniz sıcaklığı; balon ve kart noktadaki cm/s ve yönü okur.
- **Akıntı alanı hesaplanır** (`uretim/iklim/akinti_alan.py`, yöntem ve ayar `uretim/iklim/README.md`): motorun aylık
  rüzgârından Stommel jiri + Ekman sürüklenmesi, gezegen çapında tek kural, katsayılar gerçek Dünya'da şamandıra
  verisiyle ayarlandı (u-v ilişkisi r 0,56, yön uyumu 0,64, hız oranı 1,06). Çıktı `data/akinti.png` (`uret.py`, veri.yml
  kendisi üretir). Motorun sıcaklık hesabına GİRMEZ; deniz sıcaklığını hâlâ elle çizilen akıntılar belirler.
- **Elle çizilen dört akıntı alana işlenir:** yolun yumuşak eğrisi boyunca, motorun sıcaklık desenindeki ağırlıkla.
  Hızları VARSAYIM (`girdi/dunyam.currents.json` `_hiz`: 80, 20, 30, 25 cm/s). Ekvator soğuk dili ve iç deniz genliği
  akış değil, işlenmez.
- **Kaba çizgi düzeltmesi:** yol köşelerinde yön sıçraması ve tek hücrelik kıyı sıçramaları giderildi (eğri yol,
  ağırlıklı ortalama, 1 hücre Gauss); parçacıklar 3 alt adım ve orta nokta yöntemiyle ilerler. En hızlı hücre 151 → 92 cm/s.
- **Kıyı ve girdap (17 Aralık):** alan ~0,5° ızgarada; kıyıdan geçen ve ıraksayan kısım izdüşümle atılır (akım kıyı
  boyunca döner); durağan girdaplar eklenir, şiddeti gerçek Dünya şamandıra verisinden ölçülen kuralla (4 + 0,5·L cm/s),
  yerleri belirlenimci gürültü (VARSAYIM). Parçacıklar haritanın ince kara maskesinde ölür (önce 0,75°'lik kaba hücre
  denizse karaya taşıyordu).
- **Sınır:** Dünyam'ın motor rüzgârı açık denizde boylamca düzgün ve kara az, bu yüzden büyük ölçekli akış uzakta kuşaklı;
  çeşitlilik girdaplardan ve kıyıdan. Adalar çevresindeki net dolaşım çözülmez; Ekman yükselimi görünmez.
- `sw.js` `AD` v33 (`akinti.png` önbellekte), `yayinla.sh` `akinti.png`'yi kopyalar. Uygulama testi 69/69.

## Yayında: `tuval-16k` (14 Aralık main'e alındı, sahibi: "Maine al"; 14 Aralık; sahibi: atlas_ana_paket_6 ve EGRI.md; `main` üstüne)

- **Girdi:** tuval 16k'dan yeniden üretildi (her tuval pikseli 16k ayak izinin metre alan ortalaması, yalnız kara pikselleri);
  `max_elev_m` 5550 -> 6783 (Mor zirvesi; 16k'da sahibin 8000 m beyaz pikselleri var, ortancayla temizlenirse 6186,5). Sahibin
  16k eğrisi `girdi/tektonik/kayit.json` `egri_16k`: kara m = 8000 x ((g - 14642) / 50893)^2, deniz m = -6840 x (1 - g / 14642)^(1/0,607);
  kara eşiği 15000 -> 14642. Kabartma görseli aynı.
- **Kod:** `doku._egri_16k` ince yükseklikte tuvalden öğrenilen eşlemenin yerini aldı; `tektonik/derinlik.py` deniz tabanını
  sahibin eğrisiyle çevirir (derin taban ~1,4 km -> ~5,2 km; yalnız derinlik katmanı, motorun denizi değişmedi).
- **Tuval farkı:** ortak kara ortalaması 778 m aynı, piksel farkı std 76 m; volkan pikseli 2297 -> 3493 m; kıyıda ~2.200 piksel
  yer değiştirdi, kara payı %6,463 -> %6,467, deniz pikselleri aynı.
- **Ölçümler (`main`'e göre):** kara yağışı 724 -> 727 mm; 0,25° Köppen kara alanının %1,86'sında değişti, hiçbir sınıf payı
  0,1 puan oynamadı; volkan adası (132 hücre) Aw 78 -> 77, BWh 17 -> 16. Kaynak tohum/eşik 667 -> 557 m. Bitki ve hayvan payları
  en çok 0,6 puan (ılıman orman +0,6, savan sürüleri -0,5, sulak alan -0,5); toprak <0,3; tarım: buğday 33,8 -> 33,2. Tuzak Çanağı
  bozkır biyomu 42,3 -> 43,2, bozkır sürüleri 38,9 -> 39,7. Nehir 1660 -> 1668 kol, en uzun düz koşu 99 km (aynı). İç tutarlılık
  12/12, uygulama testi 65/65. İnce yüksekliğin en yükseği 6.510 -> 7.936 m idi (Mor'daki 8000 m ak pikseller).
- **Ortanca temizliği** (sahibi: "Ortanca temizliği dediğin şeyi yap"): 16k'daki 7 ak piksel ak olmayan 3x3 komşularının ortancasıyla
  değişti (4.413-5.775 m); tuvalin 5 kara pikseli yeniden hesaplandı (Mor zirve pikseli 6783 -> 5749 m), max_elev_m 6066,4. Zincir
  yeniden koşuldu: ince en yüksek 7.079 m (16k'da ak olmayan sivri pikseller kaldı, en yükseği 7.759 m), kara yağışı 727 mm,
  Tuzak Çanağı 43,2 / 39,7, nehirler aynı; iç tutarlılık 12/12, test 65/65.

## Yayında: `ince-16k` (14 Aralık main'e alındı, sahibi: "Maine al"; 13 Aralık; sahibi: "Sönümleme olayını çözmenin bir yolunu bulalım", sonra "İnce yüksekliği 16k'dan alma düzeltmesini ayrı dalda uygula"; `volkan-ic-deniz` üstüne)

- **Sorun:** 16k'nın gri ölçeği metreye doğrusal değil (dışbükey); 2 Aralık'tan beri ince yükseklik "tuval + 16k ayrıntısı x tek
  doğrusal eğim" idi. Bu ova ayrıntısını büyütüyor, dağ ayrıntısını küçültüyor, tuval ile 16k'nın yerel uyuşmazlıklarını
  (v33 volkanı: tuval pikselinde 2.297 m, 16k ayak izi ortalaması 2.938 m) ince katmana taşıyordu.
- **Değişiklik (`uretim/iklim/doku.py`):** `_esleme_16k` gri->metre eşlemesini her koşuda tuvalden öğrenir (50 km'ye yumuşatılmış
  iç kara, 60 kantil kutusu, artan; alt uç kara eşiğine 0,5 m ile bağlı, üst uç son 6 kutunun doğrusu). `_ince_metre` karada
  (16k kara payı >= 0,5) ince pikselin 16k ayak izindeki kara piksellerinin eşlenmiş ortalamasını verir; deniz ve kıyı eski yol.
  Tuval ve 0,25° motor değişmedi; değişen yalnız ince katmanlar (doku, ayrıntı, su ağı, yaşam katmanları, görünüm).
- **İlk koşuda hata:** eşleme ilk kutunun altında sabit 26 m kalıyordu (15.000-17.300 gri, karanın %4,7'si); düz tabanda D8
  nehirleri 45 derecelik düz çizgiler çizdi (en uzun düz koşu 66 -> 181 km). Alt uç kara eşiğine bağlanınca düzeldi.
- **Ölçümler (`volkan-ic-deniz`'e göre):** volkan ince zirvesi 2.947 -> ~4.040 m (zirve BWk kalır: Köppen'de B, E'den önce);
  Mor ince en yüksek 6.510 m. Nehir: 1728 -> 1660 kol, göl 66 -> 66, delta 168 -> 166; en uzun düz koşu 66 -> 99 km (bir k4 kıyı
  ovası kolu, 7,3°B 6,5-7,5°K), >=40 km düz 10 -> 13, >=25 km 149 -> 154. Bitki, hayvan, tarım payları <0,5 puan; toprak:
  Fluvisol +1,1, Luvisol -1,0, Ferralsol -0,9, Podzol -0,9, Regosol +0,5. Tuzak Çanağı bozkır biyomu 42,4 -> 42,3, bozkır
  sürüleri 38,8 -> 38,9. İç tutarlılık 12/12, uygulama testi 65/65.

## Yayında: `volkan-ic-deniz` (14 Aralık `ince-16k` ile birlikte main'e alındı; 13 Aralık; sahibi: "İç denize bir Volkan kuşağı istiyorum", sonra v33 paketleri "Birkaç volkan ekledim"; `main` (v28) üstüne)

Kural: tektonik yay eşiği `YAY_ESIK` 1,0 → 0,5 cm/yıl (`uretim/tektonik/uygulama.py`). Hikâyede 10 MYÖ Ada yayı volkanları var ama Ada
Hendeği yalnız 0,6-0,7 cm/yıl yaklaştığı için eski eşik yayı kaçırıyordu; 0,5 ile yalnız Ada Hendeği eklenir (5 → 7 kuşak; 14 ve 6 noktalık
iki kuşak, 0,7 cm/yıl), başka yer değişmez. Yeni kuşak orta adanın güney açığında, ön çizgisi (atlas çerçevesi) 15,7-12,9°B / 26,2-26,3°K
ve 10,9-5,4°B / 24,9-27,5°K; ön çizginin %57'si ve %17'si karaya denk geliyor.
Girdi: `atlas_ana_paket_5` (v33), `merak_16k_v33`, tektonik paket 5. v31-v33: Ada yayının en büyük volkanı (16k x 7665, y 3133, yaklaşık 10,2°B
24,7°K) 1.587 → 4.300 m (Tambora 1815 öncesi), çevresine kül ve lav ovası (ortanca 174 → 145 m); diğer iki volkan 1.519 ve 917 m. Tuvalde
403 piksel değişti, kıyı, deniz, kayıt ve en yüksek nokta (5.550 m) aynı. Tektonik paket 5: 40 MYÖ Uzun Yarımada çarpışması ve 30 MYÖ eski
sıra aşınır eklendi, 6 MYÖ Uzun Yarımada sırtı çıkarıldı. Bütün zincir koşuldu (iç tutarlılık 12/12, uygulama testi 65/65).
Ölçüm (0,25° motor koşusu, v28 → v33; volkan adası = 23-26,5°K, 13-8°B kara, 31 hücre): atlas hücresinde en yüksek nokta 237 → 2.163 m (4.300 m'lik
tepe 0,25° hücrede (~28 km) 2,2 km'ye sönümleniyor), ortalama yükseklik 70 → 447 m; yağış 1.120 → 771 mm, yıllık sıcaklık 24,5 → 22,6°C, en soğuk ay 20,3 →
18,3°C; Köppen Aw %100 → Aw %55, BWh %32, BWk %6 (yağış azaldı: model yüksekliği artırınca yağışı artırmadı; nedenini ayrı incelemedim). Çevre karada
(20-32°K, 18-4°B) yağış 645 → 626 mm, sınıfı değişen %6,0. Bütün kara yağışı 725 → 724 mm, sınıfı değişen %0,34. Kaya: karanın %0,23'ü
değişti (7.337 piksel), en büyük küme adada ve yayın çevresinde (1.876 piksel). Dünya geneli pay değişimi ≤ 0,1 puan; Tuzak Çanağı bozkır
%42,4 ve sürüler %38,8 (değişmedi). Tektonik Bird uyumu (ayrılma sınırları): Kuzey / Ada Bloğu %46, Doğu Dil / Uzun Yarımada %71, Orta Blok / Doğu Havza
%61 (değişmedi), Doğu Dil / Orta Blok %100. Ölçülmedi: yeni kuşağın kaya ve toprakta (yay kayası, Andosol) tam hangi hücreleri değiştirdiği.
Birleştirmek sahibinin kararıdır.

## Yayında: `arazi-ana-28` (13 Aralık; sahibi: v28 paketleri, sonra "main'e al bunu"; `arazi-ana-26` (v26) üstüne, ikisi birlikte main'de)

Girdi: `atlas_ana_paket_4`, `merak_16k_v28` (iki kez gelmişti, birebir aynı), tektonik paket yok (paket 3 kalıyor). v27: Sarı Ön
Havzası'nın doğusunda yarımada ile ova arasında aşınmış çarpışma sırası (Güney Ural dokusu; platoda en çok +260 m); v26 yükseltisi
korunuyor. Paketin MESAJ.md'si "kara farkı 0" diyor ama tuvalde v26'ya göre 381 piksel kıyı değişti (287 denizden karaya, 94 karadan
denize; `ozet.json` 10.797 ve 809 yazıyor). En yüksek nokta 5.540 → 5.550 m, eğri 5.550: bütün kara yeniden kodlandı (ortalama +45
gri, yaklaşık +4 m); bu yüzden 425 bin piksel "değişmiş" görünüyor. Kayıt paketinki (`kayit.json`; IoU paket 0,9750). Bütün zincir koşuldu
(iç tutarlılık 12/12, uygulama testi 65/65). Ölçüm (0,5° motor koşusu, v26 → v28): sıra bandı ve çevresi (6,6-16°K, 8,1-3,6°B) yağış 1.205 →
1.205 mm (değişmedi), yıllık sıcaklık 21,32 → 20,99°C, en soğuk ay 17,91 → 17,58°C, Aw %47 → %44, Cwb %17 → %23, Cwa %25 → %22, sınıfı
değişen %9,4. Savan çekirdeği (7,5-14,5°K, 11°B-1,5°B): Aw %39 → %38, yağış 1.182 → 1.180 mm. Bütün kara: yağış 777 → 772 mm,
sınıfı değişen %1,9; kara hücresi 12.405 → 12.412 (11 hücrelik maske farkı); A/B/C/D/E 8,9/32,5/19,6/30,1/8,8 → 8,8/32,4/19,9/30,0/8,8.
Tuzak Çanağı: bozkır biyomu %42 (değişmedi), bozkır sürüleri %38 → %39. Kaynak eşiği tohumu 680 m (değişmedi). Yani sıra yağış
gölgesi yapmıyor, yalnızca bandı yaklaşık 0,3°C soğutuyor. Savan ovanın kıyı kuşağında kalmaya devam ediyor.

## Yayında (ara adım, v28 ile aşıldı): `arazi-ana-26` (13 Aralık; sahibi: v26 paketleri, sonra "Zinciri tamamen koş"; `main` (v25) üstüne)

Girdi: `atlas_ana_paket_3` (v26; Merak v25 üstüne) ve tektonik paket 3 (paket 2 ile birebir aynı). Tuvalde yalnız 13.768 piksel
değişti (satır 790-971, sütun 1896-2060): Sarı Sıradağları'nın doğusundaki ova Uzun Yarımada'ya kadar toplamsal +600 m (iç kesimde),
kıyıdan 100 km'lik rampayla 0'dan açılır; bölge ortalaması 462 → 875 m. Kıyı, deniz ve en yüksek nokta (5.540 m) aynı. Paket Merak 16k
v26 getirmedi; v25 16k kalıyor (kıyı aynı). Tektonik adımlar koşulmadı (girdi aynı). Zincir: ayrıntı, buzul, su, kaya, bitki, toprak,
tarım, hayvan, görünüm, sade; iç tutarlılık 12/12, uygulama testi 65/65.
Amaç ovanın savan olmaktan çıkması (sahibi: "Şu bölgeyi savandan çıkarmak için yüksekliği artırsak"). Sonuç, çekirdek kutuda
(7,5-14,5°K, 11°B-1,5°B): Köppen Aw %67 (biraz geniş kutuda, v25) → %40,9; Cwa %33,2, Cwb %21,0, BSh %4,9; kalan Aw kıyı kuşağında
(kıyıya ortanca uzaklık 170 km, en soğuk ay 20,0°C). Bitki: "Tropikal kuru orman ve savan" %84 → %41, "Kuru ağaçlık ve açık orman"
%10 → %52. Hayvan: Savan sürüleri %91 → %93 (değişmedi; topluluk sınıfı sıcaklığa değil neme bağlı). Dünya geneli: A %10,2 → %9,2,
C %18,2 → %19,2; Tuzak Çanağı bozkır biyomu %41,7 ve sürüler %38,4 (değişmedi); Kaynak eşiği tohum 680 m (değişmedi); Savan sürüleri
(dünya) %20,0 → %19,8. Kıyı kuşağı yeterince yükselmediği için savan orada kaldı; paket "YUKSELTI_M" ve rampa uzunluğunu ayarlamayı öneriyor.
Birleştirmek sahibinin kararıdır.

## Yayında: `arazi-ana-25` (13 Aralık; sahibi: "Bunlarla dene", sonra "main'e al bu son yaptığımızı"; v25 paketleri, `arazi-ana-11` üstüne, ikisi birlikte main'de)

Girdi: `atlas_ana_paket_2` (Merak v25), `merak_16k_v25`, `atlas_tektonik_paket_2`. Tuvalde yalnız 3.215 piksel değişti (satır
532-610, sütun 1973-2120): Kaynak Sırası'nın güneyindeki kıyı sırası yerine hikâyeye bağlı Dinar tipi çok sıralı kuşak (v23-v25;
16k x 7830-8100, kıyıdan 110-190 km içeriye, 1.500-3.600 m). Kara maskesi, en yüksek nokta (5.540 m), kayıt ve tektonik paket
(HIKAYE.md, levha kimliği, tablolar) `arazi-ana-11` ile birebir aynı. Zincirin tamamı koşuldu (iç tutarlılık 12/12, test 65/65).
Ölçümler (alan ağırlıklı; `main` → `arazi-ana-11` → bu dal): kara payı %6,30 → %6,45 → %6,45; kara yağışı 735 → 743 → 734 mm;
A/B/C/D/E 9,5/33,9/18,9/28,7/9,1 → 10,2/34,2/18,3/28,6/8,7 → 10,2/34,5/18,2/28,4/8,8. **Bozkır geri geldi:** Tuzak Çanağı'nda
bozkır biyomu %43,4 → %36,0 → %41,7, bozkır sürüleri %39,2 → %32,8 → %38,4; poligon yağışı 569 → 632 → 584 mm, BS %15,2 → %13,8
→ %15,4. Kuşağın bulunduğu bant (38,4-42,9°K, 7,1°B-11,9°D, kara) yağışı 669 → 931 → 755 mm, bandın poligonla kesişimi 312 → 531 →
315 mm. Yani v14-v20 kıyı sırasının bozkıra getirdiği nem, çok sıralı kuşakla büyük ölçüde geri alındı (yağış gölgesi). Kaynak
eşiği: tohum 680 m, çanağı kapatan eşik yok (değişmedi). Ölçülmedi: kuşağın hangi sütunda yağışı sızdırdığı (paket soruyor), kuşak
içindeki hücre bazlı yağış ve biyom profili.
Telefonda görülen bozkırı kesen çapraz orman şeridi v21 verisindeydi (`arazi-ana-11`); v25'te hiçbir katmanda ve ölçekte yok.

## Yayında (ara adım, v25 ile aşıldı): `arazi-ana-11` (12 Aralık; sahibi: "Bunlarla yap tekrar", v21 paketleri)

Girdi: `atlas_ana_paket` (v21; paket 11 / v13 üstüne v14 Kaynak Sırası güneyi kıyı şeridi, v17 Kaynak Sırası'nın güneybatı ucu,
v18 bütün kıyılar sahibin ilk maskesine, v19 İç Deniz kuzey kıyısı, v20 Uzun Yarımada Apenin dokusuyla ve ucundaki ada 17 km
uzağa), Merak 16k v21, tektonik paket (HIKAYE.md, levha kimliği, tablolar). Tuval `main` çerçevesinde geldi (kaydırma yok);
10.601 piksel denizden karaya, 806 karadan denize (paketin MESAJ.md'si 10.526 ve 829 yazıyor; `ozet.json` ve tuvalden sayılan
10.601 ve 806). En yüksek 5.440 → 5.540 m. Kayıt paketinki (`girdi/tektonik/kayit.json`); IoU paket 0,9755, bizim ölçüm 0,9854.
Bütün zincir koşuldu (iç tutarlılık 12/12, uygulama testi 65/65). Ölçümler (alan ağırlıklı, `main` → bu dal):
kara payı %6,30 → %6,45; A/B/C/D/E 9,5/33,9/18,9/28,7/9,1 → 10,2/34,2/18,3/28,6/8,7; kara yağışı 735 → 743 mm.
**Bozkır (istek) düştü:** Tuzak Çanağı'nda bozkır biyomu %43,4 → %36,0, bozkır sürüleri %39,2 → %32,8; poligon yağışı 569 → 632 mm,
BS %15,2 → %13,8, Dfb %37,5 → %40,5. Kaynak eşiği: çanak tabanından (46,7°K 4,8°D uygulama çerçevesi) denize en düşük yol tohumu
aşmıyor, tohum 680 m (`main` 667 m). Orta ada: 934 → 1.146 hücre (0,62 → 0,76 Mkm²), yağış 917 → 685 mm, Csa %47 → %40, Csb
%30 → %27, BSh %14 → %18, yeni BWh %6 ve BSk %3. Ana kıta kıyı kuşağında (2 hücre) yağış 1.052 → 1.067 mm, iç kısımda 677 → 690.
Ölçülmedi: Kaynak Sırası güneyi şeridinin ayrı yağış ve biyom değişimi, orta adanın en yüksek dağlarının ayrı etkisi (ada
ortalaması yağış %25 düştü). Tektonik Bird uyumu (ayrılma sınırları): Kuzey/Ada Bloğu %47, Doğu Dil/Uzun Yarımada %71,
Orta Blok/Doğu Havza %61, Doğu Dil/Orta Blok %100 (`uretim/tektonik/README.md`).
Bozkır payı düştüğü için v25 ile değiştirildi; iklim ayarına dokunulmadı.

## Yayında: `plato-kolu-kaldir` (12 Aralık; main'e alındı, sahibi: "Al")

Sahibi, ekran görüntüsüyle: "Şu nehir çok düz. Ayrıca … sadece aşağı akmıyor", sonra "Kaldır". Sebep 27 Eylül'deki kurgu plato kolu
(`uretim/su/README.md`); kural ve onun tatlı ve tuz gölü kaldırıldı, su ve aşağısı yeniden koşuldu (iklim önbellekleri paket 9'unki;
`izler.json` bayt bayt aynı çıktı). Paylar 0,5 puandan az değişti; bozkır %43,4 ve %39,2.

## Yayında: `gercek-esitleme` (11-12 Aralık; sahibi: "gerçek dünya kısmına eklemediğimiz şeyleri ekle"; 12 Aralık main'e alındı, sahibi: "main'e al hepsini", görselle: "Yalnız gercek-esitleme")

`profil-hazirlik` üstünde. Dünyam'da olup Gerçek Dünya atlasında olmayanlar eklendi (`gercek/README.md`): **Levhalar**
(Bird 2003 PB2002, 52 levha, sınır türü, dalma dişleri, 1.209 Holosen volkanı), **Toprak** (SoilGrids gözlemi Dünyam'ın 21
türünde ve Dünyam'ın toprak modeli; uyum %48), **Bitki → Örtü yapısı** (gözlem ve model; uyum %64), **Kaya → Yüzey** (GLiM +
GUM çökel türleri), **nehirler debiyle** (HydroRIVERS, Dünyam'ın kol ve kademe kuralları; su tasarımının 6. aşaması).
**Donma düzeltmeleri** (12 Aralık, sahibi: "piksellik kapalı olduğu zaman aşırı donuyor"): asıl sebep debili nehirlerin
derece uzayındaki büyük yollarla çizilmesiydi (GPU'lu tuvalde tek kare ~30 s); ayrıca hareket sırasında yumuşatma yok, yıllık
sıcaklık ve yağış rengi tablodan, kadran yalnız elle kaydırmada seçer, pencere boyu değişince görünüm korunur (`gercek/README.md`).
`arazi-ana-10` (paket 10 denemesi) main'e ALINMADI; nehirlerin dik ve paralel akması için sahibinin göndereceği bekleniyor (yerini `arazi-ana-11` aldı).

**Görünüm** (12 Aralık, sahibi: "Görünüm'ü de gerçek dünyaya ekle"): Dünyam'ın kuralları `gorunum.py` `turle()`'ye ayrıldı,
gerçek girdilerle çağrılır (Dünyam çıktısı bayt bayt aynı); buzul izi ve delta vekil, 70 türün 64'ü var. Test 65/65.

## Yayında: `profil-hazirlik` işleri (10 Aralık main'e alındı; sahibi: "main'e al")

Sahibi (9 Aralık): görünüm profilinden önce kalan işler için "1 2 3 ü yap 4 için beni bekle".
1. **Su ağı bugünkü iklimle yeniden üretildi** (`uretim/buzul/_iklim_bugun025.npz`): 1.954 → 1.735 kol, 55 → 56 göl,
   154 → 134 delta; kaya, bitki, toprak, tarım, hayvan ardından koşuldu. Paylar en çok 1,3 puan oynadı (Fluvisol %17,8 →
   %16,5); Tuzak Çanağı bozkır biyomu %43,7 (aynı), bozkır sürüleri %38,1 → %39,5.
2. **Bitki örtü yapısı** (`uretim/bitki/yapi.py`, gerçek Dünya'da ayarlı `yapi_ayar.py`; RF 1999'a uyum %65): yedi sınıf,
   `data/bitki_yapi.png`, uygulamada Bitki → "Örtü yapısı". Dünyam: kapalı orman %32,8, açık ağaçlık %14,7, otlak %15,8,
   seyrek %19,9.
3. **Yüzey çökel türleri** (`uretim/kaya/kaya_taslak.py` `ortu_turu`): alüvyon, kumul, lös, buzul, yamaç, tuzla, karışık;
   GUM köken paylarıyla karşılaştırıldı (`uretim/kaya/README.md`). Uygulamada Kaya → Yüzey lejantı ve kart türü gösterir.
Sahibi (9 Aralık): "Bu eksikleri, tam olmayanları, uyumluluk sorunları üzerine çalışalım diğer aşamaya geçmeden önce".
5. **Toprak gerçek Dünya'da ayarlı** (`uretim/toprak/toprak_ayar.py`, SoilGrids 2.0): eski sabit biyom eşlemesi gerçek
   Dünya'da %21 uyuşuyordu, yeni koşullu tablo %49 (bölge dışı %30). Yeni türler Regosol, Histosol, Gleysol. Toprak artık
   yüzey çökel türünü okur (kumul → Arenosol, tuzla → Solonchak, taşkın ovası = alüvyon). Önülke Fluvisol kuralı kapandı
   (sahibi, görselle: "B: kuralı kaldır"); Fluvisol %17,8 → %5,3 (gerçek Dünya %1,6).
   Tarımda "çok yüksek" verim %9,7 → %5,9, "yüksek" %18,1 → %23,2; hayvan ve bozkır payları değişmedi.
6. **Yüzey çökeli gerçek Dünya'da ayarlı** (`uretim/kaya/yuzey_ayar.py`, GUM 0,5°): uyum %41 → %53; lös, yamaç ve karışığın
   yeri bulunamıyor, payları tutuyor.
7. **Bitki yapısında tablo denendi, bırakıldı:** bölge dışı sınamada kuraldan iyi değil (`uretim/bitki/README.md`).
9. **Bitki: düz biyom sınırları** (sahibi: "Bitki katmanındaki düz biyom sınırlarını da düzelt"): biyom seçimine yer
   düzeltmesi (bakı, çukurluk, zemin ve ana kaya, nehir vadisi; `uretim/bitki/README.md`). Payların değişimi ≤ 0,3 puan;
   Tuzak Çanağı bozkır biyomu %43,4, bozkır sürüleri %39,3.
8. **Görünüm katmanı** (sahibi: "Devam"; `uretim/gorunum/gorunum.py`): 70 tür (63'ü Dünyam'da var; denetim turu: tarifiyle çelişen yedek dallar, renkler, benekler; son tur: mangrov ve yalıyarlı kıyı, sınır yumuşatma, kartta bileşenler), çevreye göre geçiş türleri, özel yer şekilleri
   önce, sonra yer şekli × örtü yapısı × iklim; her türe tarif ve Dünya'dan örnek. Uygulamada Yeryüzü > Görünüm, kartın
   Yeryüzü bölümünde ilk satır. Tür listesi ve eşikler sahibinin gözden geçirmesini bekliyor.

10. **Harita renkleri ve uzak ölçek** (sahibi: "Çok karmaşık ve mide bulandırıcı gözüküyorlar"; ilk çözüme: "Renkler çok
   soluk. Genelleştirme olayı aşırı fazla"; görselle seçtiği: renk "2: daha doygun, koyu", uzakta "Bütün türler"): sınıflı
   katmanlarda renkler özgünden %15 doygun, %12 koyu; kıta ölçeğinde yalnız küçük benekler temizlenmiş genel harita,
   yakınlaşınca (2,5 kat) ayrıntılı (`uretim/ortak/README.md`). Toprakta kare lekelerin kaynağı rölyefin kare penceresiydi;
   pencere yuvarlak, gerçek Dünya ayarı yeniden koşuldu (uyum %49,4 aynı, bölge dışı %29,4/%30,2 → %29,8/%31,6).

11. **Sınıflı katmanlar baştan** (sahibi: "Bu katmanları Tamâmen sıfırdan yapalım … Önce araştırma yap. Detaylı
   şekilde."): araştırma ve plan `belge/arastirma/KATMAN_TASARIMI.md`. Sahibinin kararları: "İçerik de", uzakta "İyi
   tasarlanmış aileler", "Önce ortak çizim". 1. aşama bitti: kabartma "D: güçlü, ton koruyan". 2. aşama bitti: Görünüm doğal renk portresi (ikinci turda "2: keskin, ayırt edilir"). 3. aşama bitti: Bitki ve Hayvan doğal renk aileleri ("Yeni paleti al"; zenginlik "Şimdiki"). 5. aşama bitti: Kaya "Jeoloji geleneği". 4. aşama bitti: Toprak WRB renkleri, %45 sakin. 6. aşama bitti: Tarım sistemleri (9 sistem, varsayılan harita). 7. aşama bitti: lejant ailelere ayrıldı, tek sütun. Yedi aşama tamam.

## Dalda: `profil-hazirlik` (önizlemede, main'e alınmadı)

- **Görünüm ayrıntılı seçenek** (10 Aralık, sahibi: "Görünüm katmanına bir de detaylı görüntü seçeneği ekleyelim"):
  Görünüm → "Türler": 63 tür kendi renginde (`data/gorunum_tur.png`); varsayılan doğal renk portresi.
- **Göl kıyısı** (10 Aralık, sahibi: "Göllerin asıl şekli ile uygulamadaki şekli bazen eşleşmiyor"): yaşam katmanları gölü
  kaba su ızgarasından büyütülmüş basamaklı maskeyle çıkarıyordu, uygulama çokgenle çiziyor; aradaki şerit (göl alanının
  %7'si) boş kalıp zemin rengiyle görünüyordu. Göl maskesi artık `data/su.json` çokgenlerinden (`ince.Izgara.goller`);
  bitki ve aşağısı yeniden koşuldu. Paylar en çok 0,03 puan değişti; Tuzak Çanağı bozkır biyomu %43,4 (aynı), bozkır
  sürüleri %39,3 → %39,2. İkinci tur (sahibi: "Hala bariz sapmalar var"): kıyıda kahverengi kenar, uygulamanın kara
  oranını bir doku pikseli boyunca saydamlaştırmasından (çokgen dışında yükseklik rengi görünüyordu); çizim görsellerinde
  göl içine 3 piksel kara sınıfı (`ince.gol_kenari`), kaba deniz ve göl hücreleri çevredeki karanın yumuşak ortalamasıyla
  dolar (`ince.Izgara.ara`). Paylar en çok 0,01 puan değişti; bozkır %43,4 ve %39,2 (aynı). Göl dışında kalan iş: biyom ve
  orman lekelerinin basamaklı kenarları (kaba ızgaradan gelen girdiler), ayrı bir sorun.
- **Deltalar** (10 Aralık, sahibi: "Delta ağızlarına bak"; görselle seçtiği "Yeni, küçük yelpaze"): kollar akış ağının
  hücresinden ve herhangi bir kıyıdan seçiliyordu (karada biten, kesişen, nehirden kopuk kollar). Artık çizilen ana
  nehrin son r km'sinden (en çok 25 km) çatallanır, ağzın yakınında aynı su kütlesine iner (`ince_ag.deltalar_cizgiden`;
  `python uretim/su/ince_ag.py --deltalar`). 132 deltanın 31'inde kol var, ötekiler kolsuz (kartta). Görünüm'ün Delta
  türü ağız çevresinden (delta.py yarıçapı, alçak düz kara): %0,24 → %0,19. Kaya ve aşağısı yeniden koşuldu; paylar en çok
  0,03 puan değişti, bozkır %43,4 ve %39,2 (aynı). Açık: nehir çizgisi ile çevresindeki ova ve sulak alan şeritleri
  yakında birbirinden kayıyor (10 Aralık'ta kaynağı bulundu: kaba ızgaradaki alüvyon; aşağıda düzeltildi).
- **Nehir ve göl sistemi baştan** (sahibi: "Nehir ve göl sistemini sıfırdan yapalım. Özellikle görsel kısım hâlâ çok
  sıkıntılı"): araştırma ve plan `belge/arastirma/SU_TASARIMI.md`. Kararlar: "Çizgi verisi ve çizim", kalınlık "Debiyle,
  sürekli", "Düğme kalsın", yatak "Evet, hafifçe". 1-3. aşama yapıldı (çizgi D8'e yakın ve sık, alüvyon çizgiden ince
  ızgarada, hafif yatak oyması, WebGL nehirleri); 4. aşama: göller haritanın içinde, denizle aynı derinlik renkleriyle; 5. aşama: nehir kıyıda kırpılır, gölden
  çıkan kol göl kıyısından başlar. Kalan: Gerçek Dünya (6). Son düzeltmelerden sonra zincir (su dokusu, kaya, bitki,
  toprak, tarım, hayvan, görünüm, genel haritalar) yeniden koşuldu: paylar en çok 0,01 puan değişti, bozkır %43,4 ve %39,2.

## Yayında (main)

- **Repo düzeni** (9 Aralık, `repo-duzen` dalı, 9 Aralık main'e birleşti (sahibi: "Maine al"); sahibi: "klasör yapısını düzeltmek için bir plan kur… her şeyi kategorilere
  ayır… gereksizleri sil… Claude.md yi baştan yaz"): kök yalnız giriş noktaları; `uygulama/`, `girdi/`, `uretim/<katman>/`,
  `belge/`; tek yol tablosu `uretim/ortak/yollar.py`. Doğrulama: bütün zincir yeni yerlerinden koşuldu; tektonik, iklim
  (`surum` 0f8529e1d0), arazi ayrıntısı, buzul izleri, yer şekli main'le bayt bayt aynı; su ve aşağısı taşımadan önceki kodla
  aynı girdilerde bayt bayt aynı (main'deki su verisi bugünkü önbellekle yeniden üretilemiyor, aşağıda). Taşımanın iki yol
  hatası (16k harita ve kabartma görseli bulunamayınca sessiz yedek yol; toprak kalınlığının kaya özeti) bu karşılaştırmayla
  bulundu ve düzeltildi.
  Silinenler: `deney/` (40 görsel, eski tarama çıktıları, arazi ayrıntısı prototipleri), `gece_resim/`, `GECE.md`,
  `YASAM.md` (arşive), `_senkron_kontrol.py`, `baslat.bat`, `tunel.bat`, kararı verilmiş seçenek görselleri.
- **Gerçek Dünya atlası main'de** (9 Aralık, sahibi: "Birleştir"): ayarlarda bağlantı; `gercek/veri` 372 MB.
- **Kaya tutarlılık turu** (8 Aralık, sahibi: "hepsini yap"): toprak ve bitki kayayı okur (rendzik Leptosol, Vertisol,
  Arenosol, Solonchak, serpantin çalılığı), karadaki volkan kuşağında andezit, platform örtüsü (kristalin %33 → %28),
  Doğu Hendeği yayı kesintisiz (`uretim/kaya/README.md`, `uretim/toprak/README.md`, `uretim/tektonik/README.md`).
- Katmanlar: Sıcaklık, Yağış, Köppen, Kar, Dolaşım, Yeryüzü (Yükseklik, Levhalar, Kaya, Görünüm, Maden), Bitki, Toprak, Tarım, Hayvanlar,
  su kaplaması. İklim: muson 0,4, kış fırtınası kapalı, çözünürlük 0,25° (8 Aralık; `_col_kusagi`).

## Sahibinin kararını bekleyen

- **Kaya hikâyesindeki varsayımlar** (`uretim/kaya/README.md` → "Hikâyede eksik ya da çelişen yerler"): Kaynak dikişi
  hikâyede iki farklı yerde (taslak 30 MYÖ satırını ve etiketli haritayı esas aldı); Derin Göl Yarığı en derin gölün
  üstüne varsayımla kondu; Kaçış Bloğu haritada yok (kaya türü değiştirmez); Mavi Dağlar kireçtaşının hikâyede
  dayanağı yok.
- **Hayvan tür zenginliği sınıf eşikleri** (`uretim/hayvan/README.md`): gerçek Dünya'ya göre ayarlanırsa (0,30 / 0,77 /
  0,82 / 0,92) sınıf uyumu %51 → %65, ama Dünyam'da yüksek ve çok yüksek %19 → %1.
- **Birleşmiş eski dallar** GitHub'da duruyor (44 tane, artı 17 Aralık'ta birleşen `akinti-hareket`, `bitki-biome1`, `maden-arastirma`;
  bulut oturumu silemez, 403). Silmek: GitHub → Branches.

## Telefonda bakılacak

- Paletli katmanlar ve Köppen yakında sınıf seçimiyle çiziliyor (`katSec`, `sinifSec`); yazılımsal GPU'da ana çizim
  ~83 → ~117-150 ms ölçüldü, telefon GPU'sunda gözle bakılmadı.
- Gerçek Dünya atlası main'den ilk kez yayında; ayarlar → "Gerçek Dünya atlası".

## Bilinen engeller

- Dal silme ve GitHub API ile yazma bu oturumdan kapalı (403).
- Arazi değişikliği için tuvali `.glb`'den üreten ve akıntıları kıyıdan türeten araçlar repoda yok
  (`uretim/iklim/README.md` → "Arazi değişince").
- Gerçek Dünya üreticileri ham veri ister (`gercek/_ham/`, ~380 MB, `gercek/uret/indir.sh`); bulut oturumunda bir kez
  indirildi, oturum kapanınca gider.
