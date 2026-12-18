# Dünyam levha tektoniği — özet

Bu belge kendi başına okunacak biçimde yazıldı (başka bir kişi ya da yapay zekâ sohbeti için). Aynı bilgi makine için `ozet.json`'da. Hikâyenin dönemleri ve olayları `girdi/tektonik/tarih.json`'da (sahibin paketi, `PAKET.md`), kararların tarihçesi `README.md`'de. Belge `uretim/tektonik/ozet.py` ile modelden üretilir; elle düzenleme, betiği koş.

## 1. Kısaca

Dünyam kurgusal bir gezegen: yarıçap 6371 km, gün 23.934 saat, eksen eğikliği 23.44°. Tek bir kıtası var (yaklaşık 65°K ile 2°G arası); gerisi okyanus. Bugün 13 levha var: 6 kıta levhası, 1 ince kıta (Eşik Bloğu) ve 6 okyanus levhası; bütün küre kaplı. Kıta 22 kabuk bloğundan kurulmuştur (en yaşlısı 3400 MYÖ). Bugün iki çarpışma etkindir: 3, 2'nin altına giriyor (Mor Sıradağları); 5, 4'ün altına giriyor (Sarı Sıradağları). Kaçış Bloğu 26 MYÖ'den beri Büyük Kaçış Fayı boyunca doğuya kaçıyor. 3 milyon yıl önce 1 ile 4 arasındaki boğaz Köprü Kıstağı ile kapandı. Batı Kıtası ve Güney Kıtası bugün çoğu batık kıtadır (Batı Platosu, Güney Kıtası).

![tüm gezegen](gorsel/levha_dunya.png)

## 2. Okuma kuralları

- Koordinat: enlem kuzey +, boylam doğu + (−180..180), derece.
- Hız: cm/yıl, **Kuzey Levhası sabit** kabul edilir; diğer hızlar ona göredir (sahibin `girdi/tektonik/levhalar.json`'u). Her levhanın Euler vektörü paketteki tohum noktasındaki hızdan (ve Doğu Dil ile Eşik'in dönmesinden) kurulur.
- Levhaların yeri sahibin levha kimliği tuvalinden (bütün küre), değiştirilmeden. Atlasın eski ön yay kuralı 18 Aralık'ta kaldırıldı: hendekleri paket bilerek yerleştiriyor (README.md "Ön yay kuralı kaldırıldı").
- Sınır türü elle yazılmadı: her ~55 km'lik sınır adımında iki levhanın göreli hızından hesaplandı (Bird 2003, PB2002 ölçütü): göreli hız sınıra 20°'den yakınsa **yanal**, değilse **yaklaşma** ya da **ayrılma**; iki yanı denizse okyanusal, değilse kıtasal. Hikâyedeki amaçlanan türle karşılaştırma bölüm 5'te.
- Olay metinlerindeki 1, 2, 3 gibi numaralar sahibin çizdiği kıta parçalarıdır, levha kimliği değil: 3 = Doğu Dil, 5 = Orta Blok, 6 = Ada Bloğu, 7 = Uzun Yarımada; 1, 2, 4 ve İnce Şerit Kuzey Levhası'nda (`tarih.json` "hikaye_numaralari").
- Üst levha (dalma ve çarpışmada üstte kalan) sahibin `sinirlar.json` "ust" alanından.
- [tasarım] işaretli sınırlar paketin sınır tablosunda yok (kimlik rasterındaki küçük değmeler).

| kısaltma | anlamı |
|---|---|
| OSR | okyanus sırtı |
| OTF | okyanus dönüşüm fayı |
| OCB | okyanusal yakınlaşma |
| SUB | dalma |
| CRB | kıta yarığı |
| CTF | kıta dönüşüm fayı |
| CCB | kıta çarpışması |
| PAS | hareketsiz |

## 3. Levhalar

| no | levha | tür | kapsam | alan (milyon km²) | kara payı | hareket (Kuzey'e göre) | komşular |
|---|---|---|---|---|---|---|---|
| 1 | Kuzey Levhası | kıta + okyanus | 1, 2 ve 4 ile batı iç deniz tabanı, kuzey ve batı kıta sahanlıkları | 62.8 | %37 | sabit (çerçeve) | Ada Bloğu, Batı Okyanusu Levhası, Doğu Dil Levhası, Doğu Havza Levhası, Doğu Okyanusu Levhası, Eşik Bloğu, Güney Okyanusu Levhası, Kaçış Bloğu, Kutup Levhası, Orta Blok |
| 2 | Doğu Dil Levhası | kıta + okyanus | 3 ve doğu kıyısının önündeki kabuk | 13.4 | %50 | kuzeye (dönerek) 1.8 cm/yıl | Doğu Havza Levhası, Doğu Okyanusu Levhası, Güney Okyanusu Levhası, Kuzey Levhası, Orta Blok, Uzun Yarımada Bloğu |
| 3 | Orta Blok | kıta + okyanus | 5 | 3.5 | %40 | batıya (dönerek) 2.8 cm/yıl | Doğu Dil Levhası, Doğu Havza Levhası, Kuzey Levhası, Uzun Yarımada Bloğu |
| 4 | Uzun Yarımada Bloğu | kıta + okyanus | 7 | 1.5 | %31 | kuzeybatıya 4.6 cm/yıl | Doğu Dil Levhası, Orta Blok |
| 5 | Ada Bloğu | kıta + okyanus | 6 | 1.9 | %47 | güneye 0.7 cm/yıl | Doğu Havza Levhası, Eşik Bloğu, Kuzey Levhası |
| 6 | Doğu Havza Levhası | okyanus (Yeni Mor kalıntısı) | doğu iç denizin tabanı, Yeni Mor Okyanusu kalıntısı | 1.4 | %0 | batıya 0.5 cm/yıl | Ada Bloğu, Doğu Dil Levhası, Eşik Bloğu, Kuzey Levhası, Orta Blok |
| 7 | Doğu Okyanusu Levhası | okyanus | doğudaki açık okyanus | 27.9 | %0 | batıya 6.5 cm/yıl | Büyük Okyanus Levhası, Doğu Dil Levhası, Güney Okyanusu Levhası, Kaçış Bloğu, Kutup Levhası, Kuzey Levhası |
| 8 | Batı Okyanusu Levhası | okyanus (batık Batı Platosu) | batıdaki okyanus | 30.5 | %0 | batıya 2.4 cm/yıl | Büyük Okyanus Levhası, Güney Okyanusu Levhası, Kutup Levhası, Kuzey Levhası |
| 9 | Kutup Levhası | okyanus | kuzey okyanusu | 24.7 | %0 | kuzeye 0.6 cm/yıl | Batı Okyanusu Levhası, Büyük Okyanus Levhası, Doğu Okyanusu Levhası, Kuzey Levhası |
| 10 | Güney Okyanusu Levhası | okyanus (batık Güney Kıtası) | güneydeki okyanus | 144.8 | %0 | güneye 1.5 cm/yıl | Batı Okyanusu Levhası, Büyük Okyanus Levhası, Doğu Dil Levhası, Doğu Okyanusu Levhası, Kuzey Levhası |
| 11 | Büyük Okyanus Levhası | okyanus | haritanın dışındaki uzak yarıküre; Büyük Birlik'i çevreleyen dünya okyanusunun bugünkü kalıntısı | 196.8 | %0 | kuzeydoğuya 1.8 cm/yıl | Batı Okyanusu Levhası, Doğu Okyanusu Levhası, Güney Okyanusu Levhası, Kutup Levhası |
| 12 | Kaçış Bloğu | kıta + okyanus | 2'nin güneydoğu köşesi | 0.6 | %70 | doğuya 1.2 cm/yıl | Doğu Okyanusu Levhası, Kuzey Levhası |
| 13 | Eşik Bloğu | ince kıta (çoğu sığ deniz) | iç denizin kuzey ucu, 2'nin kıyısı ile 6 arası | 0.4 | %0 | kuzeybatıya (dönerek) 0.3 cm/yıl | Ada Bloğu, Doğu Havza Levhası, Kuzey Levhası |

## 4. Sınırlar

Uzunluğa göre sıralı; 150 km'den kısa parçalar tabloda yok (hepsi `ozet.json`'da). 'yaklaşma' artıysa levhalar birbirine yaklaşıyor, eksiyse ayrılıyor. Aynı levha çifti birden çok parçaya bölünmüşse her parça ayrı satır.

| sınır | arasındaki levhalar | baskın tür (Bird) | uzunluk (km) | yaklaşma (cm/yıl) | üst levha | anlamı |
|---|---|---|---|---|---|---|
| Büyük Güney Sırtı | Büyük Okyanus Levhası / Güney Okyanusu Levhası | okyanus sırtı (%66) | 16490 | -0.6 | — | Büyük Okyanus Levhası ile Güney Okyanusu Levhası birbirinden ayrılıyor (0.6 cm/yıl). Hikâyede: yakın yarıkürede Büyük Okyanus Güney Sırtı; uzak yarıkürede Güney Levhası kutbun öbür yanında kuzeye ilerler ve Büyük Okyanus'un altına dalar. |
| Batı Sırtı | Batı Okyanusu Levhası / Kuzey Levhası | okyanus sırtı (%89) | 11450 | -1.7 | — | Batı Okyanusu Levhası ile Kuzey Levhası birbirinden ayrılıyor (1.7 cm/yıl). Hikâyede: Batı Sırtı ve dönüşüm fayları. |
| Doğu Sırtı | Büyük Okyanus Levhası / Doğu Okyanusu Levhası | okyanus sırtı (%87) | 11400 | -4.9 | — | Büyük Okyanus Levhası ile Doğu Okyanusu Levhası birbirinden ayrılıyor (4.9 cm/yıl). Hikâyede: Doğu Sırtı ve dönüşüm fayları. |
| Batı Hendeği | Batı Okyanusu Levhası / Büyük Okyanus Levhası | dalma (%100) | 10585 | +2.8 | Batı Okyanusu Levhası | Büyük Okyanus Levhası, Batı Okyanusu Levhası altına dalıyor (2.8 cm/yıl). Hikâyede: Batı Hendeği; Büyük Okyanus, Batı Okyanusu'nun altına (uçlarında yanal). |
| Büyük Güney Sırtı | Büyük Okyanus Levhası / Güney Okyanusu Levhası | dalma (%100) | 9876 | +1.1 | Büyük Okyanus Levhası | Güney Okyanusu Levhası, Büyük Okyanus Levhası altına dalıyor (1.1 cm/yıl). Hikâyede: yakın yarıkürede Büyük Okyanus Güney Sırtı; uzak yarıkürede Güney Levhası kutbun öbür yanında kuzeye ilerler ve Büyük Okyanus'un altına dalar. |
| Doğu Hendeği | Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma (%75) | 6411 | +4.9 | Doğu Dil Levhası | Doğu Okyanusu Levhası, Doğu Dil Levhası altına dalıyor (4.9 cm/yıl). Hikâyede: Doğu Hendeği; Doğu Okyanusu, Doğu Dil'in altına. |
| Güney Sırtı | Güney Okyanusu Levhası / Kuzey Levhası | okyanus sırtı (%100) | 5601 | -1.3 | — | Güney Okyanusu Levhası ile Kuzey Levhası birbirinden ayrılıyor (1.3 cm/yıl). Hikâyede: Güney Sırtı (4'ün güneyi) ve dönüşüm fayları. |
| Kutup Sırtı | Kutup Levhası / Kuzey Levhası | okyanus sırtı (%85) | 5081 | -0.4 | — | Kutup Levhası ile Kuzey Levhası birbirinden ayrılıyor (0.4 cm/yıl). Hikâyede: Kutup Sırtı ve dönüşüm fayları. |
| Batı Güney dönüşüm kuşağı | Batı Okyanusu Levhası / Güney Okyanusu Levhası | okyanus sırtı (%52) | 4631 | -0.4 | — | Batı Okyanusu Levhası ile Güney Okyanusu Levhası birbirinden ayrılıyor (0.4 cm/yıl). Hikâyede: Batı ile Güney arası. |
| Sarı çarpışması | Kuzey Levhası / Orta Blok | dalma (%54) | 4211 | +2.2 | Kuzey Levhası | Orta Blok, Kuzey Levhası altına dalıyor (2.2 cm/yıl). Hikâyede: Sarı Sıradağları; Orta Blok, Kuzey'in (4) altına giriyor; güneyde okyanus kabuğu dalıyor. |
| Kutup Hendeği | Büyük Okyanus Levhası / Kutup Levhası | dalma (%100) | 4185 | +1.8 | Kutup Levhası | Büyük Okyanus Levhası, Kutup Levhası altına dalıyor (1.7 cm/yıl). Hikâyede: Kutup Hendeği; Büyük Okyanus, Kutup Levhası'nın altına. |
| Doğu Kutup kavşağı | Doğu Okyanusu Levhası / Kutup Levhası | okyanus sırtı (%51) | 3788 | -1.2 | — | Doğu Okyanusu Levhası ile Kutup Levhası birbirinden ayrılıyor (1.3 cm/yıl). Hikâyede: Doğu ile Kutup arası; Doğu Okyanusu batıya, Kutup kuzeye. |
| Ada yay ardı ayrılması | Ada Bloğu / Kuzey Levhası | okyanus sırtı (%39) | 3427 | -0.0 | — | Ada Bloğu ile Kuzey Levhası birbirinden ayrılıyor (0.0 cm/yıl). Hikâyede: Ada çevresi yay ardı gerilmesi. |
| Batı Kutup dönüşüm kuşağı | Batı Okyanusu Levhası / Kutup Levhası | okyanus dönüşüm fayı (%94) | 3376 | -0.3 | — | Batı Okyanusu Levhası ile Kutup Levhası yan yana kayıyor. Hikâyede: Batı ile Kutup arası, üçlü kavşaklar arası. |
| Mor çarpışması | Doğu Dil Levhası / Kuzey Levhası | kıta çarpışması (%80) | 3111 | +1.6 | Kuzey Levhası | Doğu Dil Levhası, Kuzey Levhası levhasına çarpıyor, altına giriyor (1.6 cm/yıl). Hikâyede: Mor Sıradağları; Doğu Dil, Kuzey'in (İnce Şerit) altına giriyor. |
| Doğu Güney dönüşüm kuşağı | Doğu Okyanusu Levhası / Güney Okyanusu Levhası | okyanus dönüşüm fayı (%88) | 3072 | -0.1 | — | Doğu Okyanusu Levhası ile Güney Okyanusu Levhası yan yana kayıyor. Hikâyede: Doğu ile Güney arası. |
| Güneydoğu Kanalı güney kolu | Doğu Dil Levhası / Uzun Yarımada Bloğu | okyanus sırtı (%65) | 2975 | -2.6 | — | Doğu Dil Levhası ile Uzun Yarımada Bloğu birbirinden ayrılıyor (2.6 cm/yıl). Hikâyede: Kanal'ın güney kolu ve Kanal Fayı'nın ucu. |
| Kanal Fayı | Orta Blok / Uzun Yarımada Bloğu | okyanus dönüşüm fayı (%38) | 2927 | -0.1 | — | Orta Blok ile Uzun Yarımada Bloğu yan yana kayıyor. Hikâyede: Kanal Fayı (Ölü Deniz benzeri) ve çekme havzaları. |
| Havza doğu kenarı | Doğu Dil Levhası / Doğu Havza Levhası | dalma (%58) | 2852 | +0.4 | Doğu Dil Levhası | Doğu Havza Levhası, Doğu Dil Levhası altına dalıyor (0.4 cm/yıl). Hikâyede: Doğu Havza'nın doğu kenarı; kuzeyde Doğu Dil'in saat yönü tersi dönüşü Havza'yı sıkıştırır. |
| Doğu Hendeği kuzey kolu | Doğu Okyanusu Levhası / Kuzey Levhası | dalma (%100) | 2825 | +4.4 | Kuzey Levhası | Doğu Okyanusu Levhası, Kuzey Levhası altına dalıyor (4.4 cm/yıl). Hikâyede: Doğu Hendeği'nin kuzey kolu; Doğu Okyanusu, Kuzey'in altına (kuzey ucunda yanal). |
| Büyük Kaçış Fayı | Kaçış Bloğu / Kuzey Levhası | kıta yarığı (%52) | 2118 | -0.6 | — | Kaçış Bloğu ile Kuzey Levhası birbirinden ayrılıyor (0.6 cm/yıl). Hikâyede: Büyük Kaçış Fayı (kuzey kenarı, sol yanal) ve batı kenarı gerilmesi. |
| Ada Hendeği | Ada Bloğu / Doğu Havza Levhası | dalma (%70) | 1808 | +0.4 | Ada Bloğu | Doğu Havza Levhası, Ada Bloğu altına dalıyor (0.4 cm/yıl). Hikâyede: Ada Hendeği; Doğu Havza, Ada Bloğu'nun altına. |
| İç deniz kuzey fayı | Doğu Havza Levhası / Kuzey Levhası | okyanus dönüşüm fayı (%33) | 1696 | +0.1 | — | Doğu Havza Levhası ile Kuzey Levhası yan yana kayıyor. Hikâyede: iç denizin kuzey kıyısı, Doğu Havza batıya kayar. |
| Doğu Hendeği kuzey kolu | Doğu Okyanusu Levhası / Kuzey Levhası | dalma (%53) | 1654 | +2.9 | Kuzey Levhası | Doğu Okyanusu Levhası, Kuzey Levhası altına dalıyor (2.9 cm/yıl). Hikâyede: Doğu Hendeği'nin kuzey kolu; Doğu Okyanusu, Kuzey'in altına (kuzey ucunda yanal). |
| Orta Blok kuzey kenarı | Doğu Havza Levhası / Orta Blok | dalma (%41) | 1566 | +0.2 | Orta Blok | Doğu Havza Levhası, Orta Blok altına dalıyor (0.2 cm/yıl). Hikâyede: Orta Blok'un kuzey kıyısı, Kanal açılmasının kuzey kolu. |
| Güney Sırtı | Doğu Dil Levhası / Güney Okyanusu Levhası | okyanus sırtı (%100) | 1558 | -2.6 | — | Doğu Dil Levhası ile Güney Okyanusu Levhası birbirinden ayrılıyor (2.6 cm/yıl). Hikâyede: Güney Sırtı (Doğu Dil'in güneyi). |
| Kutup Hendeği | Büyük Okyanus Levhası / Kutup Levhası | dalma (%92) | 1446 | +1.3 | Kutup Levhası | Büyük Okyanus Levhası, Kutup Levhası altına dalıyor (1.3 cm/yıl). Hikâyede: Kutup Hendeği; Büyük Okyanus, Kutup Levhası'nın altına. |
| Mor çarpışması | Doğu Dil Levhası / Kuzey Levhası | okyanus sırtı (%100) | 1372 | -2.2 | — | Doğu Dil Levhası ile Kuzey Levhası birbirinden ayrılıyor (2.2 cm/yıl). Hikâyede: Mor Sıradağları; Doğu Dil, Kuzey'in (İnce Şerit) altına giriyor. |
| Eşik dalması | Eşik Bloğu / Kuzey Levhası | dalma (%60) | 1314 | +0.1 | Kuzey Levhası | Eşik Bloğu, Kuzey Levhası altına dalıyor (0.1 cm/yıl). Hikâyede: Eşik Bloğu, Kuzey'in (2) altına; Dinar tipi kıyıya paralel bindirme sıraları, volkan yayı yok; batı ucunda geri çekilme (ayrılma). |
| Doğu Hendeği Kaçış kesimi | Doğu Okyanusu Levhası / Kaçış Bloğu | dalma (%100) | 1167 | +6.7 | Kaçış Bloğu | Doğu Okyanusu Levhası, Kaçış Bloğu altına dalıyor (6.7 cm/yıl). Hikâyede: Doğu Hendeği; Doğu Okyanusu, Kaçış Bloğu'nun altına (kıyıya paralel kesimde yanal). |
| Eşik doğu kenarı | Doğu Havza Levhası / Eşik Bloğu | okyanus dönüşüm fayı (%62) | 905 | -0.1 | — | Doğu Havza Levhası ile Eşik Bloğu yan yana kayıyor. Hikâyede: Eşik'in doğu kenarı. |
| Güneydoğu Kanalı | Doğu Dil Levhası / Orta Blok | okyanus sırtı (%100) | 894 | -3.9 | — | Doğu Dil Levhası ile Orta Blok birbirinden ayrılıyor (3.9 cm/yıl). Hikâyede: Güneydoğu Kanalı (8 MYÖ'den beri okyanus kabuğu). |
| Güneydoğu Kanalı | Doğu Dil Levhası / Orta Blok | okyanus sırtı (%100) | 591 | -2.0 | — | Doğu Dil Levhası ile Orta Blok birbirinden ayrılıyor (2.0 cm/yıl). Hikâyede: Güneydoğu Kanalı (8 MYÖ'den beri okyanus kabuğu). |
| Eşik yay ardı havzası | Ada Bloğu / Eşik Bloğu | okyanus dönüşüm fayı (%100) | 312 | -0.1 | — | Ada Bloğu ile Eşik Bloğu yan yana kayıyor. Hikâyede: Eşik ile Ada arası sığ yay ardı havzası. |
| İç deniz kuzey fayı | Doğu Havza Levhası / Kuzey Levhası | okyanus sırtı (%76) | 193 | -0.3 | — | Doğu Havza Levhası ile Kuzey Levhası birbirinden ayrılıyor (0.3 cm/yıl). Hikâyede: iç denizin kuzey kıyısı, Doğu Havza batıya kayar. |

## 5. Amaçlanan tür ile Bird sınıfı

Sahibin `sinirlar.json`'undaki amaçlanan türler ile bu modelin Bird sınıfı, sınır başına. Uyum = paketin seçtiği kesimde (kara: en az bir yanı kara olan adımlar; deniz: iki yanı deniz; hepsi) amaçlanan türlerden birine düşen adımların uzunluk payı (ayrılma = OSR, CRB; yanal = OTF, CTF; yaklaşma = SUB, OCB, CCB). 'paket' sütunu sahibin kendi ölçümü. Uzunluk ağırlıklı uyum bu modelde **0.91** (paket 0,91). Hikâyenin kuralı: ayrılırsa **tablo esas alınır**, fark not edilir.

| levhalar | hikâyedeki tür | kesim | km | uyum | paket | sınıf payları |
|---|---|---|---|---|---|---|
| Güney Okyanusu Levhası / Büyük Okyanus Levhası | ayrılma | hepsi | 26366 | %90 | %99 | SUB %49, OSR %41, PAS %5, OTF %5 |
| Doğu Okyanusu Levhası / Büyük Okyanus Levhası | ayrılma | hepsi | 11400 | %100 | %100 | OSR %87, OTF %13 |
| Kuzey Levhası / Batı Okyanusu Levhası | ayrılma | hepsi | 11450 | %100 | %100 | OSR %89, OTF %11 |
| Batı Okyanusu Levhası / Büyük Okyanus Levhası | dalma | hepsi | 10585 | %100 | %96 | SUB %100 |
| Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma | hepsi | 6411 | %75 | %76 | SUB %75, OTF %23, OSR %3 |
| Kuzey Levhası / Kutup Levhası | ayrılma | hepsi | 5081 | %96 | %95 | OSR %85, OTF %11, SUB %4 |
| Kutup Levhası / Büyük Okyanus Levhası | dalma | hepsi | 5630 | %98 | %95 | SUB %98, OTF %2 |
| Batı Okyanusu Levhası / Güney Okyanusu Levhası | yanal | hepsi | 4631 | %68 | %69 | OSR %52, SUB %32, OTF %15 |
| Kuzey Levhası / Güney Okyanusu Levhası | ayrılma | hepsi | 5601 | %100 | %99 | OSR %100 |
| Kuzey Levhası / Orta Blok | kıta çarpışması | kara | 1994 | %100 | %82 | CCB %97, SUB %3 |
| Kuzey Levhası / Doğu Dil Levhası | kıta çarpışması | kara | 2557 | %100 | %80 | CCB %98, SUB %2 |
| Kuzey Levhası / Doğu Okyanusu Levhası | dalma | hepsi | 4478 | %100 | %100 | SUB %83, OTF %17 |
| Doğu Okyanusu Levhası / Kutup Levhası | yanal | hepsi | 3788 | %100 | %100 | OSR %51, OTF %43, SUB %6 |
| Kuzey Levhası / Ada Bloğu | ayrılma | hepsi | 3427 | %63 | %73 | OSR %39, SUB %32, OTF %21, CCB %5, CRB %3 |
| Doğu Dil Levhası / Uzun Yarımada Bloğu | ayrılma | hepsi | 2975 | %98 | %72 | OSR %65, OTF %20, CRB %7, CTF %6, SUB %2 |
| Doğu Dil Levhası / Doğu Havza Levhası | yanal | hepsi | 2851 | %89 | %80 | SUB %58, CTF %17, OTF %14, CRB %11 |
| Orta Blok / Uzun Yarımada Bloğu | yanal | hepsi | 2927 | %72 | %87 | OTF %38, SUB %21, OSR %13, CTF %11, CRB %9, CCB %8 |
| Batı Okyanusu Levhası / Kutup Levhası | yanal | hepsi | 3375 | %100 | %97 | OTF %94, OSR %6 |
| Doğu Okyanusu Levhası / Güney Okyanusu Levhası | yanal | hepsi | 3072 | %95 | %97 | OTF %88, OSR %7, SUB %5 |
| Kuzey Levhası / Kaçış Bloğu | yanal | kara | 1559 | %86 | %93 | CRB %71, CCB %14, CTF %14 |
| Kuzey Levhası / Doğu Havza Levhası | yanal | hepsi | 1888 | %49 | %61 | OTF %30, SUB %29, CTF %19, CRB %14, OSR %8 |
| Ada Bloğu / Doğu Havza Levhası | dalma | hepsi | 1808 | %70 | %82 | SUB %70, OTF %30 |
| Orta Blok / Doğu Havza Levhası | ayrılma | hepsi | 1566 | %59 | %72 | SUB %41, CRB %35, CTF %13, OTF %11 |
| Kuzey Levhası / Eşik Bloğu | dalma | hepsi | 1314 | %72 | %88 | SUB %60, CTF %24, CRB %12, OTF %4 |
| Doğu Dil Levhası / Orta Blok | ayrılma | hepsi | 1485 | %100 | %86 | OSR %100 |
| Doğu Dil Levhası / Güney Okyanusu Levhası | ayrılma | hepsi | 1558 | %100 | %80 | OSR %100 |
| Doğu Havza Levhası / Eşik Bloğu | yanal | hepsi | 905 | %100 | %64 | OTF %62, OSR %31, CTF %6 |
| Doğu Okyanusu Levhası / Kaçış Bloğu | dalma | hepsi | 1167 | %100 | %100 | SUB %100 |
| Ada Bloğu / Eşik Bloğu | ayrılma | hepsi | 313 | %100 | %100 | OTF %100 |

## 6. Dağlar ve yer şekilleri (kıta)

![kıta](gorsel/levha_haritasi.png)

En yüksek noktalar araziden ölçüldü (sınırın 300-450 km'si içinde ya da levhanın karasında).

| ad | yer (enlem, boylam) | yükseklik (m) | gerçek benzeri | kökeni |
|---|---|---|---|---|
| Mor Sıradağları | 39.4, 15.2 | 6066 | Kafkas ölçeğinde Himalaya benzeri | 3, 2'nin altına giriyor (50 MYÖ'den beri); arkasında ~1 km'lik Şerit Yaylası. Hikâyede en yüksek doruk 6,4 km, sırt çoğunlukla 4-5 km; arazide ölçülen yükseklik yanda (en yüksek nokta max_elev_m ile sınırlı). |
| Sarı Sıradağları | 24.7, -10.2 | 3493 | Zagros / Tayvan benzeri | 5, 4'ün altına giriyor (8 MYÖ'den beri); genç, dik, en yüksek güney orta kesim. |
| Doğu Yay Dağları | 26.9, 23.3 | 5279 | And benzeri yay | Doğu Okyanusu, Doğu Hendeği'nde 3'ün altına dalıyor. |
| Uzun Yarımada sırtı | 13.3, -3.8 | 1513 | Ölü Deniz fayı kıyısı | 7, 5'e bastırarak kuzeybatıya kayıyor; dar, dik sırt. |
| İç denizdeki ada (6) | 24.7, -10.2 | 3493 | Ege / Tiren benzeri | Yay ardı gerilmesi: parmak biçimli horst ve grabenler; Ada Hendeği güneyinde. |
| Köprü Kıstağı | 30.4, -28.1 | 400 | Panama benzeri | 3 MYÖ'de 1 ile 4 arasındaki boğazı kapattı; 80-400 m. |

Sahibin yer adları (`tarih.json` "yer_adlari", atlas enlem ve boylamı):

| ad | enlem | boylam | tür |
|---|---|---|---|
| ULU DAĞLAR | 50.5 | -38.7 | harita etiketi |
| Ak Kalkan | 51.8 | -30.8 | harita etiketi |
| MAVİ DAĞLAR | 50.3 | -11.7 | harita etiketi |
| UZAK SIRA | 49.7 | 26.5 | harita etiketi |
| Boz Kalkan | 62.9 | 20.1 | harita etiketi |
| Tuzak Çanağı | 47.5 | 14.3 | harita etiketi |
| ÇANAK SIRALARI | 54.8 | 7.7 | harita etiketi |
| KAYNAK SIRASI | 48.8 | -2.7 | harita etiketi |
| MOR SIRADAĞLARI | 40.3 | 16.0 | harita etiketi |
| Kızıl Basamaklar | 24.8 | 7.6 | harita etiketi |
| DOĞU YAY DAĞLARI | 21.5 | 21.3 | harita etiketi |
| KÖPRÜ DAĞLARI | 29.6 | -37.9 | harita etiketi |
| Köz Yaylası | 21.3 | -35.0 | harita etiketi |
| Köz Masifleri | 10.1 | -30.9 | harita etiketi |
| SARI SIRADAĞLARI | 13.5 | -12.2 | harita etiketi |
| Sarı Ön Havzası | 12.2 | -7.9 | harita etiketi |
| Uzun Yarımada Sırtı | 13.2 | -0.6 | harita etiketi |
| İç Deniz | 34.2 | -5.0 | deniz |
| Batı Körfezi | 30.3 | -35.1 | deniz |
| Güneydoğu Kanalı | 14.5 | 2.0 | deniz |
| Kuzey Okyanusu | 64.2 | 3.8 | okyanus |
| Doğu Okyanusu | 16.7 | 28.3 | okyanus |
| Güney Okyanusu | 0.4 | -9.4 | okyanus |
| Mor Sıradağları | 38.9 | 14.7 | dağ kuşağı |
| Kuzey Kenar Sırası | 44.3 | 20.7 | dağ kuşağı |
| Şerit Sırtları | 42.4 | 22.1 | dağ kuşağı |
| Uzak Sıra | 52.2 | 13.5 | dağ kuşağı |
| Mavi Dağlar | 51.4 | -9.1 | dağ kuşağı |
| Ulu Dağlar | 45.5 | -38.3 | dağ kuşağı |
| Köprü Dağları | 29.2 | -39.0 | dağ kuşağı |
| Köz Masifleri | 16.6 | -29.0 | dağ kuşağı |
| Sarı Sıradağları | 14.9 | -11.9 | dağ kuşağı |
| Kanal Omzu (3) | 18.0 | 2.5 | dağ kuşağı |
| Kanal Omzu (5) | 19.0 | -4.1 | dağ kuşağı |
| Uzun Yarımada Sırtı | 11.9 | 0.4 | dağ kuşağı |
| Doğu Yay Dağları | 23.2 | 22.1 | dağ kuşağı |
| Kanca Yayı | 25.5 | 19.7 | dağ kuşağı |
| Güneydoğu Yay Dağları | 9.2 | 20.5 | dağ kuşağı |
| Ada Omurgası | 31.8 | -11.4 | dağ kuşağı |
| 1 İç Deniz Omzu | 37.3 | -20.3 | dağ kuşağı |
| Doğu Düğümü | 35.2 | 33.5 | dağ kuşağı |
| Mor Yaylası | 41.4 | 21.0 | plato |
| Kum Havzası | 48.0 | 14.7 | plato |
| Kızıl Basamaklar | 20.5 | 10.8 | plato |
| Kuzey Tuzakları | 58.1 | 13.8 | plato |
| Köz Yaylası | 17.1 | -26.6 | plato |
| Mor Ön Ovası | 34.4 | 15.2 | ova |
| Sarı Ön Havzası | 14.7 | -9.0 | ova |
| Batı Kıyı Ovası (1) | 47.3 | -40.5 | ova |
| Doğu Hendeği | 18.6 | 25.3 | hendek |
| Ada Hendeği | 23.4 | -10.0 | hendek |
| Doğu İç Deniz | 30.9 | -0.8 | havza |
| Batı İç Deniz | 26.4 | -24.0 | havza |
| Kanal Kuzey | 20.2 | -0.6 | havza |

## 7. Tarih (eskiden yeniye)

Sahibin `tarih.json`'undan; 13 dönem, 119 olay. Olaylar `ozet.json`'da.

1. **3400-2500 MYÖ, Kalkanların doğuşu**: Kıtanın en eski kabuğu dört ayrı çekirdekte oluştu. Bugün 1'in kuzeyinde Ak Kalkan, 2'nin kuzeyinde ve kenarlarında Boz Kalkan, 2'nin ortasında (Tuzak Çanağı'nın altında) Kır Çekirdeği ve 3'ün ortasında Kızıl Kalkan bu dönemin kayalarını taşır. Bu çekirdekler o zaman birbirinden binlerce kilometre uzaktı. Hepsi kalın, soğuk ve yüzer bir kök geliştirdi; sonraki üç milyar yıl boyunca hemen hiç deforme olmamalarının nedeni bu köktür. Ak ve Boz bugün düz, alçak ve buzulların kazıdığı göllerle dolu ovalardır; Kır Çekirdeği Tuzak Çanağı'nın tabanı olarak bütün halinde yükseltildi, Kızıl Kalkan bazalt örtünün altındadır.
2. **2100-1700 MYÖ, Kaynak orojenleri**: Kır Çekirdeği ile Boz Kalkan arasındaki dar Kaynak Okyanusu, Boz'un altına dalarak kapandı ve 2'nin bugünkü iç kısmı tek parça oldu. Ak Kalkan'ın güney kenarına da yaylar ve küçük kıta parçaları eklendi. Bu dönemin sıradağları çoktan aşındı; izleri yalnız Kır'ın batısında kuzey güney (Kaynak Sırası) ve kuzeyinde doğu batı (Uzak Sıra ve Çanak Sıraları) uzanan hafif sırtlar, göl dizileri ve nehirlerin aniden yön değiştirdiği yerlerde görülür.
3. **1300-750 MYÖ, İlk Birlik**: Kuzey çekirdekleri (Ak, Boz ve Kır), Kızıl Kalkan'ı taşıyan Güney Kıtası ve küçük Batı Kıtası İlk Birlik adını verdiğim bir süper kıtada toplandı. Batı Kıtası 1'in batı kenarına çarptı ve bugünkü batı kıyısına paralel uzun bir çarpışma kuşağı yükseldi: Ulu Dağlar. Süper kıta 800 ile 750 milyon yıl önce parçalandığında 1 ile 2 arasında Ata Okyanusu açıldı. Ulu Dağlar bugün 1'in batısında yuvarlak sırtlı, 1300 metreyi pek aşmayan eski dağlardır.
4. **750-520 MYÖ, Buz ve Ata Okyanusu**: Ata Okyanusu genişlerken iki büyük buzullaşma oldu ve buzullar tropik enlemlere kadar indi. 1 ve 2'nin edilgen kenarlarında kalın kıyı çökelleri birikti. Bu çökeller sonraki çarpışmada Mavi Dağlar'ın kıvrımlı kayalarını oluşturacaktı.
5. **520-400 MYÖ, Mavi orojeni**: Ata Okyanusu 2'nin batı kenarının altına dalarak kapanmaya başladı. Önce okyanus içi yaylar, sonra küçük kıta parçaları 2'ye eklendi. 430 milyon yıl önce 1 ile 2 çarpıştı ve mavi çizgi boyunca Kaledonya benzeri bir sıradağ yükseldi. Bu dikiş bugün de kabuğun en zayıf yerlerinden biri: kuzey kıyıdaki dar ve uzun girinti, buzulların bu eski zayıflık hattını oyarak açtığı bir fiyorttur. Mavi Dağlar sonraki dönemlerde birkaç kez hafifçe yeniden yükseldi ve bugün 1500 ile 1800 metrelik yaylalar halinde duruyor.
6. **400-290 MYÖ, Köz orojeni ve Büyük Birlik**: Kuzey Kıtası'nın güneyindeki Orta Okyanus, güneyden gelen Güney Kıtası'nın önünde kapandı. Okyanus kapanırken araya sıkışan yaylar ve kıta parçaları 1'in güney kenarına eklendi; bugünkü 4'ün temeli bu parçalardan oluşur. 320 milyon yıl önce Güney Kıtası çarptı ve Köz orojeni yükseldi. Böylece Büyük Birlik süper kıtası oluştu. Çarpışma batıdan başladığı için doğuda kapanmayan kama biçimli bir okyanus kaldı: Mor Okyanusu. 4'ün içindeki granit masifleri ve yuvarlak tepeler bu dağların aşınmış kökleridir. Ön ülke havzalarında, o zaman ekvatorda olan bataklıklarda kalın kömür katmanları birikti. Büyük Birlik'i dünya okyanusu (Büyük Okyanus) çevreliyordu.
7. **290-200 MYÖ, Mor kaması ve İnce Şerit**: Büyük Birlik'in içi kurak ve sıcaktı; kızıl kumtaşları ve tuz gölleri yaygındı. Mor Okyanusu'nun güney kıyısında, Güney Kıtası'nın kenarından uzun ve ince bir kıta şeridi koptu. Arkasında Yeni Mor Okyanusu açılırken önündeki Eski Mor Okyanusu 2'nin altına daldı. İnce Şerit 210 milyon yıl önce 2'nin güney kenarına yapıştı. Bugünkü Şerit Yaylası'nın kabuğu çoğunlukla bu şerittir; yaylanın içindeki doğu batı uzanan sırtlar bu eski dikişlerin yeniden sıkışmasıdır. 252 milyon yıl önce 2'nin kuzeyinde büyük bir bazalt püskürmesi oldu; o dönemde canlıların büyük kısmı yok oldu. Kuzey Tuzakları'nın kalın kesimi bugün Boz Kalkan'ın üzerinde, Tuzak Çanağı'nın kuzeyinde basamaklı bir bazalt yaylasıdır; ince akıntıları çanağın tabanında, Kır Çekirdeği'nin üstünde genç çökellerin altında kalır (çanağın adı buradan).
8. **200-130 MYÖ, Büyük Birlik'in parçalanması**: Süper kıta batıdan ve güneyden yarıldı. 190 milyon yıl önce 1 ile 4'ün batısında, eski Ulu dikişinin batısından Batı Kıtası koptu ve Batı Okyanusu açılmaya başladı; batı kıyıları o zamandan beri sakin, geniş sahanlıklı edilgen kenarlardır. Batı Kıtası gerilerek inceldi; bugün Batı Okyanusu sırtının ötesinde, çoğu deniz altında kalan Batı Platosu'dur. 160 milyon yıl önce Güney Kıtası 4'ten ayrıldı ve Güney Okyanusu açıldı; Güney Kıtası da yarılmalarla inceldi ve bugün güneyde, Güney Sırtı'nın ötesinde, yaklaşık 30 ile 73°G arasında çoğu deniz altında kalan bir kıtadır (Zealandia benzeri). Aynı sıralarda kuzeyde Büyük Okyanus ile Kutup Levhası arasındaki sırt kuzey kenarın hendeğine vardı; kuzey kenarındaki dalma durdu ve kuzey kıyısı edilgen kenar oldu. 150 milyon yıl önce Güney Kıtası'nın kuzeydoğusundan 3, 5 ve 7'yi taşıyan bir parça koptu ve kuzeye, Yeni Mor Okyanusu'na doğru yola çıktı. Yeni Mor Okyanusu'nun kuzey kenarı İnce Şerit'in altına dalmaya başladı ve 2'nin güney kenarında And tipi bir volkan sırası yükseldi.
9. **130-85 MYÖ, Makas açılması**: 4, 6 ile birlikte 1'den ayrıldı. Açılma bir makas gibiydi: dönme merkezi batı körfezinin batı ucundaydı ve 4, 45 milyon yılda yaklaşık 29° saat yönünde döndü. İç denizin batısı ile batı körfezi doğuya doğru genişleyen bir kama olarak açıldı; doğuda okyanus kabuğu oluştu, batıda kabuk yalnız inceldi. Bu dönüş batıdaki kara köprüsünü sıkıştırdı: dönme merkezinin öbür yanında kalan köprüde 95 milyon yıl önce Köprü Dağları yükselmeye başladı. 1'in iç denize bakan kıyıları yarık omzu olarak yükseldi.
10. **85-50 MYÖ, Kuzeye koşu**: 3, 5 ve 7'yi taşıyan Doğu Parça Yeni Mor Okyanusu'nu hızla geçti. En hızlı olduğu 66 ile 50 milyon yıl arasında yılda yaklaşık 6,5 cm ilerledi. 66 milyon yıl önce bir sıcak noktanın üzerinden geçti: 3'ün ortası taşkın bazaltlarıyla örtüldü ve bugünkü Kızıl Basamaklar oluştu. Bu sırada Doğu Okyanusu 3'ün doğu kenarının altına dalmaya başladı. Köprü Dağları bu dönemde en yüksek haline ulaştı.
11. **50-25 MYÖ, Mor çarpışması**: 3, 2'ye (İnce Şerit'in güney kenarına) önce doğu ucundan, yaklaşık 50 milyon yıl önce çarptı. Çarpışma batıya doğru ilerledi ve 35 milyon yıl önce batı ucuna ulaştı. 3 saat yönünün tersine yavaşça dönerek geldiği için doğu ucu hep daha hızlı sıkıştı. 3'ün kuzey kenarı 2'nin altına daldı ve yaklaşık 1000 km genişliğinde ince ve sıcak bir kıta kenarı bu dalmada kayboldu. İnce olduğu için dalmaya direnmedi ve kabuk az kalınlaştı: çarpışma dar bir Mor Sıradağları kuşağı (bugün en yüksek doruk 6,4 km, sırt boyunca çoğunlukla 4 ile 5 km; atlasın yaklaşık 10 km'lik hücrelerinde doruk 5,5 km) ve arkasında 1 km dolayında alçak bir yayla (Şerit Yaylası) yükseltti; Kafkas ölçeğinde, Himalaya ölçeğinde değil. Sıkışmanın küçük bir kısmı kuzeye iletildi ve Uzak Sıra eski dikişler boyunca yeniden yükseldi. Batı ucu yavaş kapandığı için orada kapanmamış bir deniz kolu kaldı: bugünkü üçgen koy. Yeni Mor Okyanusu'nun 3'ün batısında kalan parçası kuşatıldı; doğu iç denizin tabanı bu eski okyanusun kalıntısıdır: bugünkü Doğu Havzası (en derin yaklaşık 3,4 km).
12. **25-2,6 MYÖ, İç deniz evresi**: Doğu iç denizin okyanus tabanı 6'nın altına dalmaya başladı ve dalan levha güneye doğru geri çekildi. Üstteki 6 gerildi; parmak biçimli yarımadaları ve aralarındaki körfezler bu gerilmenin yükselmiş bloklar ile çöküntüler halindeki izidir. 6, 4'ten koparak güneye kaydı ve güney açığında küçük volkan adaları yükseldi. Aynı dönemde 4'ün doğu kenarının altına dalan levhanın çekişi 5'i batıya sürükledi: 5, 22 milyon yıl önce 3'ten koptu ve arkasında güneydoğu kanalı yarık olarak açıldı. Kanalın kuzeyinde 8 milyon yıldan beri okyanus kabuğu oluşuyor. 5 dönerek ilerlediği için güney ucu önce, yaklaşık 8 milyon yıl önce 4'e çarptı; Sarı Sıradağları en yüksek güney orta kesimdedir ve kuzeye doğru alçalır. 5'in güney ucu kanal fayı boyunca kesildi ve kuzeybatıya sürüklenen 7 oldu. 7, 5'e sıkışarak bastırdığı için dar ve dik bir dağ sırtı taşır; kuzeyindeki dar girinti ilerlemeden kalmış bir yarık koludur.
13. **2-0 MYÖ, Buzul çağları ve bugün**: Kuzeyde, 40. enlemin üstünde büyük buz örtüleri defalarca ilerleyip çekildi. 1 ve 2'nin kuzeyi buzla kazındı: sayısız küçük göl, fiyortlar, sürüklenmiş kaya örtüsü. Mor Sıradağları, Uzak Sıra ve Sarı Sıradağları'nda dağ buzulları vadileri derinleştirdi. Deniz seviyesi buzul dönemlerinde 120 metreye kadar düştü; son buzul çağından sonra yükselen deniz 4'ün güney kıyısındaki dallı nehir vadilerini boğarak bugünkü girintili kıyıyı yarattı. Bugün iki çarpışma etkin: 3, 2'nin altına; 5, 4'ün altına giriyor. 3 milyon yıl önce kapanan Köprü Kıstağı 1 ile 4'ü karadan bağlar ve iç denizin batı çıkışını kapatır.

## 8. Açık kararlar

- 400 MYÖ'den eski bütün konumlar şematik; batık kıtaların (Batı Platosu, Güney Kıtası) derinliği belirlenmedi (PAKET.md).
- Doğu Dil Levhası dönerek ilerliyor (doğu ucu ~2,4, batı ucu ~1,2 cm/yıl); Euler vektörüne 0,3°/My dönme eklendi. Eşik Bloğu da 0,3°/My döner.

## 9. Dosyalar

- `../../girdi/tektonik/PAKET.md`: sahibin son tektonik paketi: dosyalar, bloklar, düzeltilen çelişkiler, seçimler
- `../../girdi/tektonik/tarih.json`: dönemler, olaylar, sınır çizelgesi, eski okyanuslar, yer şekilleri (tek kaynak olaylar.py)
- `../../girdi/tektonik/gecmis/gecmis.geojson`: 91 yaş için geri kurgu: bloklar, okyanus adları, sırtlar, hendekler
- `gorsel/levha_dunya.png`: tüm gezegen, Equal Earth
- `gorsel/levha_kure.png`: iki küre görünümü
- `gorsel/levha_haritasi.png`: kıta ayrıntısı, zaman çizelgesi
- `sinirlar.geojson`: her sınır adımı bir LineString; özellikler: sinir, sol, sag, sinif, ust, yaklasma, yanal, km, goruntude
- `levha_kimlik.png`: model ızgarası (0,1°; 3600×1800, satır 0 = 90°K), değer = levha kimliği (sahibin tuvalinden)
- `levhalar.json`: levha alanları, Euler kutupları, amaçlanan türle karşılaştırma
- `../../girdi/tektonik/`: sahibin girdileri (levha_kimlik_tuval.png, levhalar.json, sinirlar.json, okyanus_tabani_yasi_tuval.png, bloklar/), 16k kaydı
- `README.md`: kararların tarihçesi (geçersiz eski hikâye belge/gecmis/GUNLUK.md'de)
