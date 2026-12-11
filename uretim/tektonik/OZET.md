# Dünyam levha tektoniği — özet

Bu belge kendi başına okunacak biçimde yazıldı (başka bir kişi ya da yapay zekâ sohbeti için). Aynı bilgi makine için `ozet.json`'da. Hikâyenin tamamı `girdi/tektonik/HIKAYE.md`'de, kararların tarihçesi `README.md`'de. Belge `uretim/tektonik/ozet.py` ile modelden üretilir; elle düzenleme, betiği koş.

## 1. Kısaca

Dünyam kurgusal bir gezegen: yarıçap 6371 km, gün 23.934 saat, eksen eğikliği 23.44°. Tek bir kıtası var (yaklaşık 60°K ile 7°G, 47°B ile 43°D arası); gerisi okyanus. Kıta yedi parçadan oluşur ve bugün iki çarpışma etkindir: 3, 2'nin altına giriyor (Mor Sıradağları); 5, 4'ün altına giriyor (Sarı Sıradağları). 3 milyon yıl önce 1 ile 4 arasındaki boğaz Köprü Kıstağı ile kapandı. Eski hikâyenin adları (Duvar, Alt Kıta, İber, Ege, Yarımada, Güneybatı, And tipi batı çarpışması) geçersizdir.

![tüm gezegen](gorsel/levha_dunya.png)

## 2. Okuma kuralları

- Koordinat: enlem kuzey +, boylam doğu + (−180..180), derece.
- Hız: cm/yıl, **Kuzey Levhası sabit** kabul edilir; diğer hızlar ona göredir (sahibin `girdi/tektonik/levhalar_hikaye.json`'u).
- Kıta levhaları (1-7) sahibin levha kimliği görüntüsünden kayıtla enlem ve boylama çevrildi. Kıta ile uzak sırtlar arasındaki okyanus en yakın kıta levhasına verildi (edilgen kenar). Batı Okyanusu, Kutup ve Güney Okyanusu levhaları hikâyede yer tutucu; yerleri atlasın eski gezegen ölçekli modelinden (sırtlar aynı), Büyük Okyanus Levhası yalnız atlasta var.
- Sınır türü elle yazılmadı: her ~55 km'lik sınır adımında iki levhanın göreli hızından hesaplandı (Bird 2003, PB2002 ölçütü): göreli hız sınıra 20°'den yakınsa **yanal**, değilse **yaklaşma** ya da **ayrılma**; iki yanı denizse okyanusal, değilse kıtasal. Hikâyedeki amaçlanan türle karşılaştırma bölüm 5'te.
- [tasarım] işaretli sınırlar sahibin görüntüsünde yok: görüntü çerçevesinin dışındaki uzantılar ya da uzak okyanus sınırları.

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
| 1 | Kuzey Levhası | kıta + okyanus | 1, 2 (şerit dahil), 4; Köprü Kıstağı; iç denizin batısı; kuzey, batı ve güney sahanlıkları | 117.8 | %20 | sabit (çerçeve) | Ada Bloğu, Batı Okyanusu Levhası, Doğu Dil Levhası, Doğu Havza Levhası, Doğu Okyanusu Levhası, Güney Okyanusu Levhası, Kutup Levhası, Orta Blok |
| 2 | Doğu Dil Levhası | kıta + okyanus | 3 ve doğu kıyısının önü, Doğu Hendeği'ne kadar | 10.2 | %64 | kuzeye (dönerek) 1.8 cm/yıl | Doğu Havza Levhası, Doğu Okyanusu Levhası, Kuzey Levhası, Orta Blok, Uzun Yarımada Bloğu |
| 3 | Orta Blok | kıta + okyanus | 5 (Sarı Sıradağları'nın doğu şeridi, Sarı Ön Havzası) | 5.0 | %28 | batıya 2.8 cm/yıl | Doğu Dil Levhası, Doğu Havza Levhası, Doğu Okyanusu Levhası, Güney Okyanusu Levhası, Kuzey Levhası, Uzun Yarımada Bloğu |
| 4 | Uzun Yarımada Bloğu | kıta + okyanus | 7 (Uzun Yarımada) | 2.0 | %21 | kuzeybatıya 4.6 cm/yıl | Doğu Dil Levhası, Orta Blok |
| 5 | Ada Bloğu | kıta + okyanus | 6 (iç denizdeki ada) | 1.8 | %49 | güneye 0.7 cm/yıl | Doğu Havza Levhası, Kuzey Levhası |
| 6 | Doğu Havza Levhası | okyanus | iç denizin doğusu ve güneyi (eski Mor Okyanusu kalıntısı) | 2.1 | %0 | batıya 0.5 cm/yıl | Ada Bloğu, Doğu Dil Levhası, Kuzey Levhası, Orta Blok |
| 7 | Doğu Okyanusu Levhası | okyanus | Doğu Hendeği'nin dışındaki okyanus | 80.7 | %0 | batıya 6.5 cm/yıl | Büyük Okyanus Levhası, Doğu Dil Levhası, Güney Okyanusu Levhası, Kutup Levhası, Kuzey Levhası, Orta Blok |
| 8 | Batı Okyanusu Levhası (yer tutucu) | okyanus | batıda, uzak sırtın ötesi | 99.0 | %0 | batıya 2.4 cm/yıl | Büyük Okyanus Levhası, Güney Okyanusu Levhası, Kutup Levhası, Kuzey Levhası |
| 9 | Kutup Levhası (yer tutucu) | okyanus | kuzeyde, uzak sırtın ötesi | 6.0 | %0 | kuzeye 0.6 cm/yıl | Batı Okyanusu Levhası, Büyük Okyanus Levhası, Doğu Okyanusu Levhası, Kuzey Levhası |
| 10 | Güney Okyanusu Levhası (yer tutucu) | okyanus | güneyde, uzak sırtın ötesi | 102.2 | %0 | güneye 1.5 cm/yıl | Batı Okyanusu Levhası, Büyük Okyanus Levhası, Doğu Okyanusu Levhası, Kuzey Levhası, Orta Blok |
| 11 | Büyük Okyanus Levhası (yer tutucu) | okyanus (atlasın kendi levhası) | uzak yarıküre; atlasın gezegen ölçekli okyanus levhası (hikâyede yok) | 83.3 | %0 | kuzeydoğuya 1.8 cm/yıl | Batı Okyanusu Levhası, Doğu Okyanusu Levhası, Güney Okyanusu Levhası, Kutup Levhası |

## 4. Sınırlar

Uzunluğa göre sıralı; 150 km'den kısa parçalar tabloda yok (hepsi `ozet.json`'da). 'yaklaşma' artıysa levhalar birbirine yaklaşıyor, eksiyse ayrılıyor. Aynı levha çifti birden çok parçaya bölünmüşse her parça ayrı satır.

| sınır | arasındaki levhalar | baskın tür (Bird) | uzunluk (km) | yaklaşma (cm/yıl) | üst levha | anlamı |
|---|---|---|---|---|---|---|
| batı okyanus sırtı (uzak) | Batı Okyanusu Levhası / Kuzey Levhası | okyanus sırtı (%94) | 17188 | -1.5 | — | [tasarım] Batı Okyanusu Levhası ile Kuzey Levhası birbirinden ayrılıyor (1.5 cm/yıl). |
| Büyük Okyanus Levhası / Doğu Okyanusu Levhası | Büyük Okyanus Levhası / Doğu Okyanusu Levhası | okyanus sırtı (%85) | 16353 | -4.5 | — | [tasarım] Büyük Okyanus Levhası ile Doğu Okyanusu Levhası birbirinden ayrılıyor (4.5 cm/yıl). |
| Batı Okyanusu Levhası / Büyük Okyanus Levhası | Batı Okyanusu Levhası / Büyük Okyanus Levhası | okyanusal yakınlaşma (%90) | 14585 | +2.7 | Batı Okyanusu Levhası | [tasarım] Büyük Okyanus Levhası, Batı Okyanusu Levhası altına dalıyor (2.7 cm/yıl). |
| güney okyanus sırtı (uzak) | Güney Okyanusu Levhası / Kuzey Levhası | okyanus sırtı (%90) | 11815 | -1.0 | — | [tasarım] Güney Okyanusu Levhası ile Kuzey Levhası birbirinden ayrılıyor (1.0 cm/yıl). |
| Doğu Okyanusu Levhası / Güney Okyanusu Levhası | Doğu Okyanusu Levhası / Güney Okyanusu Levhası | okyanusal yakınlaşma (%60) | 9079 | +2.2 | Güney Okyanusu Levhası | [tasarım] Doğu Okyanusu Levhası, Güney Okyanusu Levhası altına dalıyor (2.2 cm/yıl). |
| Büyük Okyanus Levhası / Güney Okyanusu Levhası | Büyük Okyanus Levhası / Güney Okyanusu Levhası | okyanus sırtı (%60) | 7455 | -0.7 | — | [tasarım] Büyük Okyanus Levhası ile Güney Okyanusu Levhası birbirinden ayrılıyor (0.7 cm/yıl). |
| Doğu Hendeği | Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma (%65) | 6876 | +3.8 | Doğu Dil Levhası | Doğu Okyanusu Levhası, Doğu Dil Levhası altına dalıyor (3.8 cm/yıl). Hikâyede: dalma (Subduction), Doğu Hendeği: Doğu Okyanusu 3'ün altına dalıyor; Doğu Yay Dağları. |
| 2'nin doğu açığı | Doğu Okyanusu Levhası / Kuzey Levhası | dalma (%84) | 6207 | +3.2 | Kuzey Levhası | Doğu Okyanusu Levhası, Kuzey Levhası altına dalıyor (3.3 cm/yıl). Hikâyede: dalma (Subduction), 2'nin doğu açığı: Doğu Okyanusu batıya 6,5 cm/yıl kıtanın doğu kenarına dik yaklaşır, dalma (Doğu Hendeği'nin kuzeye devamı). |
| kuzey okyanus sırtı (uzak) | Kutup Levhası / Kuzey Levhası | okyanus sırtı (%59) | 6152 | -0.2 | — | [tasarım] Kutup Levhası ile Kuzey Levhası birbirinden ayrılıyor (0.2 cm/yıl). |
| Sarı Sıradağları | Kuzey Levhası / Orta Blok | dalma (%63) | 5191 | +2.6 | Kuzey Levhası | Orta Blok, Kuzey Levhası altına dalıyor (2.6 cm/yıl). Hikâyede: kıta çarpışması (Continental collision), Sarı Sıradağları: 5, 4'ün altına giriyor (Zagros benzeri, 8 MYÖ'den beri). |
| Batı Okyanusu Levhası / Güney Okyanusu Levhası | Batı Okyanusu Levhası / Güney Okyanusu Levhası | okyanus sırtı (%73) | 4741 | -0.5 | — | [tasarım] Batı Okyanusu Levhası ile Güney Okyanusu Levhası birbirinden ayrılıyor (0.5 cm/yıl). |
| Güneydoğu Kanalı | Doğu Dil Levhası / Uzun Yarımada Bloğu | okyanus sırtı (%67) | 3606 | -2.6 | — | Doğu Dil Levhası ile Uzun Yarımada Bloğu birbirinden ayrılıyor (2.6 cm/yıl). Hikâyede: ayrılma (Divergent), Güneydoğu Kanalı: 22 MYÖ'den beri açılan yarık, kuzeyinde okyanus kabuğu (Kızıldeniz benzeri). |
| Kanal fayı | Orta Blok / Uzun Yarımada Bloğu | okyanus dönüşüm fayı (%53) | 3344 | -0.2 | — | Orta Blok ile Uzun Yarımada Bloğu yan yana kayıyor. Hikâyede: yanal (Transform), Kanal fayı: 7, 5'e göre kuzeybatıya kayıyor (Ölü Deniz fayı benzeri). |
| Doğu Havza'nın doğu kenarı | Doğu Dil Levhası / Doğu Havza Levhası | dalma (%52) | 2990 | +0.3 | Doğu Dil Levhası | Doğu Havza Levhası, Doğu Dil Levhası altına dalıyor (0.3 cm/yıl). Hikâyede: yanal (Transform), Doğu Havza'nın doğu kenarı: yanal ve ayrılma karışık (yaklaşık %37 ve %37), zayıf hareket. |
| Mor Sıradağları | Doğu Dil Levhası / Kuzey Levhası | kıta çarpışması (%94) | 2664 | +1.6 | Kuzey Levhası | Doğu Dil Levhası, Kuzey Levhası levhasına çarpıyor, altına giriyor (1.6 cm/yıl). Hikâyede: kıta çarpışması (Continental collision), Mor Sıradağları: 3, 2'nin altına giriyor (Himalaya benzeri, 50 MYÖ'den beri). |
| Büyük Okyanus Levhası / Kutup Levhası | Büyük Okyanus Levhası / Kutup Levhası | okyanusal yakınlaşma (%71) | 2457 | +1.0 | Kutup Levhası | [tasarım] Büyük Okyanus Levhası, Kutup Levhası altına dalıyor (1.0 cm/yıl). |
| Ada Hendeği | Ada Bloğu / Doğu Havza Levhası | dalma (%59) | 2168 | +0.4 | Ada Bloğu | Doğu Havza Levhası, Ada Bloğu altına dalıyor (0.4 cm/yıl). Hikâyede: dalma (Subduction), Ada Hendeği: doğu iç deniz tabanı 6'nın altına dalıyor. |
| Ada'nın çevresi | Ada Bloğu / Kuzey Levhası | okyanus sırtı (%44) | 2008 | -0.2 | — | Ada Bloğu ile Kuzey Levhası birbirinden ayrılıyor (0.2 cm/yıl). Hikâyede: ayrılma (Divergent), Ada'nın çevresi: ada güneye çekilirken kuzey kolu ayrılma (yay ardı gerilmesi), batı ve doğu kolları yanal. |
| Doğu Okyanusu Levhası / Kutup Levhası | Doğu Okyanusu Levhası / Kutup Levhası | okyanusal yakınlaşma (%92) | 1656 | +2.0 | Doğu Okyanusu Levhası | [tasarım] Kutup Levhası, Doğu Okyanusu Levhası altına dalıyor (2.0 cm/yıl). |
| iç denizin kuzey kıyısı | Doğu Havza Levhası / Kuzey Levhası | dalma (%37) | 1636 | +0.0 | Kuzey Levhası | Doğu Havza Levhası, Kuzey Levhası altına dalıyor (0.0 cm/yıl). Hikâyede: yanal (Transform), iç denizin kuzey kıyısı: Doğu Havza batıya 0,5 cm/yıl, sınıra paralel kayma baskın (karışık, yaklaşık %46 yanal). |
| Doğu Okyanusu Levhası / Orta Blok | Doğu Okyanusu Levhası / Orta Blok | dalma (%92) | 1355 | +2.4 | Orta Blok | [tasarım] Doğu Okyanusu Levhası, Orta Blok altına dalıyor (2.4 cm/yıl). |
| Orta Blok'un kuzey kıyısı | Doğu Havza Levhası / Orta Blok | kıta yarığı (%61) | 1277 | -0.9 | — | Doğu Havza Levhası ile Orta Blok birbirinden ayrılıyor (0.9 cm/yıl). Hikâyede: ayrılma (Divergent), Orta Blok'un kuzey kıyısı: Orta Blok batıya giderken Doğu Havza'dan uzaklaşır; Güneydoğu Kanalı açılmasının kuzey kolu, ayrılma (hikâye tasarımı). |
| iç denizin kuzey kıyısı | Doğu Havza Levhası / Kuzey Levhası | dalma (%61) | 1147 | +0.2 | Kuzey Levhası | Doğu Havza Levhası, Kuzey Levhası altına dalıyor (0.2 cm/yıl). Hikâyede: yanal (Transform), iç denizin kuzey kıyısı: Doğu Havza batıya 0,5 cm/yıl, sınıra paralel kayma baskın (karışık, yaklaşık %46 yanal). |
| Batı Okyanusu Levhası / Kutup Levhası | Batı Okyanusu Levhası / Kutup Levhası | okyanusal yakınlaşma (%58) | 1140 | -0.0 | Batı Okyanusu Levhası | [tasarım] Kutup Levhası, Batı Okyanusu Levhası altına dalıyor (0.0 cm/yıl). |
| Batı Okyanusu Levhası / Güney Okyanusu Levhası | Batı Okyanusu Levhası / Güney Okyanusu Levhası | okyanusal yakınlaşma (%53) | 928 | +0.3 | Batı Okyanusu Levhası | [tasarım] Güney Okyanusu Levhası, Batı Okyanusu Levhası altına dalıyor (0.3 cm/yıl). |
| Batı Okyanusu Levhası / Kutup Levhası | Batı Okyanusu Levhası / Kutup Levhası | okyanus dönüşüm fayı (%65) | 913 | -0.3 | — | [tasarım] Batı Okyanusu Levhası ile Kutup Levhası yan yana kayıyor. |
| iç denizin kuzey kıyısı | Doğu Havza Levhası / Kuzey Levhası | okyanus dönüşüm fayı (%68) | 797 | -0.1 | — | Doğu Havza Levhası ile Kuzey Levhası yan yana kayıyor. Hikâyede: yanal (Transform), iç denizin kuzey kıyısı: Doğu Havza batıya 0,5 cm/yıl, sınıra paralel kayma baskın (karışık, yaklaşık %46 yanal). |
| Güney Okyanusu Levhası / Orta Blok | Güney Okyanusu Levhası / Orta Blok | okyanus dönüşüm fayı (%100) | 709 | +0.7 | — | [tasarım] Güney Okyanusu Levhası ile Orta Blok yan yana kayıyor. |
| Ada Hendeği | Ada Bloğu / Doğu Havza Levhası | dalma (%100) | 458 | +0.6 | Ada Bloğu | Doğu Havza Levhası, Ada Bloğu altına dalıyor (0.6 cm/yıl). Hikâyede: dalma (Subduction), Ada Hendeği: doğu iç deniz tabanı 6'nın altına dalıyor. |
| Güneydoğu Kanalı'nın kuzey ucu | Doğu Dil Levhası / Orta Blok | okyanus sırtı (%100) | 313 | -4.3 | — | [tasarım] Doğu Dil Levhası ile Orta Blok birbirinden ayrılıyor (4.3 cm/yıl). |
| Ada'nın çevresi | Ada Bloğu / Kuzey Levhası | dalma (%80) | 286 | +0.7 | Kuzey Levhası | Ada Bloğu, Kuzey Levhası altına dalıyor (0.7 cm/yıl). Hikâyede: ayrılma (Divergent), Ada'nın çevresi: ada güneye çekilirken kuzey kolu ayrılma (yay ardı gerilmesi), batı ve doğu kolları yanal. |
| Güneydoğu Kanalı'nın kuzey ucu | Doğu Dil Levhası / Orta Blok | okyanus sırtı (%100) | 178 | -2.6 | — | [tasarım] Doğu Dil Levhası ile Orta Blok birbirinden ayrılıyor (2.6 cm/yıl). |
| Ada Hendeği | Ada Bloğu / Doğu Havza Levhası | okyanus dönüşüm fayı (%100) | 178 | +0.0 | — | [tasarım] Ada Bloğu ile Doğu Havza Levhası yan yana kayıyor. |
| iç denizin kuzey kıyısı | Doğu Havza Levhası / Kuzey Levhası | okyanus sırtı (%100) | 173 | -0.4 | — | [tasarım] Doğu Havza Levhası ile Kuzey Levhası birbirinden ayrılıyor (0.4 cm/yıl). |
| Orta Blok'un kuzey kıyısı | Doğu Havza Levhası / Orta Blok | dalma (%100) | 166 | +2.2 | Orta Blok | [tasarım] Doğu Havza Levhası, Orta Blok altına dalıyor (2.2 cm/yıl). |

## 5. Amaçlanan tür ile Bird sınıfı

Sahibin `sinirlar_hikaye.json`'undaki tür ile yeni hızlardan hesaplanan Bird sınıfı, levha çifti başına; yalnız sahibin görüntüsünde çizili kesimler sayıldı ('görüntüde km'), görüntü dışındaki uzantı ayrı. 'uyum' = amaçlanan türe uyan sınıfların uzunluk payı (kıta çarpışmasında CCB ve kıyı kesimindeki SUB uyar). Hikâyenin kuralı: ayrılırsa **tablo esas alınır**, fark not edilir.

| levhalar | amaçlanan | Bird baskın | uyum | görüntüde km | dışarıda km | sınıf payları |
|---|---|---|---|---|---|---|
| Batı Okyanusu Levhası / Kutup Levhası | yanal | — (yer tutucu, çizilmedi) | — | 0 | 2054 | — |
| Batı Okyanusu Levhası / Güney Okyanusu Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 5670 | — |
| Kuzey Levhası / Kutup Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 6152 | — |
| Doğu Okyanusu Levhası / Güney Okyanusu Levhası | dalma | — (yer tutucu, çizilmedi) | — | 0 | 9079 | — |
| Kuzey Levhası / Batı Okyanusu Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 17188 | — |
| Kuzey Levhası / Doğu Okyanusu Levhası | dalma | dalma | %83 | 5707 | 500 | SUB %83, CRB %7, OTF %4, CTF %3, OSR %3 |
| Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma | dalma | %76 | 5768 | 1108 | SUB %76, OTF %24 |
| Kuzey Levhası / Güney Okyanusu Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 11815 | — |
| Kuzey Levhası / Ada Bloğu | ayrılma | okyanus sırtı | %45 | 2237 | 57 | OSR %40, OTF %33, SUB %20, CRB %5, CCB %3 |
| Doğu Dil Levhası / Uzun Yarımada Bloğu | ayrılma | okyanus sırtı | %68 | 3551 | 55 | OSR %68, OTF %22, SUB %9, CTF %1 |
| Doğu Okyanusu Levhası / Kutup Levhası | dalma | okyanusal yakınlaşma | %100 | 109 | 1547 | OCB %100 |
| Kuzey Levhası / Doğu Dil Levhası | kıta çarpışması | kıta çarpışması | %98 | 2664 | 0 | CCB %94, SUB %4, CTF %2 |
| Kuzey Levhası / Orta Blok | kıta çarpışması | kıta çarpışması | %100 | 3682 | 1509 | CCB %52, SUB %48 |
| Kuzey Levhası / Doğu Havza Levhası | yanal | dalma | %35 | 3104 | 649 | SUB %39, OTF %24, OSR %18, CTF %10, CRB %9 |
| Doğu Dil Levhası / Doğu Havza Levhası | yanal | dalma | %37 | 2990 | 0 | SUB %52, OTF %19, CTF %19, CRB %9, OSR %2 |
| Orta Blok / Uzun Yarımada Bloğu | yanal | okyanus dönüşüm fayı | %65 | 3344 | 0 | OTF %53, OSR %13, SUB %12, CTF %12, CRB %7, CCB %3 |
| Ada Bloğu / Doğu Havza Levhası | dalma | dalma | %64 | 2456 | 347 | SUB %64, OTF %36 |
| Orta Blok / Doğu Havza Levhası | ayrılma | kıta yarığı | %61 | 1277 | 166 | CRB %61, CTF %17, OTF %13, SUB %9 |
| Doğu Dil Levhası / Güney Okyanusu Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 0 | — |
| Orta Blok / Güney Okyanusu Levhası | ayrılma | — (yer tutucu, çizilmedi) | — | 0 | 709 | — |
| Doğu Dil Levhası / Orta Blok | ayrılma | okyanus sırtı | %100 | 169 | 440 | OSR %100 |

## 6. Dağlar ve yer şekilleri (kıta)

![kıta](gorsel/levha_haritasi.png)

En yüksek noktalar araziden ölçüldü (sınırın 300-450 km'si içinde ya da levhanın karasında).

| ad | yer (enlem, boylam) | yükseklik (m) | gerçek benzeri | kökeni |
|---|---|---|---|---|
| Mor Sıradağları | 40.6, 14.3 | 4870 | Kafkas ölçeğinde Himalaya benzeri | 3, 2'nin altına giriyor (50 MYÖ'den beri); arkasında ~1 km'lik Şerit Yaylası. Hikâyede en yüksek doruk 6,4 km, sırt çoğunlukla 4-5 km; arazide ölçülen yükseklik yanda (en yüksek nokta max_elev_m ile sınırlı). |
| Sarı Sıradağları | 13.2, -13.1 | 3208 | Zagros / Tayvan benzeri | 5, 4'ün altına giriyor (8 MYÖ'den beri); genç, dik, en yüksek güney orta kesim. |
| Doğu Yay Dağları | 9.9, 19.8 | 1893 | And benzeri yay | Doğu Okyanusu, Doğu Hendeği'nde 3'ün altına dalıyor. |
| Uzun Yarımada sırtı | 13.5, -4.0 | 1553 | Ölü Deniz fayı kıyısı | 7, 5'e bastırarak kuzeybatıya kayıyor; dar, dik sırt. |
| İç denizdeki ada (6) | 30.7, -10.0 | 2454 | Ege / Tiren benzeri | Yay ardı gerilmesi: parmak biçimli horst ve grabenler; Ada Hendeği güneyinde. |
| Köprü Kıstağı | 30.4, -28.1 | 400 | Panama benzeri | 3 MYÖ'de 1 ile 4 arasındaki boğazı kapattı; 80-400 m. |

Sahibin yer adları (HIKAYE.md, atlas enlem ve boylamı; ad yerleri, sıradağlarda yaklaşık orta nokta):

| ad | enlem | boylam | hikâyedeki karşılığı |
|---|---|---|---|
| ULU DAĞLAR | 45.6 | -38.8 | 1'in batı kenarında 1100 MYÖ çarpışma kuşağı |
| Ak Kalkan | 46.8 | -30.9 |  |
| MAVİ DAĞLAR | 45.3 | -11.8 | 1 ile 2'nin 430 MYÖ çarpışma dikişi |
| UZAK SIRA | 44.7 | 26.4 | eski dikişler boyunca yeniden yükselme |
| Boz Kalkan | 57.9 | 20.0 |  |
| Tuzak Çanağı | 42.5 | 14.2 | kıvrılmamış sert blok; bozkır |
| ÇANAK SIRALARI | 49.8 | 7.6 | Mor çarpışmasının uzak etkisi |
| KAYNAK SIRASI | 43.9 | -2.8 | 2 milyar yıllık dikiş; 30 MYÖ yeniden sıkışma, 12 MYÖ Kaynak eşiği |
| MOR SIRADAĞLARI | 35.3 | 15.9 | 3'ün 2'ye çarpması, 50 MYÖ'den beri |
| Kızıl Basamaklar | 19.8 | 7.5 |  |
| DOĞU YAY DAĞLARI | 16.6 | 21.2 | Doğu dalmasının volkan yayı, 60 MYÖ'den beri |
| Köz Yaylası | 16.4 | -35.0 |  |
| Köz Masifleri | 5.2 | -31.0 |  |
| SARI SIRADAĞLARI | 8.6 | -12.3 | 5'in 4'e çarpması, 8 MYÖ'den beri |
| Sarı Ön Havzası | 7.3 | -8.0 |  |
| Uzun Yarımada Sırtı | 8.3 | -0.7 |  |
| KÖPRÜ DAĞLARI | 24.4 | -39.8 | 1 ile 4 arası kara köprüsünün sıkışması, 130 ile 55 MYÖ |
| Köprü Kıstağı | 25.4 | -28.1 | 3 MYÖ kapanan boğaz (Panama benzeri) |
| Batı Körfezi | 22.7 | -32.8 | Kıstağın batısında okyanusa açık körfez |
| Ada Hendeği | 16.7 | -6.2 | doğu iç deniz tabanı 6'nın altına dalıyor, 25 MYÖ'den beri |
| Doğu Havzası | 31.1 | -4.5 | eski Mor Okyanusu kalıntısı, Doğu Havza Levhası |
| Doğu Hendeği | 26.9 | 33.5 | Doğu Okyanusu 3'ün altına dalıyor; güneyi tortuyla dolu |
| Güneydoğu Kanalı | 9.1 | 2.8 | 22 MYÖ'den beri açılan yarık |
| İÇ DENİZ | 29.3 | -5.1 |  |

## 7. Tarih (eskiden yeniye)

Ayrıntı ve tek tek olaylar `HIKAYE.md`'de.

1. **3400-2500 MYÖ**: Kalkanların doğuşu: Ak Kalkan (1'in kuzeyi), Boz Kalkan (2'nin doğusu), Kır Çekirdeği (2'nin batısı), Kızıl Kalkan (3'ün ortası).
2. **2100-1700 MYÖ**: Kaynak orojenleri: Kır Çekirdeği ile Boz Kalkan birleşir; 2'nin içi tek parça olur.
3. **1150-750 MYÖ**: İlk Birlik süper kıtası; 1'in batısında Ulu Dağlar. Parçalanınca 1 ile 2 arasında Ata Okyanusu açılır.
4. **750-520 MYÖ**: İki büyük buzullaşma; Ata Okyanusu kıyılarında kalın çökeller.
5. **520-400 MYÖ**: Mavi orojeni: Ata Okyanusu kapanır, 430 MYÖ'de 1 ile 2 çarpışır (Mavi Dağlar, Kaledonya benzeri).
6. **400-290 MYÖ**: Köz orojeni: Güney Kıtası çarpar, 4'ün temeli kıvrılır; Büyük Birlik. Doğuda Mor Okyanusu kaması açık kalır.
7. **290-200 MYÖ**: İnce Şerit Güney Kıtası'ndan kopup 210 MYÖ'de 2'nin güneyine yapışır; 252 MYÖ Kuzey Tuzakları.
8. **200-130 MYÖ**: Büyük Birlik parçalanır: Batı ve Güney okyanusları açılır; 3, 5 ve 7'yi taşıyan Doğu Parça kuzeye yola çıkar.
9. **130-85 MYÖ**: Makas açılması: 4 ve 6, 1'den ayrılıp ~29° saat yönünde döner; iç denizin batısı açılır, Köprü Dağları başlar.
10. **85-50 MYÖ**: Kuzeye koşu: Doğu Parça yılda ~6,5 cm ilerler; 66 MYÖ Kızıl Basamaklar; Doğu Okyanusu 3'ün altına dalmaya başlar.
11. **50-25 MYÖ**: Mor çarpışması: 3, 2'nin altına girer (Mor Sıradağları, Şerit Yaylası); Tuzak Çanağı kalkar; doğu iç deniz kuşatılır.
12. **25-2,6 MYÖ**: İç deniz evresi: Ada Hendeği, 6 güneye çekilir; 5 kopar ve 8 MYÖ'de 4'e çarpar (Sarı Sıradağları); 12 MYÖ Kaynak eşiği iç denizin nemini Tuzak Çanağı'ndan keser (bozkırın sebebi); 7 Kanal Fayı boyunca kayar; 6 MYÖ Doğu Hendeği'nin güneyi tortuyla dolar; 3 MYÖ Köprü Kıstağı kapanır.
13. **2,6-0 MYÖ**: Buzul çağları; bugün iki etkin çarpışma (3 ile 2, 5 ile 4), bir yanal fay, bir yay ardı gerilmesi, bir yarık.

## 8. Açık kararlar

- Uzak okyanus levhalarının (8-11) yeri ve Büyük Okyanus'un hızı tasarım; hikâyede yer tutucu.
- Kaçış Bloğu (2'nin güneydoğu köşesi, doğuya 1,2 cm/yıl) çok küçük olduğu için levha haritasında yok (hikâye kararı).
- Doğu Dil Levhası dönerek ilerliyor (doğu ucu ~2,4, batı ucu ~1,2 cm/yıl); modelde Euler vektörüne 0,3°/My dönme eklendi.

## 9. Dosyalar

- `../../girdi/tektonik/HIKAYE.md`: hikâyenin tamamı: dönemler, olaylar (sahibin)
- `gorsel/levha_dunya.png`: tüm gezegen, Equal Earth
- `gorsel/levha_kure.png`: iki küre görünümü
- `gorsel/levha_haritasi.png`: kıta ayrıntısı, zaman çizelgesi
- `sinirlar.geojson`: her sınır adımı bir LineString; özellikler: sinir, sol, sag, sinif, ust, yaklasma, yanal, km, goruntude
- `levha_kimlik.png`: kaynak çözünürlüğünde ızgara (4096×2048, satır 0 = 90°K), değer = levha kimliği
- `levhalar.json`: levha alanları, Euler kutupları, amaçlanan türle karşılaştırma
- `../../girdi/tektonik/`: sahibin girdileri (levha_kimlik_8k.png, levhalar_hikaye.json, sinirlar_hikaye.json), 16k kaydı, uzak okyanus levhaları
- `README.md`: kararların tarihçesi (geçersiz eski hikâye belge/gecmis/GUNLUK.md'de)
