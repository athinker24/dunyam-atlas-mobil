# Tektonik hikâye — karar günlüğü

**Hızlı ve kendi başına anlaşılır özet: `uretim/tektonik/OZET.md`** (makine için `uretim/tektonik/ozet.json`). Bu dosya kararların tarihçesi; düzeltmeler dahil, sonuç için özete bak.

Dünyanın sahibiyle adım adım kuruluyor. 23 Kasım'dan beri hikâye sahibinin kendi kaynağından geliyor; 18 Aralık'tan beri
kaynak sahibin `atlas_tektonik_son` paketi (`girdi/tektonik/`, aşağıda "SON PAKET"). 23 Kasım ile 12 Aralık arasındaki paket
turları ve 8 Aralık ön yay kuralı geçersiz; `belge/gecmis/GUNLUK.md` §7'de. Motor levha bilmez, iklimi etkilemez. Numaralar
26 Eylül dağ ölçümündeki sıradağlar (tepe yüksekliğine göre sıralı).

## SON PAKET (18 Aralık, `atlas_tektonik_son`; `tektonik-son` dalı, 18 Aralık main'e alındı)

Sahibi: "Tektonik katmanı ekteki atlas_tektonik_son paketine göre yeniden kur … Bu paket önceki atlas_tektonik ve
atlas_tektonik_tam paketlerinin yerini alır." Aynı gün ikinci tur (sahibi: "atlas_tektonik_son ikinci tur ekte … Kendi sıra
tablon yerine sinirlar.json'daki ust alanını kullan ve sınır başına uyumu yeniden bildir"). Paketin README'si `girdi/tektonik/PAKET.md`.

**Girdi.** `girdi/tektonik/levha_kimlik_tuval.png` (4096 × 2048, eşdikdörtgen, bütün küre, 13 levha) eski
`levha_kimlik_8k.png`'nin ve `uzak_okyanus.png`'nin yerini aldı. Hızlar, tohumlar, dönme ve kabuk türü `levhalar.json`'dan;
sınır adı, açıklaması, ana türü, üst ve alt levhası, kesimleri ve amaçlanan türleri `sinirlar.json`'dan; dönemler, olaylar,
yer şekilleri, yer adları (`yer_adlari`, 54 ad) ve olay metnindeki parça numaraları (`hikaye_numaralari`) `tarih.json`'dan;
zaman çubuğunun 91 yaşı `gecmis/gecmis.geojson`'dan; kabuk blokları `bloklar/`'dan; okyanus tabanı yaşı
`okyanus_tabani_yasi_tuval.png`'den; hendek uzaklıkları `hendek_olcum.json`. `HIKAYE.md` ikinci turda silindi (enlemleri ~5°
güneye kaymıştı; sahibi: "Yer adlarını tarih.json → yer_adlari'dan oku ve eski HIKAYE.md'yi sil").

**Yöntem** (`levhalar.py`). 0,1° ızgara; kimlik tuvalden en yakın örnekle. Euler vektörü paketin tohum ve hızından
(ω = tohum × v / R + dönme × tohum); paketin Euler'iyle fark 5·10⁻⁶ rad/My. Doğu Okyanusu tohumu ikinci turda levhanın içinde
(20°K 40°D, 261°, 6,5 cm/yıl). Sınır adımları (~55 km) Bird (2003) sınıflarına 20° eşikle ayrılır. **Üst levha paketin `ust`
alanından** (ilk turdaki sıra tablosu kalktı); paketin 29 sınırında olmayan çift kalırsa kara yanı.

**Üçüncü tur** (sahibi: "Sınırları adla değil anahtar alanıyla ara … Yay kuşağını yalnız dalma_kesimleri listesine çiz …
Kesim etiketleri için kesimin kendi ad alanını kullan … Doğu Hendeği kıyının 90 km açığında. Ada payı bilerek 130 km").
`sinirlar.json` her sınıra kalıcı bir `anahtar` (levha çiftine bağlı), her kesime `ad` ve `dalma`, her sınıra `dalma_kesimleri`
verdi. `data/tektonik.json`'daki sınır, kuşak ve yarık kayıtları `anahtar` taşır; kendi adı olan ayrı kesim (Doğu Dil / Orta
Blok'un güney deniz kesimi "Orta Doğu Dil güney açığı") kendi adıyla ve anahtarsız yazılır (`kesim_anahtari` alanında çiftin
anahtarı). Kaya kuralı sınırları anahtarla arar (`mor_carpisma`, `sari_carpisma`, `gd_kanal` + `gd_kanal_guney`,
kuşakta `dogu_hendegi`); anahtar bulunamazsa hata verir.

**Ön yay kuralı kaldırıldı (18 Aralık, dördüncü tur).** Sahibi: "Ön yay kuralını kapat; paket değişmedi, uyum 0,913 (sende
0,914 olmalı)". Paket hendekleri bilerek yerleştiriyor (Doğu Hendeği kıyının 90 km, Ada 130 km açığında); kuralın taşıdığı
Doğu Dil ve Kuzey hücreleri, paketin açıklamasıyla, hendek karşısında kara olmayan kuyrukların edilgen kenar okyanusu (Doğu Dil'in
güneyi, Kuzey'in kuzeydoğusu; Güney Amerika Levhası'nın Atlas Okyanusu payı gibi). Kod `levhalar.py`'den silindi; atlas levha
kimliğini paketin tuvalinden olduğu gibi okur. Uyum 0,914 (paket 0,913). Üçüncü turda kural açıkken taşınan hücreler (0,1°;
ilk adım / düzleştirme sonrası), karşılaştırma için:

| üst → alt | ilk adım | toplam | taşınanın üst levha karasına uzaklığı (km, %10 / %50 / %90) |
|---|---|---|---|
| Doğu Dil → Doğu Okyanusu | 10.052 | 10.348 | 125 / 600 / 2.302 (%58'i 300 km'den uzak: hendeğin güneye inen kuyruğu) |
| Kuzey → Doğu Okyanusu | 10.179 | 11.162 | 124 / 211 / 417 |
| Kaçış → Doğu Okyanusu | 638 | 1.013 | 89 / 130 / 190 |
| Ada → Doğu Havza | 556 | 633 | 80 / 117 / 145 (sahibi bilerek 130 km) |

Kural açıkken uyum 0,906'ydı; bedeli kuzey kolu (1,00 → 0,86) ve Kaçış kesimindeydi (1,00 → 0,83).

**Okyanus tabanı yaşı (dördüncü tur).** 19°G'deki düz yaş sınırı (17,5 ile 43°D) `dogu_guney_donusum`, dönüşüm fayı. Önceki
pakette Güney tarafı sınırda 0 My'den başlıyordu; artık Doğu Okyanusu'nun yaşından. Atlas tuvalde doğruladı: sınırın iki
yanındaki pikseller 18°D'de 79 / 79, 20°D'de 73 / 73, 30°D'de 45 / 45, 40°D'de 17 / 17, 42°D'de 11 / 11 My; 17,5 ile 45°D
arasındaki 313 sınır sütununda sıçrama ortancası 0, en büyüğü 0; Güney tarafında güneye doğru piksel başına (~10 km) en çok
2 My artıyor. Bunun karşılığı 17,4°D'de Güney Levhası içinde kuzey güney yönlü bir yaş basamağı: batısı Güney Sırtı'ndan
yaşlanır (19°G'de 0, 31°G'de 89 My), doğusu yaklaşık 80 My yaşlı (19°G'de 81, 31°G'de 169 My); basamak 40°G'de 230 My
kesiminde biter. Paketin anlatımında bu, sırtın dönüşüm fayıyla kesiştiği yerden güneye uzanan kırık kuşağı (fracture zone)
izidir; atlasta yalnız Okyanus tabanı görünümünü etkiler (`data/derinlik.png` sahibin 16k haritasından, yaş tuvalini okumaz).

**Yay kuşağı** (`uygulama.py`) yalnız sınırın `dalma_kesimleri` kutularında (±0,3°); yanında eski koşullar (Bird SUB ya da
OCB, yaklaşma ≥ 0,5 cm/yıl, baskın sınıf CCB değil). Kuşaklar: Doğu Hendeği, kuzey kolu (iki parça), Kaçış kesimi, Ada
Hendeği, Sarı çarpışmasının 6°K güneyi. Eşik dalması 0,3 cm/yıl ile eşiğin altında, yay yok; paket de "Eşik'te volkan yayı yok" diyor (Dinar tipi bindirme sıraları). Büyük Güney Sırtı'nın dalma
kesimleri atlasın çizim çerçevesinin dışında.

**Atlasın uyum ölçümü** (paketle farkın nedenini aramak için). Izgara 0,1° (3600 × 1800); levha kimliği 4096 × 2048 tuvalden
en yakın örnekle. Sınır, kimlik pikselleri zincirlenip 9 noktalık pencereyle düzleştirilir ve 0,5° adımla (~55 km) yeniden
örneklenir; adımın yönü bu düzgün çizgiden. Göreli hız adımın ortasında, iki yanın Euler vektörlerinden. Hız 0,2 cm/yıl
(2 km/My) altındaysa PAS (hareketsiz) ve hiçbir türe uymaz; göreli hız sınıra 20°'den dar açılıysa yanal (OTF/CTF);
değilse yaklaşma ya da ayrılma. "Kara" kesim: sınır adımının iki yanında, çizgiden 0,35° (~39 km) uzaktaki iki noktadan en az
biri atlasın kara maskesinde (iklim ızgarası, 0,1°); "deniz" ikisi de deniz. Paket: 4096 × 2048 tuvalde piksel basamaklarıyla,
0,05 cm/yıl altı yanal, kara kıyıdan ~20 km içi. Farkın çoğu yönün ölçülmesinden: paket aynı sınırları %7-29 daha uzun
ölçüyor (basamaklı çizgi) ve basamak yönü 20° eşiğini aşınca düz bir sırtın bir kısmı yaklaşma ya da yanal sayılıyor
(Güneydoğu Kanalı güney kolu: paket %28 yaklaşma, atlas %2). Sahibi (dördüncü tur): "Uyum farkları kabul"; paket piksel merdiveninde ölçmeye devam ediyor.

| anahtar | sınır | kesim | km (atlas) | km (paket) | uyum | 3. turda kural açıkken | paket |
|---|---|---|---|---|---|---|---|
| `buyuk_guney_sirti` | Büyük Güney Sırtı | hepsi | 26366 | 25629 | 0,90 | 0,90 | 0,99 |
| `dogu_sirti` | Doğu Sırtı | hepsi | 11400 | 11756 | 1,00 | 1,00 | 1,00 |
| `bati_sirti` | Batı Sırtı | hepsi | 11450 | 11403 | 1,00 | 1,00 | 1,00 |
| `bati_hendegi` | Batı Hendeği | hepsi | 10585 | 11187 | 1,00 | 1,00 | 0,96 |
| `dogu_hendegi` | Doğu Hendeği | hepsi | 6411 | 5883 | 0,75 | 0,73 | 0,76 |
| `kutup_sirti` | Kutup Sırtı | hepsi | 5081 | 4904 | 0,96 | 0,95 | 0,95 |
| `kutup_hendegi` | Kutup Hendeği | hepsi | 5630 | 4773 | 0,98 | 0,98 | 0,95 |
| `bati_guney_donusum` | Batı Güney dönüşüm kuşağı | hepsi | 4631 | 4740 | 0,68 | 0,68 | 0,69 |
| `guney_sirti_kuzey` | Güney Sırtı | hepsi | 5601 | 4734 | 1,00 | 1,00 | 0,99 |
| `sari_carpisma` | Sarı çarpışması | kara | 1994 | 4341 | 1,00 | 1,00 | 0,82 |
| `mor_carpisma` | Mor çarpışması | kara | 2557 | 4301 | 1,00 | 1,00 | 0,80 |
| `dogu_hendegi_kuzey` | Doğu Hendeği kuzey kolu | hepsi | 4478 | 4195 | 1,00 | 0,86 | 1,00 |
| `dogu_kutup_kavsagi` | Doğu Kutup kavşağı | hepsi | 3788 | 3651 | 1,00 | 1,00 | 1,00 |
| `ada_yay_ardi` | Ada yay ardı ayrılması | hepsi | 3427 | 3519 | 0,63 | 0,63 | 0,73 |
| `gd_kanal_guney` | Güneydoğu Kanalı güney kolu | hepsi | 2975 | 3203 | 0,98 | 0,98 | 0,72 |
| `havza_dogu_kenari` | Havza doğu kenarı | hepsi | 2851 | 3050 | 0,89 | 0,89 | 0,80 |
| `kanal_fayi` | Kanal Fayı | hepsi | 2927 | 3033 | 0,72 | 0,72 | 0,87 |
| `bati_kutup_donusum` | Batı Kutup dönüşüm kuşağı | hepsi | 3375 | 2840 | 1,00 | 1,00 | 0,97 |
| `dogu_guney_donusum` | Doğu Güney dönüşüm kuşağı | hepsi | 3072 | 2628 | 0,95 | 0,98 | 0,97 |
| `buyuk_kacis_fayi` | Büyük Kaçış Fayı | kara | 1559 | 2166 | 0,86 | 0,86 | 0,93 |
| `ic_deniz_kuzey_fayi` | İç deniz kuzey fayı | hepsi | 1888 | 2154 | 0,49 | 0,49 | 0,61 |
| `ada_hendegi` | Ada Hendeği | hepsi | 1808 | 1929 | 0,70 | 0,73 | 0,82 |
| `orta_kuzey_kenari` | Orta Blok kuzey kenarı | hepsi | 1566 | 1797 | 0,59 | 0,59 | 0,72 |
| `esik_dalmasi` | Eşik dalması | hepsi | 1314 | 1572 | 0,72 | 0,72 | 0,88 |
| `gd_kanal` | Güneydoğu Kanalı | hepsi | 1485 | 1506 | 1,00 | 1,00 | 0,86 |
| `guney_sirti_dogu_dil` | Güney Sırtı | hepsi | 1558 | 1491 | 1,00 | 1,00 | 0,80 |
| `esik_dogu_kenari` | Eşik doğu kenarı | hepsi | 905 | 1064 | 1,00 | 1,00 | 0,64 |
| `dogu_hendegi_kacis` | Doğu Hendeği Kaçış kesimi | hepsi | 1167 | 1032 | 1,00 | 0,83 | 1,00 |
| `esik_yay_ardi` | Eşik yay ardı havzası | hepsi | 313 | 313 | 1,00 | 1,00 | 1,00 |

**Aşağı katmanlar:** kaya kuralı sınırları ve kuşağı paketin `anahtar`ıyla arar (`gd_kanal` + `gd_kanal_guney` Güney omzu),
bulunamazsa hata verir. Kıta yarığı noktaları değişti; hiçbir havza gölü yarık eşiğine girmedi (su zinciri koşulmadı).
Dördüncü turda kaya, bitki, toprak, tarım, hayvan, maden, görünüm ve sade yeniden koşuldu. Kural kalkınca hendek kıyıdan
açıldı ve yay kuşağının bir kısmı denize geçti: Doğu Yay Dağları karanın %1,42'sinden %1,15'ine, Andosol %2,18 → %2,09,
porfiri ve epitermal yataklar %1,63 → %1,39. Mor (%1,97), Sarı (%1,61) ve Güney omzu (%0,44) değişmedi; biyomlarda ve
tarımda fark en çok 0,1 puan; Tuzak Çanağı bozkır biyomu %43,18, bozkır sürüleri %39,67.

**Çıktılar** (`uygulama.py`): `data/tektonik.json`, `data/levha.png`, `data/blok.png` (19 kabuk bloğu), `data/taban_yasi.png`,
`data/tektonik_gecmis.json` (91 yaş, RDP 0,12°). Uygulamada Levhalar katmanının üç görünümü ve Geçmiş paneli.

Yeniden üretmek: `python uretim/tektonik/levhalar.py` (~50 sn), `ozet.py`, `harita.py`, `uygulama.py`, sonra CLAUDE.md §3 "tektonik" satırı.

## Levha modeli (26 Eylül, sahip istedi: bütün gezegeni saran, sınırları tam) — GEOMETRİSİ GEÇERSİZ (23 Kasım); Bird yöntemi ve uzak okyanus sınırları geçerli

**Yöntem** (gerçek dünyadaki sayısallaştırmanın iki standardı birleştirildi):
- *GPlates kapalı levha çokgenleri* (Gurnis vd. 2012): levhalar sınır
  parçalarının kesişmesinden çıkan kapalı alanlar; gezegenin her noktası
  tam bir levhaya ait. Burada sınır çizgileri 0,1 derecelik küresel gride
  yakılıp kalan bölgeler etiketleniyor (boylamda sarmal).
- *Bird 2003, PB2002*: sınırlar kısa adımlara bölünür (PB2002'de ort. 44,7 km, burada ~27 km), her adım
  levhaların Euler vektörlerinden hesaplanan göreli hızla yedi sınıftan
  birine atanır: göreli hız sınıra 20°'den yakınsa yanal (OTF/CTF), değilse
  yaklaşma (SUB/OCB/CCB) ya da ayrılma (OSR/CRB); iki yanı denizse okyanusal.
  Dalma ve çarpışmada üst levha: kıta tarafı, değilse levha sırası.
- Levha hızları hikâyeden seçildi (Kuzey levhası sabit çerçeve); sınıflar
  hesaptan çıkar, elle yazılmaz. Böylece harita kendi içinde tutarsız olamaz.
- Karadaki sınırlar araziden ölçülür (dağ etekleri, kıyılar). Okyanustakiler
  TASARIM: sırtlar göreli harekete dik parçalar ve ona paralel dönüşüm
  faylarıyla (düzensiz aralıklı) üretilir, dalma çukurları dalan levhaya
  doğru bombeli yaylar. Okyanus tabanı derinliği de tasarım: sırttan uzaklık /
  yarı yayılma hızı = yaş, derinlik = 2,6 + 0,35 √yaş km.

**Levhalar** (13 levha, 6119 adım, toplam 164 bin km sınır):

| levha | alan (milyon km²) | kara payı | Euler hızı (°/My) |
|---|---|---|---|
| Kuzey | 55.8 | %28 | 0.00 |
| Kuzeydoğu | 3.4 | %77 | 0.13 |
| İber | 6.7 | %75 | 0.04 |
| Ege | 4.5 | %32 | 0.19 |
| Güneybatı | 23.4 | %38 | 0.09 |
| Yarımada | 4.6 | %49 | 0.20 |
| Alt Kıta | 20.6 | %41 | 0.36 |
| Batı Okyanusu | 77.1 | %2 | 0.41 |
| Doğu Okyanusu | 97.5 | %0 | 0.47 |
| Büyük Okyanus | 110.1 | %0 | 0.16 |
| Uzak Okyanus | 131.3 | %0 | 0.28 |
| Kuzey Kutup | 15.0 | %0 | 0.09 |
| Güney Kutup | 110.4 | %0 | 0.09 |

**Sınıf uzunlukları (bin km):** OSR 54, SUB 49, OTF 38, CCB 11, CRB 6, CTF 5, OCB 1.

**Şekil (sahip: "çok karemsi", 26 Eylül):** okyanus düzeni gerçek Dünya'ya
benzetildi: sırtlar gezegeni çapraz ve kıvrılarak dolaşıyor, üç üçlü kavşakta
(sırt-sırt-sırt ve sırt-sırt-çukur) buluşuyor; Güney Kutup levhası üç sırtın
kuşattığı düzensiz bir alan. Tasarlanan bütün çizgiler orta nokta kaydırmayla
(fraktal) çok ölçekli kırıklık aldı; sırtlar yalnız yayılma sınıra dikse
basamaklı, yanalsa kırıklı eğri. 9 artık araziden: sıranın doğu eteği (yarık
vadisi). Gezegen haritası Equal Earth izdüşümünde (Šavrič vd. 2018); enlem-
boylam ızgarası kutupları yatay şeride çevirip levhaları dikdörtgen
gösteriyordu.

**Hikâyeye etkisi (hesaptan çıkan, Claude):**
- 9 hesapta *kıta yarığı* çıktı: kaçış bloğu doğuya giderken arkası açılıyor.
  Bölüm 7'deki "9 bindirme" yerine: 9 önce sıkışmayla yükselmiş eski bir
  kuşak, bugün eteğinde Baykal tipi bir yarık açılıyor (Amur levhasının batı
  sınırı Baykal yarığıdır). Derin bir yarık gölü için aday.
- Yarımada ile alt kıta arasındaki boğaz *yarık* çıktı: çıkıntı alt kıtadan
  kopuyor, bölüm 3'teki (a) ile uyumlu.
- Ege ile Kuzey arası *yay ardı yarık*, Ege çukuru *dalma*, alt kıtanın
  batı kıyısı boyunca *yanal fay*: bölüm 1, 2 ve 6 ile uyumlu.
- Okyanus levhaları (Batı, Doğu, Büyük, Uzak, iki kutup) tamamen tasarım;
  okyanus tabanı verisi yok, sahibin kararına açık.

**Dosyalar:** `uretim/tektonik/levhalar.py` (model), `uretim/tektonik/harita.py` (çizim),
`levhalar.json` (levhalar, Euler kutupları, alanlar), `sinirlar.geojson`
(sınıflanmış adımlar, PB2002 `steps` karşılığı), `levha_kimlik.png` (0,1°
levha kimliği rasterı), `gorsel/levha_dunya.png`, `gorsel/levha_kure.png`, `gorsel/levha_haritasi.png`.


## Uygulamada (27 Eylül, sahibi: "tektonik haritasını uygulamaya yükle, volkan kuşakları ile birlikte") — geçerli; sönmüş batı kuşağı kuralı GEÇERSİZ (23 Kasım)

Arazi sekmesi → **Levhalar**. Veri `uretim/tektonik/uygulama.py`'den (`data/tektonik.json`,
`data/levha.png`); levha modeli yeniden koşulmaz, bu klasörün çıktıları okunur.

- Levha renkleri (denizde soluk), adları, Kuzey'e göre hızı ve yön oku.
- Sınırlar `sinirlar.geojson` adımlarından: yakınsak (dalma, okyanusal
  yakınlaşma, kıta çarpışması) kırmızı ve üst levha tarafında dişli; ıraksak
  (sırt, kıta yarığı kesik) yeşil; dönüşüm turuncu. Dişlerin tarafı
  geometriden: çizginin iki yanında levha kimliğine bakılır.
- **Volkan kuşakları (kural, ölçütle):** yay volkanları dalma ve okyanusal
  yakınlaşma adımlarında, üst levhada; cephe hendekten 150 km, kuşak
  150-280 km. Kaynak: volkan cephesi dalan levhanın ~100-130 km derinliğe
  indiği yerin üstünde (Syracuse ve Abers 2006), hendek-yay uzaklığı
  çoğunlukla 100-300 km (Dickinson 1973). Yakınlaşma 1 cm/yıl altındaysa yay
  yok. Baskın sınıfı kıta çarpışması olan sınırda yay yok (Duvar dikişi;
  Himalaya'da etkin yay volkanı yok). Kıta yarıklarında seyrek yarık
  volkanları (sarı). Sönmüş: güneybatı bloğunun batı kıyısında 12°K güneyi
  (bölüm 4, `harita.py`'deki işaretlerle aynı). Okyanus sırtları da
  volkaniktir, su altında; ayrı kuşak çizilmez. Sıcak nokta tanımlı değil.
- Sonuç: 35 yay kuşağı parçası (4'ü sönmüş), 7 yarık. Okyanustaki sınırlar
  ve onların yayları [tasarım]; kart bunu belirtir.
- **Köprü (8 Aralık, kaya tutarlılığı):** yay, hendek kesiminin değil altındaki
  dalan levhanın ürünüdür. Doğu Hendeği'nin levha hareketine paralel kıvrıldığı
  kısa kesimler dönüşüm (OTF) sınıflanıyor ve yayı 25-31°K'de 200-300 km'lik
  boşluklarla bölüyordu. Kural (`KOPRU_KM` 350): baskın sınıfı dalma olan
  sınırda iki yanı aynı üst levhalı yay veren kesimlerle çevrili kısa OTF dizisi
  de yay verir (Sumatra, Aleut gibi eğik dalmada yay kesintisiz); ardışık
  kesimler cephe noktaları dışbükey kıvrımda 90 km'den açılsa da birleşir.
  Doğu Hendeği yayı 4 parçadan 2'ye (2-4°K'deki boşluk ~350 km'den uzun, kaldı),
  doğu açığınınki 7'den 3'e. Kaya haritası bu kuşakta karada andezit ve tüf,
  toprak Andosol koyar (aynı çokgen).


## Deniz derinliği (3 Aralık, `uretim/tektonik/derinlik.py`)

Uygulamadaki denizin derinliği bu levha modelinden kurulur (sahibin haritalarında deniz tabanı yok). Okyanus tabanı yaşla çöker: yaş = en yakın okyanus sırtına (OSR) uzaklık / sırtın yarı açılma hızı (`sinirlar.geojson` `yaklasma`), derinlik GDH1 (Stein ve Stein 1992; sırt ~2,6 km, 100 My ~5,5 km). Kıta kenarında sahanlık (20-140 m; eni kıyı ovasının yüksekliğinden, alçak kıyıda ~250 km, dağlıkta ~25 km, dalma-batma kıyısında %70 dar), ~100 km'lik kıta yamacı; SUB ve OCB sınırlarında yakınsama hızıyla derinleşen ~40 km'lik hendek (en çok +3 km). Çıktı `data/derinlik.png`. Levha modeli değişirse yeniden koş.
