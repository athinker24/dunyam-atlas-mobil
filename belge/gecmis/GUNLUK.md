# Günlük: proje geçmişi (arşiv)

Bu dosya ARŞİVDİR: güncel değildir, yalnız "neden böyle oldu" sorusu için okunur. Güncel durum kökteki `DURUM.md`'de,
kalıcı kurallar `CLAUDE.md`'de, her katmanın yöntemi kendi `README.md`'sinde. Bölümler 9 Aralık 2026'daki repo düzeninde
olduğu gibi taşındı (içlerindeki dosya yolları eski düzendedir: `dunya/` → `girdi/`, `motor/`, `uret.py` → `uretim/iklim/`,
katman klasörleri → `uretim/<katman>/`, `gorunum/` → `uretim/gorunum/` ve `uretim/kaya/`, `deney/` silindi).

## 1. DURUM.md (24 Eylül - 8 Aralık 2026)


Son güncelleme: 8 Aralık 2026 (`col-kusagi` main'e birleşti; çözünürlük 0,25°'de kaldı); aşağıdaki eski bölümlerin bir kısmı 24 Kasım'dan. Bu dosya "şu an
neredeyiz" sorusunun cevabıdır; kalıcı bilgi `CLAUDE.md`'de, gece bakımının
ayrıntısı `GECE.md`'de. Oturumu bitirirken bu dosyayı güncelle.

### Kaya tutarlılık turu (8 Aralık, `kaya-tutarlilik` dalı; sahibi: "hepsini yap")

- **Volkan yayı:** `tektonik/uygulama.py` köprü kuralı (kısa OTF kesimleri dalma sınırında yay verir, `KOPRU_KM` 350); Doğu
  Hendeği yayı 25-31°K'de artık kesintisiz. Kaya haritasında karadaki etkin kuşak andezit ve tüf (önce %26'sı).
- **Kristalin %33,0 → %28,1:** platform örtüsü kuralı (kristalin alan illerinin alçak düzlüklerinde kumtaşı ve şeyl). Volkanik
  %2,1 → %3,7 (Dünya 3,7).
- **Toprak kayayı okuyor:** rendzik Leptosol (18), Vertisol (16), Arenosol (17), tuzda Solonchak, ofiyolitte Leptosol. Calcisol
  %22,7 → %13,9, Arenosol %7,7, Solonchak %1,0, Vertisol %0,4, rendzik %1,4. Bitkide ofiyolitte serpantin çalılığı (17, %0,1).
  Tarım ve hayvan yeniden üretildi: tarım ortalaması 38,4 → 37,7 (yağmurla 36,9 → 36,2).
- **Hikâye:** Derin Göl Yarığı varsayımla (en derin gölün üstünden KD-GB); Kaçış Bloğu, Kaynak dikişi çelişkisi ve Mavi
  kireçtaşı `gorunum/ARASTIRMA.md`'de not, sahibin kararı bekleniyor.
- **Gerçek Dünya Kaya:** `gercek-kaya` dalında kaldı (Dünyam payları güncellendi). Main'e alınmadı: `gercek/veri` 372 MB ve Gerçek
  Dünya atlası bugüne kadar hep ayrı dallarda (`gercek-*` zinciri) tutuldu; main'e almak sahibinin açık kararı ister.

### 0,176° deneme koşusu (8 Aralık, sahibi: "daha ince bir şekilde yapmak mümkün mü", "0,176 ile bir deneyelim sadece", sonra "0,25 kalsın"; veri yazılmadı)

Tuval 4096×2048 (0,088°/piksel); "0,25" koşu 3 piksel (0,264°), bu deneme 2 piksel (0,1758°, 2048×1024). `col-kusagi` ayarıyla
(muson 0,4, fırtına kapalı) yalnız iklim motoru: 23,3 dk (0,25°'de uret.py toplam 11,5 dk); bütün python süreçlerinin RSS toplamı
tepede 15,3 GB (çatallanan işçiler belleği paylaştığı için gerçek kullanım bundan az; 15 GB'lık makinede taşmadı; GitHub
koşucusu 7 GB, orada denenmedi). 0,25° ile kara aynı sınıf %88,2 (alan ağırlıklı, en yakın komşu). Fark küçük: kara 735 → 725 mm,
36-50°K kış 267 → 245, ≥50°K kış 195 → 187 (ince arazide engellenme daha sert, CLAUDE.md §7.2), kuşakta çöl %45 → %46,
poligonda BS %15 → %18, en yağışlı hücre 4.895 → 5.064 mm. Ayarlar 0,25°'de seçildi; 0,176°'ye geçilirse gerçek Dünya'da o
çözünürlükte yeniden sınanmalı. Görsel: karalama alanında `ince_kiyas.png`.

### 12-30°K kuşağı çöl olsun (7 Aralık, `col-kusagi` dalı, 8 Aralık main'e birleşti (sahibi: "0,25 kalsın, col-kusagi'yi maine al"); sahibi işaretli ekran görüntüsüyle: "çizgilerin arası bozkır değil de çöl olsaydı çok iyi olurdu", sonra "işe yarayanlar çok değiştiriyor… 1 veya 2 olabilir")

Son karar (sahibi: "A deneyelim"): muson 0,4 + kış fırtınası kapalı (`storm_c` 60 → 0). Tam üretim (atlas sürüm 0f8529e1d0,
12/12; test 36/36). Main'e (iki jir, muson 0,8, fırtına açık) göre 0,25°: kuşakta çöl %16 → %45, bozkır %57 → %37; karada
bozkır %23,4 → %18,2, çöl %5,7 → %15,7; kara yağışı 778 → 735 mm; 36-50°K kış 173 → 267 mm, yaz 359 → 253; ≥50°K kış 168 → 195;
Cs 6,0 → 4,9, Cw 15,1 → 11,7. Bozkır poligonunda bozkır biyomu %23 → %44, bozkır sürüleri %20 → %37. Buzul çağı kara buzu
%5,5 → %8,8 (kaba doruk 1,50 → 2,70 milyon km²), bugünkü buz %1,5 → %1,7. Nehir kolu 1.852 → 1.954, göl 53 → 55. Tarım
ortalaması 42,1 → 38,2.

Ara adım (yalnız muson 0,4): seçenek 1, muson 0,8 → 0,4 (iç deniz ılık kaldı). Tam üretim (atlas sürüm d56bae502b, 12/12; buzul çağı, kıta buzu,
izler, su, bitki, toprak, tarım, hayvan; test 36/36). Main'e (iki jir, muson 0,8) göre 0,25°:
- Kuşakta çöl %16 → %28, bozkır %57 → %52; kuşak yağışı 495 → 412 mm.
- Yaz yağışı azaldı, kış yağışı arttı: 36-50°K kış 173 → 238 mm, yaz 359 → 247; ≥50°K kış 168 → 181. Kara 778 → 723 mm.
- A/B/C/D/E 9,5/29,1/22,0/28,5/10,9 → 9,5/33,5/19,7/28,1/9,2; BW 5,7 → 9,4; Cw 15,1 → 11,8, Cf 1,0 → 2,1.
- Bozkır poligonu: bozkır biyomu %23 → %45, bozkır sürüleri %20 → %38, BS %11 → %18.
- Buzul çağı kara buzu %5,5 → %7,1 (kaba doruk 1,50 → 2,15 milyon km²); nehir kolu 1.852 → 1.768, göl 53 → 56. Tarım
  ortalaması 42,1 → 40,5.
Önizleme: https://col-kusagi-dunyam-atlas-mobil.qarb0natalha2434.workers.dev

**Bozkırın yayılması (sahibi: "hiç istemediğim yerler bozkır oldu… genel olarak").** Sabahki main'e (k 16, muson 1,3, fırtına
kapalı) göre karanın %9,8'i çölden, %7,8'i nemli iklimden bozkıra geçti; kuşak sabah %42 çöldü. Atıf (1°, bugünkü ayardan tek
tek geri alınarak; kuşakta çöl / karada bozkır): şimdi %21 / %23; `storm_c` 0 %48 / %14; `eddy_baro_k` 16 %45 / %11; `rh_ocean`
0,80 %24 / %23; `convective_c` 0,42 %27 / %25; `land_recycle` 0,25 %28 / %27; `c_eddy` 2 %17 / %17. Kış fırtınası subtropiğe kış
yağmuru ekliyor; Köppen kuraklık eşiği kış yağmurunda düşük olduğu için çöl bozkır sayılıyor. Fırtına kapalıyken kuzeyin kışı
azalmıyor (≥50°K 209 → 222 mm, 36-50°K 333 → 371). Gerçek Dünya 1° (muson 0,4): fırtına kapalı Köppen 0,611 → 0,609, r 0,55 → 0,53,
subtropik bozkır %25 → %16 (gözlem %16,5), çöl %53 → %61 (gözlem %39), kıta içi kış oranı 1,2/2,3/2,4 → 1,5/2,9/3,5.
0,5° seçenekler: A muson 0,4 + fırtına kapalı: kuşakta çöl %48 / bozkır %35, karada bozkır %16 (col-kusagi %25), Cs 5,4;
B A + kış girdabı 16: çöl %49 / bozkır %25, karada bozkır %11 ama kuzey değişir (Cs 11,6, Cw 8; gerçek Dünya'da r 0,47, kıta içi
kış oranı 4-5). Görsel: karalama alanında `firtina_secenek.png`, `bozkir_genel.png`.

Teşhis ve elenen seçenekler:

Teşhis (0,5°, iki jirli main): kuşakta kara %13 çöl, %62 bozkır; yıllık ortalama ~17 °C (Sahra kuşağı 22-25), yağış ~400 mm.
Bozkır hücrelerinin yarısı için yağış %32 azalmalı ya da hava 10 °C ısınmalı. Terimler (1°, kapatınca kuşak yağışı / çöl payı):
yakınsama 482 → 331 mm / %14 → %36; muson %35; kış girdabı %42; fırtına %34; iç deniz ısınması (akıntı dosyası, yazın +10 °C)
kaldırılınca 351 mm / %31. Isıtmak yaramıyor (14 °C: yağış artıyor, çöl %13). Gerçek Dünya'da model Sahra kuşağının çölünü doğru
veriyor (20-30°: %54 / %54); fazla bozkır oradaki tropik eksikliğinden.
Reddedilen: yakınsama yağışına sütun nemi kapısı (Bretherton 2004): gerçek Dünya'yı her eşikte bozdu (Köppen 0,599 → 0,50-0,57),
çünkü bütün karayı kurutuyor; motor değişikliği geri alındı.
Seçenekler (0,5°, kuşakta çöl / bozkır; gerçek Dünya Köppen ana):
1. muson 0,8 → 0,4: %23 / %58; Dünya 0,599 → 0,611 (kıta içi kış oranı 1,2-2,4, fazla). Kuzeyde Dw azalır, Dfb 7,9 → 11,4.
2. 1 + iç deniz ısınması yarıya: %27 / %60.
3. muson 0 + iç deniz yarıya: %46 / %42; Dünya 0,586. Kuzeyin yazı kurur: Cs 6 → 13, Ds yayılır, Cw 14 → 6.
4. muson 0 + iç deniz ılık değil: %56 / %36; ada kısmen çöl olur.
Görsel: oturum karalama alanında `col_secenek.png`.

### Ertelenen kararlar (7 Aralık, sahibi: "bu ertelenmiş kararlara bakalım", sonra "akıntıları düzeltelim sadece, diğerleri ok")

Karar: akıntılar iki jire geçti (`akinti-iki-jir` dalı, sahibi: "maine al", main'e birleşti); tropik kuşak ve bozkır olduğu gibi kalıyor.

Tam üretim (atlas sürüm df1744a308, 12/12; buzul çağı iklimi, kıta buzu, izler, su, bitki, toprak, tarım, hayvan; test 36/36).
Üç jire göre (0,25°): kara yağışı 761 → 778 mm; A/B/C/D/E 9,6/29,8/21,2/27,6/11,8 → 9,5/29,1/22,0/28,5/10,9; Cs 5,7 → 6,0,
Cf 0,7 → 1,0. Buzul çağı kara buzu %6,4 → %5,5 (kaba doruk 1,76 → 1,50 milyon km²), fiyort 32 → 17. Nehir kolu 1.799 → 1.852,
göl 52 → 53. Tarım ortalama puanı 41,3 → 42,1. Bozkır poligonu değişmedi (bozkır biyomu %23, sürüler %20).
Önizleme: https://akinti-iki-jir-dunyam-atlas-mobil.qarb0natalha2434.workers.dev

**Akıntılar 24 saatlik güne göre değildi.** Model okyanus üstünde rüzgârı 27°K ve 62°K'de döndürüyor (1°, yıllık zonal ortalama);
`dunyam.currents.json` 15 saatlik günün 17/37/57°K kuşaklarına göre üç jirliydi. İki jirli düzen artık `dunyam.currents.json`'da
(aynı kıyı yolları; 13-45°K doğu kıyısı +4, batı kıyısı −5; 45-62°K doğu kıyısı −3, batı kıyısı +3,5; ekvator dili ve iç deniz
aynı). 0,5°: sınıfı değişen kara %5,8; Cs 5,8 → 6,2, Dfb 7,0 → 7,9, E 11,9 → 11,0; batı kıyısı 45-62°K Temmuz 7,3 → 9,8 °C,
yağış 676 → 861 mm, Ocak −9,9 → −9,3 (deniz kışın donma noktasında, anomali işlemiyor). Sahibin batı kıyısı Akdeniz'i (−5 °C)
korunuyor.

**Tropik kuşak dar (A).** Gerçek Dünya'da (1°, WorldClim tavg) model karada 0-40° enlemde 3-6 °C soğuk, 60°K üstünde kışın
4-10 °C sıcak: ekvatordan kutba taşınım fazla. Gözlenen A'nın %29'u modelde B, %18'i C; 10-20° enleminde en soğuk ay 15,4 °C
(gözlem 20,4; A için ≥ 18). `transport_c` 3,81 → 2,5 (mevsimsel de 2,5) gerçek Dünya'da Köppen ana 0,599 → 0,623, A %13 → %17
(gözlem %23) ama E %12 → %14 (gözlem %4,5): kara geneli −2,6 °C soğukluk kalıyor. Dünyam'da aynı ayar: A 9,0 → 13,1, Aw
6,9 → 10,3, C 20,9 → 16,8, sınıfı değişen %32. Dünyam'ın 13 °C'si 30 Kasım'da savanı azaltmak için seçilmişti
(`_savan_bozkir_k5`); tropiği genişletmek o kararın tersi.

**Bozkır (8 Aralık KAPANDI, sahibi bitki katmanının ekran görüntüsüyle: "çanağın yeteri kadarı şu an bozkır bitki örtüsünde gösteriyor zaten").** Muson 0,4 ve fırtına kapalıyla poligonda bozkır biyomu %44, bozkır sürüleri %37. Hikâye dönemi bitki örtüsü katmanına gerek kalmadı. Önceki durum: poligonda bozkır biyomu %23, bozkır sürüleri %20 (rüzgâr ayarından sonra). "Bozkır kültürü ağırlıklı" ölçütüne
uzak. Konuşulan yollar: hikâye dönemi bitki örtüsü (yakma, otlatma; iklim değil kültür katmanı) ya da gezegen çapında bir kural.

### Rüzgâr ve nem bütçesi gerçek Dünya'ya göre (7 Aralık, `deney-ruzgar` dalı; sahibi: "bunu maine geçir", main'e birleşti; `yagis-ince`, `kita-buzu`, `olcek-sabit` de içinde)

Sahibi: "yapalım, deney dalında", "kalan sorunları da düzeltmeye çalışalım", "yap hadi". İki tur, gerçek Dünya düzeneğinde
(1°, 54 koşu): `c_eddy` 2 → 1,25, `cloud_fall_tau_s` 0, `convective_c` 1,0, `land_recycle` 0,6, `rh_ocean` 0,85, `storm_c` 60
(`storm_contrast_sigma_k` 10), `monsoon_k_hpa_per_k` 0,8, `eddy_baro_k` 16 → 6. Gerçek Dünya: Köppen ana 0,585 → 0,599, yağışın
yeri r 0,36 → 0,55, mevsimsellik 0,074 → 0,104 (gözlem 0,159); 0,25°'de en çok 4.546 mm (gözlem 7.202; main ayarı 39.948).
Gerekçe ve elenenler `dunyam.json` → `_ruzgar_ayari`.

Tam üretim (atlas sürüm c4c8d17da5, 12/12; buzul çağı iklimi, kıta buzu, izler, su zinciri, bitki, toprak, tarım, hayvan;
uygulama testi 36/36). Main'e göre (0,25°, alan ağırlıklı kara):

- Uç yağış gitti: 5.000 mm üstü %1,75 → %0,01, en çok 22.563 → 5.370 mm. Kara 880 → 761 mm.
- **Kış yağışı main'den az:** ≥50°K Kasım-Mart 210 → 160 mm, 36-50°K 298 → 162. Main'in kışının bir kısmı tau 2000'in
  sırt lekeleriydi, ama kıta içi de kurudu. Aynı ayar gerçek Dünya'da kıta içi kış yağışını gözleme yakın veriyor
  (kıyıdan 700-1200 km 0,83); fark Dünyam'ın coğrafyasından. Sahibinin "kış yağışı öncelikli" isteğine ters yönde.
- Çöl küçüldü, bozkır büyüdü: BW 14,8 → 5,9, BS 16,7 → 23,8. Bozkır poligonunda bozkır biyomu %13 → %23, bozkır
  sürüleri %12 → %20; Çanak 701 → 524 mm (kış 99 → 50).
- Buzul çağı kuzeyi de kurudu (40-50°K kış 143 → 93 mm). Kıta buzu (`kita-buzu` dalındaki onaylı örtüyle, main'de
  yalnız dağ buzulu var): buzul doruğunda kara buzu %11,4 → %6,4 (main'in dağ buzulu %6,0), 50°K kuzeyi ~%35 → ~%20,
  ≥300 km² buzul dili 1.037 → 697, fiyort 51 → 32, moren gölü adayı 161 → 115; bugünkü dağ buzu %3,0 → %1,5.
  Kaba modelde doruk 3,47 → 1,76 milyon km². (İlk raporda "5,32 → 1,76" yazıldı: yanlış koşuyla, k 16 engelsiz
  `_kita_kontrol_k16`, karşılaştırılmıştı; onaylı örtü `_kita_kontrol_ek16`.)
- Su: göl `kita-buzu`/`yagis-ince`'de 81, main'de 63, şimdi 52; nehir kolu 2.585 / 2.544 → 1.799 (akış azaldı: kara
  yağışı 880 → 761 mm, akış/yağış 0,34).
- Tarım ortalama puanı 38,9 → 41,3 (yağmurla 37,4 → 40,2); en uygun ekin buğday %43,8, mısır %14,1, çeltik %12,5.

Önizleme: https://deney-ruzgar-dunyam-atlas-mobil.qarb0natalha2434.workers.dev

### Bulut düşme süresi kapalı, k 16 (7 Aralık, `bulut-kapali` dalı; DENEME, main'e birleşmedi)

Sahibi: "yağış oranları abartı değil mi… 5204 mm", "kaynağını bulalım", "üret… fırtına ayarları". Teşhis: uç yağışı
`cloud_fall_tau_s` 2000 üretiyor (güçlü rüzgârda hücreyi geçen bulut suyunun ~yarısı o hücrede yağıyordu); gerçek Dünya'da
da aynı (0,5°: 5.000 mm üstü kara %1,03, gözlem %0,01; kapalıyken %0,08) ve kapanınca Dünya uyumu her ölçütte iyileşiyor
(1°: Köppen ana 0,542 → 0,585 k 16 / 0,560 k 8). Bu dalda ayar 0, `eddy_baro_k` 16. 0,25°'de 5.000 mm üstü hâlâ %1,0-1,2
(Dünya %0,07): ikinci, çözünürlüğe bağlı bir etken var, ölçülmedi. Buzul izleri eski iklimden. Ayrıntı `dunyam.json` →
`_bulut_dusme_kapali`. Önceki commit'ler `[skip ci]` taşıdığı için Cloudflare önizlemeyi derlememişti.

**Mor güney eteği kuşağı (7 Aralık, sahibi: "e aynı hâlâ"):** tau kapalıyken de 34,8-43,3°K'de 338 hücrelik (0,5°) bir kuşak
yılda ortalama 4.736 mm alıyor; yaz musonu (Mayıs-Ağustos ayda 650-780 mm). Tek terim kapatmak gidermiyor (0,5°, kuşak ortalaması):
engel 4.043, derin konveksiyon 4.886, yakınsama 4.767, muson 3.222, kış girdabı 3.630 mm. Kök neden yüzey rüzgârının fazla
güçlü olması: kuşakta Temmuz ortalaması 13,2 m/s; motor gerçek Dünya'da da karada Temmuz 90. yüzdelik 17,5 m/s, ABD ortası
12 m/s, Batı Avrupa 8,8 m/s veriyor. Rüzgârı orta enlemlerde ikiye katlayan `c_eddy` 2 → 1: kuşak 1.931 mm, Dünyam kara
914 → 504 mm; gerçek Dünya'da yağışın yeri r 0,36 → 0,48 (iyileşir) ama kara yağışı 622 → 398 mm (gözlem 751), Köppen
0,585 → 0,483. Kara sürtünmesi `drag_land_h` 4,5 → 2: kuşak 3.389 mm, Dünya Köppen 0,533. Rüzgârı düşürmek her yeri
kurutuyor; nem bütçesi güçlü rüzgâra göre ayarlı. Gerçek çözüm rüzgâr hızı ve nem bütçesinin birlikte, gerçek Dünya'da
yeniden ayarlanması (ayrı iş, sahibinin kararında).

### İnce yağış (7 Aralık, `yagis-ince` dalı; `kita-buzu` ve `olcek-sabit` de içinde)

Sahibi: "yağmur haritası çok detaysız". Motorun yağışı ~0,26°'lik hücrede; `doku._yagis_carpan` hücre içinde yeniden
dağıtır (rüzgâr yönüne göre yamaç etkisi, CHELSA, Karger vd. 2017; yükseklik etkisi %6/100 m, PRISM türü; hücre
ortalaması korunur). Uygulama Yağış katmanında `yagis_01..12.png` / `yagis_yil.png` (yarım çözünürlük, 13 dosya 3,1 MB)
bağlar; balon noktanın ince değerini gösterir. Köppen ve kar dokuları ince yağışla: doku piksellerinin %3,4'ünün sınıfı
değişti, hiçbir sınıfın payı 0,2 puandan fazla değişmedi. Kart (klimagram) ve yaşam katmanları (bitki, toprak, tarım,
hayvan) hâlâ hücre yağışından. %6/100 m bu oturumda kaynaktan doğrulanmadı (`YAGIS_YUKSEKLIK`). Test geçti.

### Kıta buzu (7 Aralık, `kita-buzu` dalı)

Sahibi: "önerini yap". Buzul izleri (göller, morenler, fiyortlar, kazıma) artık buzul doruğundaki kıta buzu örtüsünden
(`buzul/kita_doruk.npz`, `kita_buzu.py`; ayrıntı BUZUL.md → "Kıta buzu"): buzul çağında kara buzu %6,0 → %11,4, bugün %3,0
(dağ buzulu, bugünkü iklimle tutarlı). Modelin bugüne kalan %8,3'lük kalıcı örtüsü seçilmedi (izostazi yok, iklim sabit).
Su zinciri, bitki, toprak, tarım ve hayvan yeniden üretildi: göl 63 → 81 (buzul kökenli 52 → 71, buzul gölü alanı 16,6 →
23,4 bin km²), ince ağ 2.544 → 2.585 kol; bitki ve toprak payları 0,2 puandan az değişti. Test geçti. Main'e birleşmedi.

### Sabit renk ölçekleri (6 Aralık, `olcek-sabit` dalı)

Sahibi: "parametrelerin tamamını gerçek dünyaya göre sabitle… ikisine bakınca aynı şeyi anlatsın". Dünyam'ın sıcaklık,
yağış, gündüz/gece ve dolaşım zemini yüzdelik (eşit alanlı) rampadan Gerçek Dünya uygulamasının sabit ölçeklerine geçti
(`app.js` `OLCEK`); sonra sahibi: "bizim dünyaya daha uygun bir aralığa getirelim": sıcaklık ayda −30…30, yılda −20…30 °C;
yağış karekök, ayda 0-300, yılda 0-3000 mm (Dünyam karasının %1-99'u ve %95'i bu aralıkta; Gerçek Dünya da aynı aralığa çekildi); deniz suyu −2…32 °C;
rüzgâr 0-20,8 m/s, etiketler bofor sınırlarında; aylık kar örtülü/örtüsüz (kalınlık kartta). Bantlı seçenekte sınırlar
atlaslardaki gibi (yağış ayda 10/25/50/100/200 mm, sıcaklık 10 °C).
Araştırma: Kovesi 2015, Crameri vd. 2020, USGS ve IRI yağış haritaları. Test geçti.

### Kış girdabı k 16 (6 Aralık, `kis-girdabi` dalı; sahibi önizlemede baktı, "maine gidecek kadar iyi", main'e birleşti)

Sahibi: "kış yağışı öncelikli", "K 16 o zaman". Motora üç anahtar (`eddy_baro_k`, `eddy_baro_mevsim`,
`eddy_engel_m` / `eddy_engel_serbest_m`; varsayılan kapalı, bit bit eski), Dünyam'da k 16 engelli ve mevsimli.
Gerekçe ve gerçek Dünya sınaması `dunyam.json` → `_kis_girdabi`, CLAUDE.md §2.2 ve §8; deneylerin tamamı
`gorunum-arastirma` dalında (`gorunum/ARASTIRMA.md`, `dogrulama/`).

Yeniden üretilenler: atlas (sürüm a2b8b81bdd, 12/12), buzul izleri, su zinciri (akım → uret_su → rejim → delta →
ince ağ), bitki, toprak, tarım, hayvan. Uygulama testi geçti (göl denetimi düzeltildi: harita katman geçişinden
sonra bir kez kayıyordu, test artık görünüm durunca dokunuyor). Ölçülenler (0,25°, alan ağırlıklı kara):

- Kara yağışı 760 → 880 mm; ≥50°K Kasım-Mart 120 → 210 mm. Sınıfı değişen %25,9.
- Ana grup A/B/C/D/E 8,2/38,6/18,1/23,6/11,5 → 8,1/31,4/18,9/29,6/12,0. BSk 16,8 → 8,6, Dwb 11,7 → 6,2,
  Dfb 0,4 → 7,2, Dfc 1,7 → 5,9.
- Buzul izleri: buzul çağında kara buzu %3,9 → %6,0, bugün %1,0 → %3,0; buzul gölü 110 → 133, fiyort 20 → 25.
- Su: 46 → 63 göl, ince ağ 2.120 → 2.544 kol. Kuzeydeki dağ arası havzaların tuz gölleri (56-60°K, 20-30°D)
  taşma eşiğine dolup tatlı göl oldu: 57.635 km² (1.317 m, 614 m derin), 41.444, 32.781 km².
- Bitki: bozkır %19,8 → %12,0, serin karışık orman 9,2 → 12,0, tayga 9,2 → 13,1. Bozkır poligonunda
  (`deney/bozkir_hedef.json`, ince ızgara, `bitki.json` → `kesit`) bozkır biyomu %42,9 → %13,4 (1,68 milyon →
  525 bin km²), serin karışık orman %23,7 → %41,1, tayga %17,0 → %36,3. (İlk ölçüm %36 → %24 yanlış ızgara
  sınırıyla yapılmıştı.)
- Toprak: Kastanozem 9,4 → 3,6, Fluvisol 13,4 → 18,3, Podzol 7,2 → 8,9.

Açık: bozkırı artırma yolları (sahibi: "sonra bakarız"; bölgeye özel kural yok). Konuşulan yol: "hikâye dönemi bitki
örtüsü" diye ikinci bir okuma; sürü halkları komşu ormanı yakıp otlatarak açar (Prairie Peninsula, Macar Ovası, Tunç Çağı
fundalıkları). Kural gezegen çapında: bozkıra yakınlık, düz arazi, kurak yıl, ormanın kuruluğu. Doğal bitki katmanı aynı kalır.
Sahibinin işaretlediği güney Çanak şeridi (~950 bin km², 38,7-50,6°K, -5,6..25,9°D; şimdi %45 bozkır, nem oranı medyanı
0,84) tamamen açılırsa Pontus-Hazar bozkırı (~994 bin km²) boyunda.

### Çalışma biçimi (26 Eylül'den beri)

Sahibi bu proje için artık bilgisayar kullanmayacak: iş **yalnız GitHub ve
mobil Claude Code** (bulut oturumu) üzerinden yürür. Sonuçları:

- **Tek kaynak bu repo.** `motor/` ve `dunya/` artık kopya değil, asıl
  hâldir. Asıl proje ("Proje 3") 26 Eylül itibarıyla bu repoyla aynı ve
  arşiv olarak kalır; `_senkron_kontrol.py` yalnız bir gün oraya dönülürse
  işe yarar.
- **Dünya doğrulaması artık koşulamaz.** `test_climate.py` ve Dünya
  referans verisi (`rasterio` ister) masaüstünde. Motor değişikliği burada
  yalnız iç tutarlılık kontrolleri (12 madde) ve uygulama testiyle
  sınanır. Motorun fiziğine dokunan bir değişiklikte bunu sahibine söyle.
- **Arazi değişikliği şu an bilgisayar ister.** `.glb`'den gezegen tuvalini
  üreten `_mk_heightmap.py` ve akıntıları kıyıdan türeten `_akinti_kur.py`
  yalnız masaüstünde. Sahibi yeni arazi verirse önce bu ikisinin repoya
  taşınması gerekir (kanal ve üç kıyı girintisi `_heightmap_kaynak`'ta
  yazılı; taşınan sürüm onları korumalı). Kabartma görseli zaten repoda
  (`kabartma_kaydet.py`).
- `baslat.bat` ve `tunel.bat` yalnız Windows içindir; yayın Cloudflare'den.

### Sıradaki iş: eksikleri repoya taşımak (27 Eylül planı)

Bu dosyalar yalnız bilgisayarda; bulut oturumu onlara ulaşamaz. Bir kez
bilgisayardan (GitHub web arayüzünden yükleyerek ya da masaüstü Claude
Code'la) bir dala konmaları gerekir, sonrası bulutta yürür:

1. `_mk_heightmap.py` ve `worldinfo/` içindeki en yeni arazi kaynağı
   (`.glb` ya da 16 bit PNG). Repoya alınırken kanal ve üç kıyı girintisi
   (`_heightmap_kaynak`) korunmalı; bulut oturumu bunu yeniden üretip
   bugünkü `dunya/dunyam_heightmap.png` ile karşılaştırarak doğrular.
2. `_akinti_kur.py` (yalnız kıyı değişirse gerekir).
3. İsteğe bağlı: `test_climate.py` ve Dünya referans verisi. Referans
   `rasterio` istiyor ve büyük; repoya girip girmeyeceği boyutuna bakılarak
   karar verilir.

### Şu an yayında olan

- `main`: `yalniz-repo` ve `tektonik` dalları birleşti (26 Eylül). Uygulama
  dosyaları 60a4674'ten beri aynı; telefonda değişen yok. Veri sürümü
  `f773654851` (üretim 26 Eylül 05:57 UTC). İklim sayıları 25 Eylül'den beri
  aynı (`dunyam.json` → `_guncel_durum`).
- Son eklenenler, telefonda görüldü:
  - Günlük sıcaklık: gündüz/gece, ayın tipik tepesi/dibi, 30 yılda bir rekor
    (Sıcaklık sekmesinde Ortalama/Gündüz/Gece/Tepe/Dip; kartta bant ve satır).
  - Deniz dokusu: sığ/derin tonu, eşderinlik çizgileri, kıyı köpüğü. Yalnız
    görünüş; "derinlik" kıyıya uzaklıktır, batimetri değil. Ayarlarda
    "Deniz dokusu" anahtarı.
  - Deniz kartı: her sekmede denize dokununca su sıcaklığı, aylık rüzgâr ve
    Beaufort şeridi, buz ayları, tropikal fırtına koşulu (yalnız eşik),
    yakındaki akıntı, yağış, en yakın kara.
- Açık kalan karar yok. Doğu kıyı savanı bilerek bırakıldı (`_dogu_kiyi_savan`).

### Tektonik hikâye (26 Eylül, `main`'de)

Arazideki dağ, plato ve havzalardan geriye dönük kurulan levha hikâyesi.
Başka bir oturum ya da yapay zekâ için giriş noktası **`tektonik/OZET.md`**
(makine için `tektonik/ozet.json`); ikisi `tektonik/ozet.py` ile modelden
üretilir, elle düzenlenmez. Bölge bölge kararların gerekçesi `TEKTONIK.md`.
Model `tektonik/levhalar.py` (13 kapalı levha, Bird 2003 sınır sınıfları),
haritalar `tektonik/harita.py` (Equal Earth ve küreler). Okyanus içindeki
sırt, hendek ve üçlü kavşaklar **tasarımdır**, araziden ölçülmedi.

Açık karar yok: kaçış bloğunun ve 9'daki Baykal tipi yarığın ayrıntısını
sahibi Claude'a bıraktı ("sen belirlersin"), ikisi kesin. Buzul geçmişi `BUZUL.md`'de.

### Buzul geçmişi (27 Eylül, `buzul` dalında)

Giriş noktası **`BUZUL.md`**. Karar: buzul çağı −6 °C, eğiklik 22°,
deniz −120 m; ovalarda kıta buz örtüsü yok (kurak, kar çizgisi yüksek).
Sonuç dağ buzulu: doruğunda karanın %6.7'si buz, bugün %2.2. İzler: 172
moren seti gölü adayı (26 büyük, çoğu Duvar'da), 12 fiyort (kuzey kıyısı),
~3.000 sirk. Göller ve nehirler `SU.md`'de.

### Göller ve nehirler (27 Eylül, yayında)

Giriş noktası **`SU.md`**. Karar: fırça izleri yumuşatıldı, eşik aşınması
200 m, 300 km² altı göl yok. Göller karanın %1.68'i (95 göl). Sahibin
isteğiyle (kurgu) plato kolu boğazla iç denize, boğaz ağzında 10.066 km²
tatlı göl, kuzey kolunun ucunda 4.050 km² tuz gölü. Uygulamada su katmanı
(27 Eylül): ana kollar / bütün kollar, dokununca göl ve
nehir bilgisi. Deltalar (160 delta, uygulamada çatallı ağızlar). Su deniz renkleriyle çizilir. Nehir çizgisi bütün ağa ortak kaydırma alanıyla kıvrılır, düz arazide (plato) 200-900 km'lik büyük kıvrım (sahibi: "çok düz"). Paralel dere tarakları birleştirildi (~35 km, sahibi: "olabildiğince az"). Adalarda ayrı eşik (3 m³/s, ≥ 60 km): takımadada 175 kol (sahibi: "adalarda su yok"). Aylık akış rejimi 2 Ekim'de eklendi (`su/rejim.py`, SU.md). Sıradaki: göl/nehir adları (sahibi verirse).

### Ansiklopedi yönü (27 Eylül, sahibi)

Uygulama bir ansiklopediye büyüyecek: iklim, dağlar, nehirler, toprak,
bitki örtüsü, ileride hayvanlar ve canlılar. Karar: özellikler şimdilik
mevcut sekmelere yerleştirilir, hepsi bitince gruplar hâlinde yeni iskelet
kurulur. Merak Planet Advisor'dan eksikler sırası: **bitki örtüsü (yapıldı,
`BITKI.md`) → toprak (yapıldı, `TOPRAK.md`) → yaşanabilirlik (1 Ekim'de dokuz etkenli puana baştan yazıldı, 2 Ekim'de hastalık ve taşkın eklendi, `YASAM.md`) → tarım (yapıldı, `TARIM.md`)**;
toplumlar/zincir en sona, "olası okuma, tahmin değil" etiketiyle. Sahibi
yaşanabilirliği insana özgü değil, genel koşullar olarak istedi (28 Eylül);
ilk sürüm yalnız net birincil üretimdi ve her yer "çok elverişli" çıktı, o yüzden
dokuz etkenli puana yazıldı (`YASAM.md`). Tarımsal verimlilik ("yalnız toprak türü
belirlemez") 1 Ekim'de ayrı katman oldu (`TARIM.md`). Toprak, yaşanabilirlik ve tarım
veri.yml ile üretilmez, elle koşulur. Sahibinin sırası (2 Ekim): hastalık ve taşkın (yapıldı) →
nehir akış rejimi (yapıldı) → arayüzün gruplanması (yapıldı: A düzeni, dört bölüm ve
çipler, keskin köşeler) → hayvanlar (yapıldı: topluluklar ve tür zenginliği, `HAYVAN.md`). Dördü üst üste dallarda,
en üstteki `hayvanlar` hepsini taşır; birleştirilmedi. Ansiklopedide kalan: toplumlar/zincir
("olası okuma, tahmin değil" etiketiyle; Toplum bölümü şimdilik pasif).

### Tektonik katman (27 Eylül)

Arazi sekmesinde "Yükseklik / Levhalar". Levhalar, sınırlar ve volkan
kuşakları; kural ve kaynaklar `TEKTONIK.md` sonunda. Veri
`python tektonik/uygulama.py` ile (levha modeli değişirse elle koşulur).
Merak Planet Advisor incelemesi askıda (sahibi: "bu bi dursun").

### Yayın (Cloudflare) — 26 Eylül'de öğrenilen

`main`'e push'lar bir süre üretime gitmedi: Cloudflare'in üretim dalı `main`
değildi, `main` yalnız önizleme olarak derleniyordu. GitHub'daki "Workers
Builds" onay işareti yeşil olsa da yayın olmuyordu. Sahibi Cloudflare'de
Settings → Build → Branch control → üretim dalı = `main` yaptı, düzeldi.
Bir değişiklik telefona gelmiyorsa önce Cloudflare → Deployments'ta yeni kayıt
var mı bak. Telefonda: uygulamayı tamamen kapatıp aç; veri sürümü
değişmediyse "Güncellemeleri denetle" yalnız "Güncel" der, kodu yenilemez.

### Bilgisayarda (masaüstü, asıl proje "Proje 3") — BİTTİ

26 Eylül masaüstü oturumunda 1, 2, 4 ve 5 kapandı; 3'ü sahibi atladı
(`_atlas.py` kullanılmıyor), 6 bırakıldı.

1. **Ayrışmalar asıl projeye taşındı.** `motor/`'dan 6 dosya
   (`circulation`, `grid`, `maritime`, `moisture`, `monsoon`, `sanity`),
   `dunya/`'dan 2 (`dunyam.json`, `dunyam_heightmap.png`); Windows klonundan
   bayt bayt, satır sonlarına dokunulmadan. Projedeki eski hâlleri
   `Proje 3/out/_yedek_oncesi/` altında.
   - Farklar satır sonu gürültüsüyle şişik görünüyordu; normalize edilmiş
     gerçek değişiklik: `monsoon` 3, `maritime` 14, `circulation` 15,
     `sanity` 31, `grid` 32, `moisture` 209 satır.
   - `kabartma_kaynak.jpg` **taşınmadı**: eşleme listesinde yok, projede onu
     okuyan kod yok. İstenirse tek kopyalama.
   - `_senkron_kontrol.py`: fark yok, çıkış 0.
   - `test_climate.py` kopyalamadan önce ve sonra: ikisi de **68/68**, çıkış
     0, test listesi ve sonuçları birebir aynı. Tek fark üç yeni
     `RuntimeWarning` idi (aşağıya bak).
2. **Koşulmadı** ve bundan sonra da koşulmayacak: `_repo_senkron.py --yaz`,
   `_egri_kur.py --yaz`, `_mk_heightmap.py`. Üçü de repodan taşınan işi geri
   alır. Asıl projede bu yasak üç yere yazıldı: `HANDOFF.md` başına ⛔
   uyarısı, `CLAUDE.md`'ye kalıcı not, oturum hafızası.
3. **Atlandı** (sahibi: "`_atlas.py`'yi kullanmıyorum"). Palet karşılaştırması
   hâlâ duracaktır, beklenen.
4. `_atlas.py`'nin yazdığı `atlas.json` bu repoya **kopyalanmadı**.
5. **Windows'ta denendi, GECE 41 ve 22 kapandı.**
   - `baslat.bat`: dinleyen adres `127.0.0.1`. Bu makineden `/` ve
     `/index.html` 200, `/.git/HEAD` 200 (tasarım gereği depo kökü);
     **yerel ağdan bağlantı kurulmuyor.** Geçti.
   - `tunel.bat`: genel adreste `/index.html` ve `/` 200; `/.git/HEAD`,
     `/motor/`, `/motor/sanity.py`, `/dunya/dunyam.json` hepsi **404**;
     `/data/atlas.json` 200 (uygulama verisi). Geçti.
   - Klavye: `+` yakınlaştırdı, `0` kıtaya sığdırdı, `→` kaydırdı, tıklayınca
     kart açıldı, `Esc` kapattı. Dördü de görüntüyle doğrulandı.
   - **Bulunan kusur ve düzeltmesi:** `tunel.bat`'ın yerel sunucusu
     `--bind 127.0.0.1` kullanmıyordu (`baslat.bat` kullanıyor), yani tünel
     açıkken `site/` yerel ağa da açılıyordu. Ölçüldü: dinleyen adres `::`.
     Düzeltme `tunel-yerel-bind` dalındaydı; `yalniz-repo` ile `main`'e girdi.
   - Not: `.bat`'ları otomatik başlatırken `Start-Process` çalışma dizinini
     devralmıyor; tam yol verilirse ikisi de sorunsuz koşuyor. Betiklerde
     kusur değil.
6. **Bırakıldı** (sahibi: "şimdilik"). Nem korunumu (`conserve_moisture`)
   Dünya doğrulamasında hiç denenmedi (§8); asıl projede Dünya'ya karşı bir
   koşu değerli olur.

### Sahibinin kararını bekleyen

- **Servis çalışanı bir kez normal tarayıcıda görülmeli.** Gömülü tarayıcı
  panelinde kaydolmadı: konsolda iki "script alınamadı" hatası, kayıt sayısı
  0. Sunucu tarafı sağlam — `sw.js` 200 dönüyor, bağlam güvenli (localhost),
  `navigator.serviceWorker` var. Panelin kısıtı olması kuvvetle muhtemel
  (telefonda çalışıyor) ama **doğrulanmadı**: `baslat.bat` ile açıp
  konsola bakmak yeter.
- **`durum-duzelt` dalı artık bayat** (yalnız DURUM.md'ye "şunları yap"
  notları; hepsi yapıldı). Birleştirilirse bitmiş işi geri yazar.
  Silinebilir.

#### Küçük, eskiden beri bekleyenler

- Akıntı uzaklığındaki Dünya sabiti (111.32 / 110.57 km/derece) giderildi:
  `motor/temperature.py` artık `radius_km × π/180` kullanıyor. Dünyam yarıçapı
  6371 km olduğundan fark çok küçük; veri.yml yeni veriyi üretir. Asıl projeye
  de taşınmalı (§7.6).
- Aylık sıcaklığı 2 baytla saklamak (kartta sınıf/klimagram çelişkisi
  karanın %2.1'inde, en çok 0.16 °C). Öncelik düşük.
- Küresel ortalama 15.1 °C (girdi 14). Öneri: dokunma.
- Birleşmiş eski dallar: `gunluk-sicaklik`, `deniz-deneme`, `deniz-yumusak`,
  `deniz-kart`, `durum`, `sanity-okyanussuz`, `durum-masaustu-bitti`,
  `tunel-yerel-bind`, `yalniz-repo`, `tektonik`, `durum-duzelt` (bayat),
  `buzul`, `su`, `su-katmani`, `delta`, `su-gorunum`, `nehir-kivrim`,
  `nehir-deneme` (boş). Silmek
  sahibinde (bulut oturumunun silme izni yok, 403).

### Kurallar (hatırlatma)

- `main`'e push = telefona yayın. `main`'e yalnız sahibi "Main'e birleştir"
  deyince girilir; iş önce bir dalda, test yeşil olunca ileri sarma.
- İklim parametresi sahibinin kararı olmadan değişmez; seçenekler PNG ile.
- Bulutta `test/uygulama_test.js`'in "güncelleme denetimi yeni veride
  yeniler" maddesi yerelde zaman aşımına düşüyor (değişmemiş `main`'de de);
  GitHub'da geçiyor. Karar GitHub'daki `uygulama testi` sonucudur.

### Genel temizlik (1 Ekim)

Git'te izlenen ama `.gitignore`'da olan `su/_goller*.pkl` önbellekleri (3 MB; yalnız yazılıyor, hiçbir yerde okunmuyor) ve hiçbir belgede ya da kodda adı geçmeyen 11 önizleme PNG'si (~13 MB) silindi. Kullanılmayan değişken ve import'lar temizlendi (`pyflakes` temiz). Katman çıktıları ve 31 tarayıcı testi değişmedi. Not: `toprak/toprak.py` `su/_disa.pkl` ister; bu dosya git'te yok, `su/uret_su.py` üretir.

### Tarımsal verimlilik (1 Ekim, `tarim-verimlilik` dalında)

Arazi → Tarım: ısı, su, toprak, arazi dört etkeni; iki varyant (nehirle sulamalı varsayılan, yalnız yağmur). `tarim/tarim.py`, `TARIM.md`. `veri.yml` üretmez. Çok yüksek payı %23.4, 14.8 puanı Duvar'ın güneyindeki alüvyon ovası (bilerek verimli). Kalıcı donmuş toprak ve toprak eşlemesi düzeltildi (Yakutsk 14, Amazon 54). Birleştirilmedi.

### Yeni tektonik hikâye (23 Kasım, `tektonik-yeni-hikaye` dalı; main'e birleşti, YAYINDA)

Sahibin paketi (`atlas_tektonik_paket.zip`): `tektonik/HIKAYE.md`, `tektonik/kaynak/` (levha kimliği 8k,
hızlar, amaçlanan sınır türleri), yeni ana arazi `worldinfo/dunyam_ana_16k.png`. Tektonik katman yeni hikâyeye
geçti (`levhalar.py` yeniden yazıldı, `ozet.py`/`harita.py` yeni adlarla, OZET.md yeniden üretildi);
TEKTONIK.md'de "YENİ HİKÂYE" bölümü, eski bölümler GEÇERSİZ işaretli. Arazi: yalnız Köprü Kıstağı (164 tuval
pikseli) elle girildi; `_mk_heightmap.py`, `_egri_kur.py`, `_akinti_kur.py` repoda olmadığı için koşulmadı,
eğri ve akıntılar değişmedi (gerekçe `_heightmap_kaynak`). Diğer katmanlar (su, bitki, toprak, yaşam, tarım,
hayvan) kıstak için yeniden üretilmedi. Bird ile amaçlanan türün ayrıldığı yerler TEKTONIK.md'de: en belirgini
Kuzey / Doğu Okyanusu (hikâyede yanal, hızlarla dalma).

### Yeni ana arazi (23 Kasım, `arazi-ana` dalı; 24 Kasım main'e girdi, yerini `arazi-ana-2` aldı)

Sahibin paketi (`atlas_ana_paket.zip`): Merak ana haritasından (16k, Köprü Kıstağı dahil, kıyı v2) sahibin
kendi kaydıyla üretilmiş tuval, doğrusal eğri (en yüksek 5390 m), yeni kabartma görseli. Akıntılar elle
denetlendi (`_akinti_kur.py` yok): karaya düşen nokta yok, kıyıdan 50 km'den çok uzaklaşan 3 nokta geri
çekildi. Bütün katmanlar yeniden üretildi; 12/12 tutarlılık, 36/36 test.
Main'e göre (alan ağırlıklı): kara payı %6.9 → %6.7; A 11.5 → 11.9 (Aw 8.6 → 10.2), B 13.0 → 8.4
(BS 12.9 → 8.3), C 41.4 → 44.9, D 26.4 → 31.2, E 7.8 → 3.8. Her iki arazide de kara olan hücrelerin
%61'i sınıf değiştirdi. Bozkır bölgesi (37-49°K, 5°B-28°D): BS %43 → %20, yağış ~460 → ~700 mm
(0.25° koşuda 681 mm). Sebep: arazi alçaldı (main'in çapalı eğrisinde batı sırtı ~5000 m, yeni haritada
3000-3600 m) ve sırt 36°K'de 1400 m'ye iniyor.
Düzeltmeler: `tektonik/ozet.py` dağ listesine `no` geri eklendi (`su/uret_su.py` ve `buzul/izler_ciz.py`
okuyor; yeni tektonik özette düşmüştü, main'de de bozuk); `su/duzelt.py` deneme dallarındaki tatlı göl
düzeltmeleriyle (yoksa 95 milyon km²'lik sahte göl).

### Ana arazi son sürüm (23 Kasım, `arazi-ana-2` dalı, 24 Kasım main'e birleşti, YAYINDA)

Sahibin bozkır düzeltmeli son sürümü: Kaynak Sırası'nın güney ucunda iç deniz kıyısı yükseltildi (34.4-38.3°K,
8.9°B-1.2°D ortalama +700 m, 36°K gediği kapandı); doğrusal eğri, en yüksek 5490 m. `arazi-ana`nın düzeltmeleri
(ozet `no`, `su/duzelt.py`) ve göl dokunma testi düzeltmesi bu dalda. 12/12 tutarlılık, 36/36 test.
Main'e göre: kara payı %6.9 → %6.6; A 11.5 → 11.7, B 13.0 → 10.1 (BS 12.9 → 10.0), C 41.4 → 44.8,
D 26.4 → 29.5, E 7.8 → 3.9; ortak karada sınıf değişen %60. Bozkır bölgesi: BS %43 (main) → %20 (ilk ana
arazi) → %32; yağış ~460 → ~700 → ~495 mm (0.25° koşuda 474 mm). Göller 34, karanın %1.1'i.

### İklim denemesi: engellenme 700 (23 Kasım, `deney-iklim` dalı, 24 Kasım main'e birleşti, YAYINDA)

`arazi-ana-2`'nin arazisi değişmeden; sahibi "engellenme 700 güzel" dedi: `blocking_dz_m` 900 → 700
(gerekçe `_yagis_ayari`, tarama `deney/DENEY.md`). Bütün katmanlar yeniden üretildi; 12/12, 36/36.
Bozkır bölgesi %32 → %36.8 (main %43), yağış 474 → 462 mm; dünyada B 10.1 → 11.3, bölge dışında sınıfı
değişen kara %3.4. Akıntılar ve muson denendi, seçilmedi.

### İklim denemesi: Akdeniz'i azaltma (24 Kasım, `deney-akdeniz` dalı, sigma 5 kaldı; 24 Kasım main'e birleşti, YAYINDA)

`deney-iklim` (engellenme 700) + `storm_contrast_sigma_k` 10 → 5 (gerekçe `_firtina`, tarama `deney/DENEY.md`
bölüm 3). Bütün katmanlar yeniden üretildi; 12/12, 36/36. Akdeniz Cs %18.2 → %16.6 (Cw 25.9 → 27.4),
bozkır bölgesi %36.8 → %35.5, B 11.3 → 12.0, kara yağışı 934 → 944 mm. İki dalın önizlemesi yan yana durur.

### İklim denemesi: Akdeniz 2 (24 Kasım, `deney-akdeniz-2` dalı, sahibi: "bu güzel"; 24 Kasım main'e birleşti, YAYINDA)

`deney-akdeniz` + `storm_c` 60 → 40 (gerekçe `_firtina`, `deney/DENEY.md` bölüm 4). 12/12, 36/36.
Engellenme 700'e göre: Cs %18.2 → %14.9 (30-40°K 2.2 → 1.0, 20-30°K 10.1 → 8.7, 10-20°K 5.8 → 5.1),
Cw 25.9 → 28.8, B 11.3 → 13.8, bozkır bölgesi %36.8 → %36.1. Kış (Ara-Şub) yağışı 40-60°K 67 → 62 mm,
25-40°K 105 → 90 mm. Üç önizleme yan yana: deney-iklim, deney-akdeniz, deney-akdeniz-2.

### Ana arazi 3 ve hikâye güncellemesi (29 Kasım, `arazi-ana-3` dalı; 29 Kasım main'e birleşti, YAYINDA)

Sahibin kıyısı düzeltilmiş son Merak haritası (`atlas_ana_paket_2`; max 5500, doğrusal eğri) ve güncel tektonik hikâye (`atlas_tektonik_paket_1`; Kaynak eşiği, Doğu Hendeği dolar, yer adları). Taban main (iklim ayarları aynı: engellenme 700, sigma 5, storm_c 40). Akıntılar kıyıya uyuyor, değişmedi. 12/12 tutarlılık, 36/36 test, bütün katmanlar yeniden üretildi.

Sonuç (alan ağırlıklı, main → bu dal): kara payı (gezegen) %6.66 → %6.69; A 11.7 → 12.2, B 13.8 → 12.0, C 44.1 → 44.5, D 27.0 → 27.7, E 3.5 → 3.5; BS 13.4 → 11.7, Cs 14.9 → 14.2, Cw 28.8 → 29.9; kara yağışı 938 → 959 mm. Bozkır poligonunda BS %43.0 → %41.3 (Df 21 → 25). Kaynak eşiği bu arazide 875 m (geçit 36.4°K 0.5°D, çanak tabanı 41.7°K 4.8°D'den); ilk verdiğim 550 m yanlış tohumdandı (TEKTONIK.md). Sahibi gediği kapatan sırtı ekledi (atlas_ana_paket_3): eşik 987 m (tuval), 1004 m (model 0.25°). İklim etkisi yok denecek kadar az: poligon yağışı 477 → 477 mm, BS %41.30 → %41.28, sınıfı değişen 8 hücre; batı lobu (<8°D) zaten %62 BSk. Modelde nem çanağa bu gedikten girmiyordu.

#### Bozkır düşüşünün kaynağı (29 Kasım, sahibinin `atlas_ana_kiyisiz_paket`'i ile)

Aynı yöntem (uret.py 0.25°, alan ağırlıklı, bozkır poligonu): önceki yayın / kıyısız (sahibin son haritası, kıyı düzeltmesi ve eşik yok) / arazi-ana-3 eşiksiz / eşikli.
Poligonda BS 43.0 / 43.8 / 41.3 / 41.3; poligon yağışı 492 / 489 / 477 / 477 mm; kara yağışı 938 / 939 / 959 / 959 mm.
A 11.7 / 11.8 / 12.2 / 12.2; B 13.8 / 13.9 / 12.0 / 12.0; C 44.1 / 44.2 / 44.5 / 44.5; D 27.0 / 26.7 / 27.7 / 27.7; E 3.5 / 3.4 / 3.5 / 3.5; BS 13.4 / 13.6 / 11.7 / 11.7; Cs 14.9 / 15.2 / 14.2 / 14.2; Cw 28.8 / 28.6 / 29.9 / 29.9.
Sonuç: düşüş kıyı alçaltmasından; Merak'taki bozkır ve Köprü değişikliği bozkırı biraz artırdı (+0.8). Kıyısız tuvalde eşik 873 m (sahibin 881 m, 36.4°K 0.5°D).

### Gerçek Dünya atlası (2 Aralık, `gercek-dunya` dalı, main'e GİRMEDİ)

Sahibi: "bizim uygulamanın aynısını gerçek dünya için yap". `gercek/` ayrı uygulama, Dünyam ayarlarında
"Gerçek Dünya atlası" bağlantısı. Köppen Beck 2023 ~1.2 km/piksel (z5), zemin ve kabartma ETOPO 2022 ~2.4 km,
aylık sıcaklık/yağış/kar WorldClim 2.1 ~4.9 km, rüzgâr NCEP 1°, akıntı GDP 0.5°, deniz sıcaklığı ve buz OISST 0.5°,
göl/nehir/buzul/sınır Natural Earth 10m. Veri ~120 MB döşeme, git'te; ham veri değil (`gercek/uret/indir.sh`).
Ayrıntı `gercek/README.md`. Önizleme: dalın Cloudflare önizleme adresi + `/gercek/`.

**3 Aralık:** main bu dala alındı (C arayüzü ve ayrıntı sadeleştirmesi) ve `gercek/` arayüzü aynı tasarıma
taşındı (sahibi: "arayüz güncellemesini ona da uygula"). Dokunuş artık beklemeden seçer (eskiden çift
dokunmayı ayırmak için 260 ms bekliyordu), kaydırma ataletli, katman ve ay geçişi çapraz. Test 35/35
(gerçek dünya için 3 denetim). Dünyam'ın ayarlar levhasında "Gerçek Dünya atlası" bağlantısı.
Dal temizliği (sahibi: "gerçek dünya ve main hariç bir şey kalmasın"; `gercek-yasam` dahil): bulut
oturumu dal silemiyor (git push --delete ve GitHub API yazma yolu 403), sahibi GitHub'dan siler.

### Arayüz yenileme (2 Aralık, `claude/repo-access-check-2kwdm0` dalı, main'e geçmedi)

Sahibi: "komple baştan UI tasarımı… UX tarafında özellikle". Araştırma ve plan onaylandı, beş aşama:
(1) alt sayfa kart, sekmeler, ayar temizliği; (2) klimagram: iki panel (sıcaklık üstte, yağış altta,
ortak ay ekseni), kuraklık "su açığı" gölgesi; (3) seçim: dokun + tutamaklı halka, sürükleyince
büyüteç, uzun basış kısayol; görünen katmanın en ince pikseli; (4) su ve okyanus: eşderinlik
halkaları ve neon hale kalkar, dar kıyı geçişi, nehirler √Q kalınlıkta mavi, göllerde köpük yok;
(5) Yaşam katmanları 0,033° ızgarada yeniden üretilir, Tarım sürekli puan + sıralı rampa (yön ve
kabartma karışımı görselle seçilecek). Ek: lejantta dokununca sınıf vurgusu. Seçilmeyenler: 12 ay
küçük harita ızgarası, Köppen sınırına çizgi, sözcüklü sıcaklık lejantı. Kabartma kaynağı seçimi
ayarlarda kaldı.

**1. aşama bitti** (bu dal): kalıcı alt sayfa (özet/yarı/tam), özet cümlesi, İklim/Yeryüzü/Yaşam/Su
sekmeleri, Hakkında sayfası, piksel görünüm ve ızgara kalktı, Sıcaklık haritasında üç mod, 48 px
dokunma alanları. Test 37/37.

**2. aşama bitti** (aynı dal): iki panelli klimagram, "su açığı" gölgesi, kar ve kar örtüsü,
dokununca/kaydırınca ay okuması; kart yarı/tamken dok küçülür, yarıda özet cümlesi gizli.
Test 38/38.

**3. aşama bitti** (aynı dal): nokta seçimi, halka ve tutamak, büyüteç (tutamak ya da uzun
basış), kart ince pikselin sınıfı ve yüksekliğiyle; sıcaklık o yüksekliğe indirilmiş.
`uret.py` veriye `lapse_k_per_km` ve `deniz_seviyesi_m` yazıyor; veri yeniden üretildi
(surum 764d6c5a05, iklim sayıları aynı). Test 40/40.

**4. aşama bitti** (aynı dal): deniz düz koyu, kıyıda ~9 px'lik dar geçiş; eşderinlik halkaları,
neon hale ve "Deniz dokusu" anahtarı kalktı; harita dışı da aynı renk (üst bant). Nehir ve göller
mavi, kol kalınlığı √Q, göllerde köpük yok. Test 40/40.

**5. aşama bitti** (aynı dal): dört Yaşam katmanı ~0,033° ince ızgarada (`yasam/ince.py`); Tarım
sürekli puan, viridis rampası ve çarpma karışımı (sahibi görselden seçti). Kara geneli paylar
eskiyle ~1 puan içinde (Fluvisol %16,3 → %16,8; Sulak alan topluluğu %7,7 → %6,5). Test 40/40.

**K-5 main'e birleşti (2 Aralık, sahibi: "K-5 denemesini ana dala al"); arayüz dalına alındı.**
Yaşam katmanları K-5 iklimiyle ince ızgarada yeniden üretildi. Önbellekler (`buzul/_iklim_bugun025.npz`,
`su/_akim.npz`, `su/_su.npz`, `su/_disa.pkl`) K-5'inkiler: kaba üreticiler bunlarla K-5'in
commit'li bitki, toprak, tarım ve hayvan haritalarını piksel piksel aynen üretti. K-5'in yangın
otlağı ve sıcak kurak toprak kuralları ince yola da taşındı.

**Arayüz yenilemenin beş aşaması bitti; 3 Aralık'ta yerini C tasarımı aldı (aşağıda).**

#### B tasarımı (2 Aralık gecesi) — reddedildi, kaldırıldı

Sahibi 3 Aralık: "Böyle değil ya. Baştan tamamen." `b/` silindi.

**3 Aralık, ayrıntı sadeleştirildi** (sahibi telefondan iki ekran görüntüsüyle: "hâlâ çok kalabalık ve
zor anlaşılır"): kısa iki cümle, dört büyük sayı, klimagram; Yeryüzü/Yaşam/Su ve deniz satırları tek
satır, ayrıntı dokununca açılır. "Su açığı" adı korundu (sahibinin seçimi). Dalda; main'e alınmadı.

**3 Aralık: C tasarımı ana arayüz oldu ve main'e birleşti** (sahibi: "Olmuş bu. Tamam birleştir").
Kökteki `index.html`, `style.css`, `app.js` artık C; `c/` klasörü kalktı, motor tek kopya. Kurulum,
service worker ve güncelleme denetimi önceki arayüzden korundu; `sw.js` önbellek adı v17 (kurulu
uygulama hepsini yeniden alır), manifest rengi #04070a. Test baştan C'ye göre: 32/32.

#### C tasarımı (3 Aralık, aynı dal; sahibi: "tamamen sıfırdan… şaşırt beni; yüksek kaliteli bir uygulama gibi; tuşlarda ve dokunuşta gecikme olmasın; harita hiçbir şeyin arkasında kalmasın; koyu mod", sonra "aşırı köşeli yapıyı da değiştir, animasyonları unutma", "tamamen yumuşak da yapma")

Önizleme `/c/` adresindeydi; birleşmeyle köke taşındı.
(Birleşmeden önce `c/app.js` motorun kopyasıydı; artık tek dosya `app.js`.)

Yerleşim: harita bütün ekran, kenarlarda yalnız saydam karartma. Üstte başlık (katman adı, alt satır,
küçük lejant şeridi; dokununca tam lejant ve katman seçenekleri levhası). Altta kadran: katmanlar
tek satırda, kamera kipi seçicisi gibi; dokun ya da kaydır, ortadaki açılır. Aylık katmanlarda ay
cetveli (parmakla taranır, kayan imleç) ve oynat (aylar 0,7 s çapraz geçişle akar). Dokununca halka
(dalga animasyonu) ve yanında çağrı balonu: o noktada AÇIK KATMANIN değeri (Sıcaklık'ta o ayın
°C'si, Tarım'da puan, Bitki'de biyom...). Balona dokununca yüzen ayrıntı kartı (yarı/tam, yaylı),
harita noktayı kartın üstünde tutar; yatayda sağda. Halka sürüklenir (büyüteç), uzun basış da.
Kıtaya dön düğmesi yalnız harita kıtadan uzaklaşınca çıkar. Kaydırmada atalet, çift dokunma ve
dönüşte yumuşak geçiş; geri tuşu önce levhayı, sonra ayrıntıyı, sonra seçimi kapatır. Son açılan
katman hatırlanır. Ayarlar ve Hakkında (künye, tutarlılık, sürüm) sağ üstte tek levhada.

Gecikme (bulut makinesi, CPU x4, dokunuştan iki kare sonrasına; A / C): ilk Bitki 432 / 31 ms,
ilk Sıcaklık 101 / 48, Yükseklik 78 / 24, Rüzgâr 85 / 37, Toprak 112 / 50, ay değişimi ~25-40 / ~20-30,
ilk dokunuş 22 / 43, çağrıdan ayrıntıya 62 ms. C'nin ilk sürümünde Yaşam katmanı ~260 ms, ilk dokunuş
~690 ms, ayrıntı ~1 s idi; nedenleri ve çözümleri: görselden GL dokusu yüklemek (renk profili kapalı)
tarayıcıyı görseli her seferinde yeniden çözmeye zorluyordu → görseller açılışta dilim dilim (en çok
10 ms) 8 bit indeks + palete çevrilip GPU'da tutulur; büyük görselden tek piksel okumak tarayıcının
çözüm önbelleğinden düşünce ~600 ms → ince doku ve yükseklik diziye çıkarılır. Kar ayı ince dokusu
hazırlanırken (oynatmada bir sonraki ay önceden) ~120 ms ve o arada hücre alanı görünür.
Telefonda gözle doğrulanmadı.

Köşeler C'de orta: kartlar 14 px, balon ve düğmeler 10-12 px, seçimler 7 px, şeritler 2-3 px;
tam daire yalnız seçim halkasında. A'nın 2 px kuralı A için geçerli kalır.

Nehir kuralı (3 Aralık, sahibi; A ve C): "Ana kollar"da her ölçekte yalnız 1. kademe, yakınlaşınca
diğerleri açılmaz; "Bütün kollar"da dört kademenin hepsi. Test: 55/55 (C için 15 denetim).

Bilinen: Yaşam katmanları WebGL yokken (Canvas2D yedeği) C'de çizilmez. Bulut tarayıcısında katman
değişince haritanın üstünde siyah bant görünebiliyor; GL tamponu doğru, kusur başsız Chromium'da.

### Yazım ve anlatım düzeltmesi (3 Aralık, sahibi: "yazım kurallarına uygun olmayan şeyleri düzelt… Türkçe mantıklı olmayan şeyleri kaldır, uzun çizgili cümleleri kaldır")

Arayüzdeki bütün metinler tarayıcıda dökülüp tek tek okundu; iki uygulamada (Dünyam ve `gercek/`) düzeltildi. Metin verisi
olan yerlerde kaynak da düzeltildi ki yeniden üretimde eski hâline dönmesin:

- `uret.py`: iç tutarlılık raporu artık kelime kelime çevrilmiyor (`denetim_ad`, `denetim_aciklama`: tam ad ve kalıp kalıp
  cümle; "SST", "|dP|", "kelepçe", "dejenere" gibi terimler kalktı); künye yerelleşmiş yazılır (ondalık virgül, binlik nokta,
  "65°K ile 2°G arası"); Köppen adlarında "kuraksız" yerine "her mevsim yağışlı".
- `dunya/dunyam.currents.json`: akıntı adları Türkçe karakterle ("Doğu Kıyı Akıntısı"); "(sicak)" gibi ekler kalktı, sıcak ya
  da soğuk olduğu kartta zaten yazıyor.
- `tektonik/uygulama.py` → `okunur()`: sınır notundan "Hikâyede: … (Subduction) … 3, 2'nin altına" kısmı atıldı; özel ad ekleri
  kesmeyle ve ünlü uyumuyla ("Kuzey Levhası'nın altına", "Kuzey Levhası'na çarpıp"); "2'nin doğu açığı" → "Kuzey Levhası'nın
  doğu açığı". Kartta sınıf o kesimin, not sınırın genelinin hareketi olarak ayrı yazılır (önce çelişkili görünüyordu).
- `toprak.py`, `bitki.py`, `tarim.py`, `hayvan.py`: açıklamalardaki uzun çizgiler ve yarım cümleler ("besin ağaçta", "çözülme
  yalnız yaz üstünde", "sezon") düzeltildi; "jerboa" → "araptavşanı", "lemming" → "leming".
- `data/*.json` bu üreticilerin çıktısıyla aynı olacak biçimde yamalandı (koşu gerekmedi). `atlas.json`'un `surum`'u
  `uret.py`'nin yöntemiyle yeniden hesaplandı; iş akışı veriyi yeniden ürettiğinde aynı sürümü bulmalı.
- Uygulama: kar satırı ("Kar yağan aylar: …", "Kar örtüsünün yerde olduğu aylar: …"), iklim cümlesi ("Yazları …, kışları …",
  "Mart, Haziran ve Ağustos–Eylül kurak geçer"), "bft" yerine "bofor", Beaufort adları tam ("kuvvetli rüzgâr", "fırtınamsı rüzgâr"), deniz kartında "~2.300 km
  güneyde" (yönelme değil bulunma), nehir akışı "Temmuz'da", lejantta 10 ve üstü tam sayı.
- İkinci tur (aynı gün, sahibi: "küçük, büyük harf, noktalama işaretleri"): kurallar: kart paragrafları cümledir, büyük harfle
  başlar ve noktayla biter ("Dünya'da: …." dahil); satır adları ve başlıklar büyük harfle, değerler, lejant ve alt satırlar küçük
  harfle başlar, nokta almaz; künye etiketleri büyük harfle; iç tutarlılık açıklamaları tek cümle ve noktasız. Özel adlar
  büyük harfle ("Kuzey Çin Ovası", "Kongo Havzası", "Tibet Platosu", "And Dağları"); "Tropik orman" → "Tropikal orman".
- Dokunulmayan: `gercek/`'te yer adları veriden geliyor; ilçe adları geoBoundaries'te İngilizce ("Naro-Fominsky District"),
  bazı yerlerde il adının çevirisiyle yan yana çıkıyor.

#### Gerçek Dünya: Tarım katmanı (3 Aralık, `gercek-dunya`; sahibi: "Tarım katmanı da ekle buna")

Dünyam'ın modeliyle aynı dört etken, gerçek girdilerle: ısı ve su mevcut WorldClim döşemelerinden (Oudin PE ve kova
yeniden hesaplandı, Dünya'nın ışınımıyla), arazi ETOPO, toprak SoilGrids 2.0 WRB (yeni indirme, `uret/toprak_ham.py`,
rasterio gerekir), sulama Natural Earth nehir ve göl çizgilerinden. Çıktı `veri/tar`, `tary` (paletli, z0-z4), `tarv`, `tara`
(kart verisi, z4), `tarim.json`; +~45 MB. Kadranda Yükseklik'ten sonra "Tarım", balonda "Yüksek · 90/100", kartta
Yaşam bölümünde Toprak ve Tarım satırları (dört etken çubuğu), lejantta sulamalı/yalnız yağmur seçimi.
Sağlama: Iowa ve Pampalar 100, Po ve Paris 91, Kuzey Çin Ovası 88, Ganj 64, Amazon ve Kongo 54, Orta Anadolu 35 (Calcisol
toprak sırası 0,30 sınırlıyor; Dünya örneğindeki "Orta" ile uyuşmuyor, seçim sahibinin), Sahra ve Gobi 1, Tibet 0,4.
Bilinen: toprak sırası ve nehir yarıçapı seçimdir; 250 m toprak çoğunluğa indiği için dar vadilerde (Nil) baskın tür vadiyi
yansıtmayabilir. Test: "gercek: Tarim katmani" (Paris'te yüksek sınıf). Kök testte aralıklı iki zamanlama hatası var
(cetvel/oynat, levha kapat); Tarım'dan bağımsız, yeniden koşunca geçiyor.

#### Gerçek Dünya: gözlenen tarım alanı (3 Aralık, `gercek-dunya`; sahibi: "karşılaştırmak için gerçek araştırmalar sonucunda çıkan bir tarım katmanı daha")

Potapov vd. 2021 (GLAD) 3 km tarım alanı yüzdesi, 2019; kadranda "Tarım alanı", `veri/tg`, `tgv`, `tarim_gozlem.json`
(+~19 MB), üretici `uret/tarim_gozlem.py`. Balonda gözlem ve modelin sınıfı yan yana, kartta karşılaştırma satırı. FAO/IIASA
GAEZ v4 uygunluk indeksi daha doğrudan bir karşılaştırma olurdu, ama dosyalar ArcGIS portalının arkasında ve doğrudan
indirilemedi; elle indirilirse aynı yoldan eklenebilir. Sonuç: Pearson r 0,41; Elverişsiz %3, Çok yüksek %41 tarım alanı.

#### Gerçek Dünya: GAEZ (3 Aralık, `gercek-dunya`; sahibi: "GAEZ'i de ekle")

FAO ve IIASA GAEZ v4 Suitability Index (`sxHr_*`, `sxHi_*`, 1981-2010, yüksek girdi), 15 ekinden en uygunu; mısır, pirinç, sorgum,
inci darı için sulamalı dosya yok, `sxHg_*` (yerçekimi sulaması) kullanıldı. İndirme adresleri portalın görüntü servisi
kataloğundan çıkarıldı (`gaez-services.fao.org/.../res05/ImageServer/query`); `res05/CRUTS32/Hist/8110H/` altında. Kadranda "GAEZ",
`veri/gz`, `gzi`, `gzv`, `gaez.json` (+~30 MB), üretici `uret/tarim_gaez.py`. Balonda "100/100 · Buğday" ve modelin sınıfı, kartta
GAEZ satırı (iki varyant, en uygun ekin, modelle fark yorumu). Sonuç: yağmurla r 0,77, sulamalı r 0,56.

#### Gerçek Dünya: Tarım modelinin ayarı (3 Aralık, `gercek-dunya`; sahibi: "Bizimkini daha iyi yapmaya çalış")

Hedef gözlenen tarım alanı ve GAEZ. `uret/tarim_kalibre.py hazirla` girdileri önbelleğe toplar (`HAM/kalibre.npz`, z4'ün her 4. pikseli);
14 eşik bölgesel çapraz doğrulamayla ayarlandı (12°'lik bloklar, yarısında ayarla yarısında sına; ölçüt gözlem ve GAEZ ile Spearman),
sonra ham puan GAEZ'in yağmurla dağılımına tekdüze eşlendi (`uret/tarim_donusum.json`, kartta `tarim.json` içinden `donusum`). Değişenler:
eğim 60-300 → 150-800, ısı 800-2600 → 750-1650 GDD5, kuraklık cezası hafifledi, toprak ölçeği 0,05-0,90 → 0-0,65, donma cezası 0,7 → 1,
en sıcak ay 34 → 38 °C. Toprak türü sırasına dokunulmadı (tropikte gözlem ormanla karışık). Sonuç: GAEZ Pearson 0,77 → 0,82 (yağmurla),
gözlenen tarım alanıyla Spearman 0,33 → 0,38, tarımın ilk %20 alanda yakalanan payı %54 → %61; gözlenen tarımla Pearson 0,41 aynı. Dürüst not:
GAEZ de bir model, tarım alanı da insan etkisini taşıyor; ikisine birden uymak "gerçeğe" uymak değil, iki imperfect referansa uymak.
Dünyam'daki `tarim/tarim.py` eski eşiklerle kaldı (kurgusal arazi için ayarlı). Üst uçta 100'e doyma var.

#### Gerçek Dünya: dokununca gecikme (3 Aralık, `gercek-dunya`; sahibi: "bir yere basınca birkaç saniye bilgi gelmiyor")

Yerelde ağ yok sayıldığı için görünmüyordu; CDP ile ağ ≈ 2 Mbps, 100 ms kısılınca yeniden üretildi: balon 6-15 sn.
Neden bant genişliği: bir nokta 8 iklim döşemesi (~250 KB), idari sınırlar 1,7-2 MB JSON (ilçe ve il art arda),
denize ilk basış 1-1,5 MB görsel; hepsi balonu bekliyordu. `noktaVeri` artık aşamalı: (1) yükseklik ve Köppen
sınıfı (~40 KB) → balon hemen, "kısmi" (`o.kismi`; kart açılmaz); (2) sıcaklık, yağış, kar paralel → tam balon ve kart;
(3) yer adı (`o.yerSoz`) en sonda, hazır olunca balon ve açık kart yenilenir; ilçe ve il paralel. Arka plan
yüklemeleri (su, buz, etiket, idari döşemeler) `priority: "low"`. Ölçüm (aynı kısıt): balon 1-2,3 sn, tam
kart 5-9 sn (arka plandaki vektör dosyaları bitene kadar bant paylaşılıyor). Denemeyen: deniz görsellerini önden
yüklemek (idle'da ana iş parçacığını tuttu, geri alındı). Test: balon artık önce kısmi olduğundan "yer adı gelene kadar bekle".

### Tarım eşikleri ayarlandı (3 Aralık, sahibi: "Tarım olayını maine de uygula")

`tarim/tarim.py`: ısı, su ve toprak eşikleri gerçek Dünya'da gözlem (Potapov vd. 2021) ve GAEZ v4 ile doğrulanarak ayarlandı; eğim ve
yükseklik eşikleri Dünyam'ın kurgusal arazisi için kaldı. Ham puan GAEZ dağılımına tekdüze kalibre (`tarim/tarim_donusum.json`).
`data/tarim*.png`, `tarim.json`, `tarim*_veri.png` yeniden üretildi (önbellekler yerelde vardı; veri.yml üretmez). Sonuç: kara ortalaması
39 → 48, Çok yüksek %8 → %16, Elverişsiz %36 → %29; Yakutsk 14 → 0, Sahra ve Tibet 0, Ukrayna, Çin ovası ve Ganj 100, Amazon 54 → 59, Nil
ve Mezopotamya sulamalı 100 (yağmurla 0). Ayrıntı ve doğrulama sayıları `gercek/README.md` (`gercek-dunya` dalı) ve TARIM.md. Gerçek Dünya
atlası, Tarım alanı ve GAEZ katmanları main'e alınmadı (yalnız bu ayarlar).

### Deney: Dünya parametreleri, yeni arazi (29 Kasım, `deney-dunya` dalı, YAYINDA DEĞİL)

Main'deki arazi ve tektonik (kıyı düzeltmesi, Kaynak eşiği 987 m) birleştirildi; gezegen ve params Dünya değerlerinde kaldı. 12/12, 36/36, katmanlar yeniden üretildi.
Önceki arazi → yeni arazi (alan ağırlıklı): A 13.5 → 13.9, B 29.1 → 29.5, C 22.4 → 21.9, D 27.2 → 27.2, E 7.7 → 7.4; Af 4.5 → 4.8, Aw 5.5 → 5.7, BW 11.1 → 11.2, BS 18.0 → 18.4, Cs 1.9 → 1.9; bozkır poligonunda BS %19 → %19.

#### Batı kıyısı Akdeniz'i (30 Kasım, `deney-dunya`)

Jir 2 doğu kenarı akıntısı (27-47°K batı kıyısı) soğuk yapıldı: +3 °C / 400 km → −5 °C / 500 km (Kaliforniya benzeri). 0.25°: 30-45°K batı şeridinde Cs %6 → %38, Cs'nin %55'i batı kıyısında, kıyı dışı Cs değişmedi (%1.5), ekvator Af %43. Karada Cs 1.9 → 3.4, BW 11.2 → 12.6, BS 18.4 → 17.3; bozkır poligonunda BS %19 → %20. 12/12, 36/36, katmanlar yeniden üretildi. Ayrıntı `deney/DENEY.md` 7.

#### Çöl ve ada (30 Kasım, `deney-dunya`)

k_itcz 0.2 → 0.3 ve iç deniz her ay +5 °C (900 km). Karada (alan ağırlıklı) A 13.9 → 16.9, B 29.9 → 18.9, C 21.6 → 29.2, D 27.1 → 27.3; BW 12.6 → 3.7, BS 17.3 → 15.2, Cs 3.4 → 6.7, Cw 15.3 → 19.5. Ada çölü %82 → %1, 30-45°K batı şeridinde Cs %62, ekvator bandında Af 43 → 25. 12/12, 36/36, katmanlar yeniden üretildi. Ayrıntı `deney/DENEY.md` 8.

### Deney: Dünya parametreleri, 5° kuzey (30 Kasım, `deney-dunya-k5` dalı, YAYINDA DEĞİL; sahibi: "5 derece kuzey olan iyi gibi")

`deney-dunya`'nın son hâli (batı kıyısı soğuk akıntısı, k_itcz 0.3, iç deniz +5) ve tuval 5.01° kuzeye: kara 65°K..2°G. 0.25°, kaydırmasız → 5° kuzey (alan ağırlıklı):
A 16.9 → 11.3, B 18.9 → 23.4, C 29.2 → 24.8, D 27.3 → 29.8, E 7.7 → 10.7; Af 4.7 → 0.2, BW 3.7 → 5.3, BS 15.2 → 18.2, Cs 6.7 → 4.4; kara yağışı 1243 → 1035 mm.
**Ada: Cs %5 → %80** (gerisi A 16, Cw 3). Bozkır poligonunda BS %20 → %5. 12/12, 36/36, bütün katmanlar yeniden üretildi (testte dokunma enlemi +5°).
### Yaşanabilirlik katmanı kaldırıldı (2 Aralık)

Sahibi: "bunu boşver, bu katmanı tamamen kaldıralım, hem buradan hem de dünyamdan". Uygulamadan
çip, çizim, kart satırı, nehir çevresi seçeneği, `data/yasam*`, test bloğu ve yayın listeleri
çıktı; SW önbelleği v15. Eski ayarı "yasam" olan telefon Bitki örtüsüne düşer. `yasam/yasam.py`
duruyor (Tarım ve Hayvanlar ortak fonksiyonlarını oradan alır), `YASAM.md` başında not. Gerçek
Dünya sürümü yalnız `gercek-yasam` dalında, birleşmedi; `gercek-dunya` dalında katman yok.

### İnce dokular (2 Aralık, `ince-goruntu` dalı)

Sahibi telefonda "görüntü blurlu" dedi (Yükseklik ve Kar, yakında). Dokular 0.066° → 0.033°
(3984×3360). Yükseklik tuvalin ara değeri + 16k Merak haritasının ince ayrıntısı; kabartma
"gri" ince yükseklikten. Köppen ve kar piksel başına, iklim yükseklikle indirilmiş (deney
dalındaki `_ince_koppen` yöntemi, ana dala taşındı). Kar katmanı `data/kar_yil.png` ve
`kar_01..12.png`'den (ilk istekte yüklenir, yalnız sonuncusu bellekte); kart hâlâ hücreden.
Doku MAX_TEXTURE_SIZE'ı aşarsa `dokuSigdir` küçültür (önceden GL kapanıp Canvas2D'ye düşüyordu).
İklim verisi değişmedi (surum yalnız doku bilgisinden). SW v16.

#### Taşan gölün eşiği aşınır (2 Aralık, `deney-dunya-k5`)

Sahibi: "bozkırın su kaynaklarının dışarı çıkmasını sağlamak lazım". Deney iklimi çanağı 792 m'deki
tatlı göl eşiğine kadar dolduruyordu (652 bin km² tek göl). Gezegen çapında kural eklendi
(`su/gol.py` `asinma_q`, `su/uret_su.py` `ASINMA_Q` 100): taşan her gölün çıkış eşiği taşan debinin
karekökü kadar aşınır (1000 m³/s → 100 m, Bonneville'in Red Rock geçidi ~110 m). Çanak gölü
792 → 670 m, 652 → 288 bin km²; doğu yarısı kurudu, oradaki nehirler gölden geçip güneybatıdan
~25.000 m³/s'lik ana kolla denize akıyor. Bağlı katmanlar (rejim, delta, bitki, toprak, tarım,
hayvan) yeniden üretildi. Main'de kural yok (orada çanak gölü kapalı, tuzlu, 87 bin km²).

#### Toprak ve hayvanlar iklimle uyumlu (2 Aralık, `deney-dunya-k5`)

Sahibi: "bazı yerlerde toprak iklimle, hayvan sürüleri iklimle uyuşmuyor". Uygulamanın Köppen'iyle
çapraz tablo: savan sürülerinin %29'u soğuk bozkırda (BSk), bozkır otlağının %17'si subarktik ormanda,
Kastanozem'in %36'sı sıcak kurakta. Üç gezegen çapında kural: (1) bitki: "kurak çalılık ve dikenli
savan" yalnız sıcak kurakta, BSk → bozkır, BWk → soğuk çöl; (2) yangın otlağı tayga ve soğuk yaprak
döken ormana uygulanmaz; (3) toprak: sıcak kurak çalılık Kastanozem değil, < 500 mm Calcisol, üstü
Lixisol. Sonra: savan sürüleri BSh %44, Aw %29, Cw %19, BSk %1; bozkır sürüleri BSk %76; Kastanozem
BSk %88. Bozkır poligonunda bozkır biyomu %43.7 → %40.9, bozkır sürüleri %39.2 → %36.8 (tayga
düzlüklerinin yangın otlağı sayılması bitti).

### Ölçüm aracı (4 Aralık)
Gerçek Dünya'ya mesafe ve alan ölçümü (Dünyam'daki araçla aynı; main'de de var). `gercek/README.md` → "Ölçüm". Test 39/39.

### Yakın ölçekte gerçek kabartma (5 Aralık)
Sahibi: "Maine al, gerçek dünyaya da gerçek dünya verileri ile olan bir versiyonunu yap". Dünyam'ın arazi ayrıntısı
(üretilmiş aşınma) main'de; Gerçek Dünya'da ayrıntı üretilmiyor, gerçek veri canlı okunuyor: z5'ten (ETOPO 30″)
yakında Mapzen Terrain Tiles (AWS, karada ~30 m SRTM), z6-z12, tarayıcıda zemin.py ışığıyla gölge. Renkli
katmanlarda yakın ölçekte hard-light (soft-light Köppen'in saf renklerinde görünmüyordu). İnternet ister; yoksa
ETOPO gölgesi kalır. Ayrıntı `gercek/README.md` → "Yakın ölçekte kabartma". Test 40/40 (yeni denetim: yakında
doğru adresten döşeme istenir, ağ kesikken sayfa bozulmaz). (Gölge hesabının yeri ve
süresi aşağıda, "Telefonda ilk bakış".)

**Telefonda ilk bakış (sahibi: "piksellenme oluyor", "bazen zoom yapınca yükseltmiyor, geriden yavaşça yapmak gerekiyor"):**
(1) Eski arayüzün kayıtlı "piksel" ayarı okunmaya devam ediyordu (anahtarı C arayüzünde yok); artık okunmaz.
(2) Hızlı yakınlaşma ara seviyelerin hepsini istiyordu (297-396 istek); şimdi yalnız son görünüm, en çok 6 eşzamanlı,
bayatlar kesilir (28 istek, 10,7 → 2,2 s). (3) Yükseklik katmanında z11-12'de renk de 30 m'lik veriden; kıyıda sığ
deniz şeridi. (4) Hesap Web Worker'da. Test 41/41. Telefonda bakılacak: kaydırma akıcılığı (bulut ölçümü yazılımsal
GPU yüzünden güvenilmez), Worker yolunun yükleme süresi.


### 3 Aralık: nehir sadeleştirme
- Dünyam: "Ana kollar" kipinde delta yalnız ortadaki ana kolu çizer (çatallar tasarım, kalabalık yapıyordu); "Bütün kollar" hepsini.
- Gerçek Dünya (gercek-dunya dalı): kademe eşikleri sıkılaştı, uzakta yalnız ilk 2-3 kademe.
- "Renkler için de böyle yap" cümlesi belirsizdi; renklere dokunulmadı.

### 3 Aralık: nehirler ve göller ince arazide (`su/ince_ag.py`)
Sahibi: "nehirlerin daha doğal görünümlü olması için çalış, sıfırdan". Nehirler ~0,033° ince arazide
(16k ayrıntılı) yönlendiriliyor; rastgele kıvrım alanı ve paralel birleştirme yok. Mor'un güney
eteğindeki dere tarağı yerine dallanan ağ ve eteğe paralel ana gövde. Göl kıyıları ince arazide,
alan su dengesinden. Toprak, Tarım, Hayvanlar yeniden üretildi. Ayrıntı `SU.md` → "İnce ağ".
Uygulamada "Ana kollar": 1. kademe ve 800 km üstü (29 kol); kalınlık debiyle, yan kollar ince.

Su çizimi (3 Aralık, sahibi): Gerçek Dünya gibi basit ince çizgiler; göl koyu dolgu, ana kipte uzakta küçük göller gizli. Göl payı karanın ~%1,7'si (Dünya %1,8), alanlar su dengesinden; en büyük göl 288 bin km².

Deniz derinliği (3 Aralık, sahibi: "deniz derinlik ile birlikte"): `tektonik/derinlik.py` → `data/derinlik.png`; uygulama Gerçek Dünya'nın deniz renkleriyle boyar. Sahibin haritasında deniz tabanı yok; derinlik levha modelinden (sırt yaşı, sahanlık, hendek). Deniz ortalaması 4.739 m (Dünya ~3.700), sahanlık (<200 m) denizin %11,7'si (Dünya ~%7-9). Lejantta derinlik ölçeği ve denize dokununca derinlik satırı henüz yok.

### Ana arazi 5 ve tektonik paket 4 (3 Aralık, `arazi-ana-5` köprülü; 4 Aralık main'e birleşti, YAYINDA; `arazi-ana-5-koprusuz` karşılaştırma dalı, yayında değil)

Sahibin `atlas_ana_paket_5`'i (Merak'ta elle işlenmiş son sürüm, kendi batimetrisi, Köprü Kıstağı geri eklendi; max 5440 m,
doğrusal eğri) ve `atlas_tektonik_paket_4`. Paket k5'ten önceki çerçevede (kara 60°K..7°G); main'in k5 kaydırmasıyla aynı kural:
tuval 57 satır kuzeye, kabartma oy −57, 16k kaydı oy −269,50 (sahibin −212,50'si). Kıyı: denizden karaya 1.863, karadan denize
2.253 tuval hücresi; akıntı noktalarının hiçbiri karaya düşmüyor, akıntılar değişmedi (`_akinti_kur.py` repoda yok).
16k: sahibin 3 Aralık `Custom-World-heightmap-16bit`'i (köprüsüz; köprülü 16k zip'i eksik geldi). İnce ayrıntı ve derinlik
16k'dan; köprü yalnız tuvalde.

Köprüsüz dal: aynısı, yalnız Köprü Kıstağı (29,1-32,1°K, 29,7-27,3°B; 323 tuval hücresi) deniz seviyesinin 400 gri altına.

Sonuç (uret.py 0,25°, alan ağırlıklı; main / köprülü / köprüsüz): kara payı %6,3 / %6,3 / %6,3; kara yağışı 759 / 756 / 757 mm;
A 8,2 / 8,2 / 8,2; B 39,0 / 38,3 / 38,3; C 18,0 / 18,0 / 18,0; D 23,5 / 24,0 / 24,0; E 11,3 / 11,5 / 11,5; BS 25,5 / 25,3 / 25,3;
Cs 3,7 / 3,7 / 3,7; Cw 14,2 / 14,2 / 14,2. Bozkır poligonunda BS %34,2 / %31,1 / %31,1 (B 34,9 / 31,8 / 31,9). Ortak karada
sınıfı değişen %7,4 (köprülü), %7,5 (köprüsüz). 12/12 tutarlılık, 32/32 test. Köprü iklimi ölçülebilir değiştirmiyor.
Kaynak geçidi (aynı yöntem, tohum 41,7°K 4,8°D kaydırmasız): eşik yok, tohum 667 m, yol denize (35,6°K 0,1°D) hiç yükselmiyor
(main'de 987 m).
Deniz derinliği artık sahibin 16k'sından (`tektonik/derinlik.py`): ortalama 1.221 m, en derin 1.606 m, denizin %7,5'i sahanlık.
Ada kuralı düzeltildi (`su/ince_ag.py`): ada = 2,5 milyon km²'den küçük kara parçası; köprüsüzde güney kıtası (9,4 milyon km²)
ada sayılıyordu (kol 2.903 → 1.849; köprülü 1.839).
Tektonik: TEKTONIK.md "HİKÂYE GÜNCELLEMESİ 3" (Bird tablosu). `arazi-ana-4` dalı (16k'dan benim kurduğum tuval) bunun yerine geçti, kullanılmıyor.

### Arazi ayrıntısı: Seçenek A (4 Aralık, `arazi-ayrinti` dalı; 5 Aralık main'e birleşti, YAYINDA; sahibi: "bu iyi, kenarda dursun, buna A diyelim", sonra "maine al")
Sahibi: "zoom yapıldığında terrain detaylarını arttıracak bir şey… önce sadece araştır", sonra "deneyelim". Araştırma: gerçek ayrıntı
bitmiş (doku 0,033°, 16k 0,0284°); seçenekler çizim anında aşınma süzgeci, önceden üretilmiş nehirle tutarlı ayrıntı, yapay zekâ,
örnekle sentez; ilki önerildi ve yapıldı (CLAUDE.md §1 "Arazi ayrıntısı"). Python denemesinde (Mor, Kaynak; ölçek, güç, yön
yumuşatma, yükseklik farkı tarandı) seçilen: ölçek 0,3 (ilk kat ~21 km, 6 kat ~0,66 km'ye kadar), güç 0,22, yükseklik farkı 250 m.
Sahibi telefonda: "zoom yaptıkça donma artıyor", sonra "blurlu biraz… hareket ederken her dokunuşta sıfırdan çiziyor".
Düzeltildi (CLAUDE.md §1): tam çözünürlük, çift tampon, gösterilen ayrıntı haritayla birlikte kayar, şerit süresi ölçülerek.
Yazılımsal GPU'da en uzun kare 683 → 83 ms (ayrıntı kapalı 67-83). Telefonda yeniden bakılacak.
Sahibi telefonda: "bazı yerlerde çok bariz pikseller… pikselleşme olmasın". Düzeltildi (CLAUDE.md §1 "Pikselleşme"):
eğim ondalıklı yükseklikten, kübik örnekleme, Köppen sınırında komşu çoğunluğu. Yazılımsal GPU'da ana çizim ~83 → ~117-150 ms
(dallar atlanmıyor); telefonda akıcılığa yeniden bakılacak.
Ayrıca kadran hatası düzeltildi (katmana dokunup hemen başlığa basınca önceki katman geri açılıyordu; main'de de var, testte
3 koşuda 1 düşüyordu). Test 5 koşuda 5/5, 34/34.

Diğer seçenekler (sahibi: "diğer seçenekleri de denemek istiyorum"), yalnız PNG denemesi, uygulamada değil (`deney/ayrinti/`):
B akış gücü aşınması + nehir oyma (dallanan, nehirlere akan vadiler; ±105 m; kırpıntı başına ~40 s, bütün kara için önceden
üretilip döşeme olarak yüklenmeli), C klasik öğrenmeli regresyon (PyTorch kurulumu izin sisteminde reddedildi; ETOPO 30″
ile eğitildi, gerçek ayrıntının varyansının %45'ini açıklıyor; sonuç bulanık, ±50-90 m), D gerçek Dünya yamaları (ETOPO 30″,
~30 bin yama × 8 dönüşüm; gerçekçi ama zayıf doku, ±70-90 m; Mor'un 4-5 km'lik düzlükleri için Dünya'da az örnek).

### Ana arazi 8 ve tektonik paket 7 (4 Aralık, `arazi-ana-8` dalı; 4 Aralık main'e birleşti, YAYINDA)

Sahibin `atlas_ana_paket_8`'i: paket 7'ye ek olarak koyun kuzey kıyısı ve koy ile dar giriş arasındaki yarımada kıyı seti olarak
yükseltildi (doğudaki dağ sırası koyun kuzeyini dolanıp yarımadaya bağlanıyor); gerekçe paket 6-7'de iç kesime sızan nem. k5 kuralıyla
uygulandı. Paket 7'ye göre 2.392 tuval hücresi (tek bölge, merkezi 40,0°K 3,7°D): 1.915'i yükseldi, 478'i alçaldı, ortalama +184 m,
en çok +1.227 m; kıyı aynı. Kabartma görseli ve heightmap bloğu aynı; tektonik paket 7 öncekilerle aynı (yalnız `levha_haritasi.png`).

Sonuç (0,25°, alan ağırlıklı; paket 5 (main) / 6 / 7 / 8): kara yağışı 756 / 768 / 767 / 760 mm; B 38,3 / 37,5 / 37,5 / 38,6;
C 18,0 / 18,1 / 18,1 / 18,1; D 24,0 / 24,8 / 24,7 / 23,6; BS 25,3 / 24,4 / 24,5 / 25,5; A 8,2, E 11,5, Cs 3,7, Cw 14,2-14,3, kara
payı %6,3 hepsinde. Bozkır poligonunda BS %31,1 / %25,9 / %26,0 / %33,1 (B 31,8 / 26,7 / 27,0 / 34,3), bozkır biyomu %41 / %35 / %35 / %43,
bozkır sürüleri %39 / %33 / %33 / %41.
Yağış bandı (paket 6'nın 200 mm'den çok ıslattığı kara hücreleri, 38,4-42,9°K, 7,1°B-11,9°D, 348 hücre): poligon içindeki kısmı
(72 hücre) 278 / 729 / 711 / 300 mm, yani kıyı düzenlemesinden önceki düzeye döndü (+22 mm); poligon dışındaki kıyı kısmı
1.880 / 3.411 / 3.122 / 2.818 mm (yağış şimdi kıyı setinin denize bakan yüzüne düşüyor). Bütün poligon 444 / 475 / 474 / 436 mm;
poligon hücrelerinin %87'sinde paket 8 ile paket 5 farkı %10'dan az. Kaynak geçidi: eşik yok, tohum 667 m, çıkış 35,64°K 0,13°D.
12/12 tutarlılık, 34/34 test. Su: 1.861 kol, 46 göl, 84 delta.

### Ana arazi 7 ve tektonik paket 6 (4 Aralık, `arazi-ana-7` dalı, YAYINDA DEĞİL)

Sahibin `atlas_ana_paket_7`'si: paket 6'nın aynısı, yalnız koyun doğu kıyısındaki dağ seti korundu (yaklaşık 10 km sahil alçaldı).
k5 kuralıyla uygulandı (kural paket 6'da bit bit doğrulandı). Paket 6'ya göre 1.219 tuval hücresi yükseldi (35,3-41,8°K,
0,8-7,1°D; ortanca +32 m, en çok +624 m), alçalan yok, kıyı aynı. Main'e (paket 5) göre: 2.092 hücre, 1.835'i alçaldı, ortanca
−44 m. Kabartma görseli ve heightmap bloğu paket 6 ile aynı; tektonik paket 6 = paket 5 = paket 4 (yalnız `levha_haritasi.png`),
Bird tablosu değişmedi.

Sonuç (0,25°, alan ağırlıklı; main / paket 6 / paket 7): kara payı %6,3 / %6,3 / %6,3; kara yağışı 756 / 768 / 767 mm;
A 8,2 / 8,2 / 8,2; B 38,3 / 37,5 / 37,5; C 18,0 / 18,1 / 18,1; D 24,0 / 24,8 / 24,7; E 11,5 / 11,5 / 11,5; BS 25,3 / 24,4 / 24,5;
Cs 3,7 / 3,7 / 3,7; Cw 14,2 / 14,3 / 14,3. Bozkır poligonunda BS %31,1 / %25,9 / %26,0 (B 31,8 / 26,7 / 27,0), bozkır biyomu
%41 / %35 / %35, bozkır sürüleri %39 / %33 / %33. Dağ setinin korunması bozkırı geri getirmiyor: kaybı batıdaki vadi ve etek veriyor.
Kaynak geçidi: eşik yok, tohum 667 m, çıkış 35,64°K 0,13°D. 12/12 tutarlılık, 34/34 test. Su: 1.886 kol, 44 göl, 82 delta.

### Ana arazi 6 ve tektonik paket 5 (4 Aralık, `arazi-ana-6` dalı, YAYINDA DEĞİL)

Sahibin `atlas_ana_paket_6`'sı: iç denizin kuzey kıyısında, Kaynak'ın güney ucundan koyun doğu kıyısına kadar dağlar 40-70 km'lik
bir eteğe çevrildi, koy başından çanağa inen bir nehir vadisi açıldı. k5 kuralıyla uygulandı (tuval 57 satır kuzeye). Paket 5'e göre
fark tek bölgede (35,6-42,8°K, 8,3°B-6,9°D, merkezi 40,1°K 0,3°D): 2.760 tuval hücresi, 2.509'u alçaldı, ortanca −58 m, en çok
−1.662 m; kara/deniz sınırı DEĞİŞMEDİ (paketin "kıyı değişti" notu paket 4 çerçevesine göre), akıntılar aynı. Değişen hücrelerin
238'i bozkır poligonunun batı kenarında. Kabartma görseli paket 5'inkiyle aynı (etek ve vadi işlenmemiş; örtüşme 0,991); 16k
değişmedi, ince ayrıntı eski dağların izini taşıyor. Tektonik paket 5 paket 4 ile aynı (yalnız `levha_haritasi.png` yenilendi),
Bird tablosu değişmedi.

Sonuç (0,25°, alan ağırlıklı; main / arazi-ana-6): kara payı %6,3 / %6,3; kara yağışı 756 / 768 mm; A 8,2 / 8,2; B 38,3 / 37,5;
C 18,0 / 18,1; D 24,0 / 24,8; E 11,5 / 11,5; BS 25,3 / 24,4; Cs 3,7 / 3,7; Cw 14,2 / 14,3. Bozkır poligonunda BS %31,1 / %25,9
(B 31,8 / 26,7), bozkır biyomu %41 / %35, bozkır sürüleri %39 / %33 (yerini serin karışık orman ve ılıman orman alıyor).
Kaynak geçidi: eşik yok (paket 5'te de yoktu), tohum 667 m, yol denize (35,6°K 0,1°D) hiç yükselmiyor. 12/12 tutarlılık,
34/34 test. Su: 1.894 kol, 44 göl, 80 delta. Derinlik değişmedi (ortalama 1.221 m).

### Ölçüm aracı (4 Aralık, YAYINDA)
Dünyam ve Gerçek Dünya'da mesafe ve alan ölçümü: dokun ve sürükle, büyüteç, küre üstünde hesap, atlasa özgü sonuç kartı (profil, Köppen şeridi; alanda içindekiler). Ayrıntı CLAUDE.md §1 "Ölçüm". Test 34/34.

### Tarım araştırması (5 Aralık, `tarim-arastirma` dalı)
Sahibi: "Bizim dünyanın tarım hesaplaması üzerine çalışalım… etkilerin tamamını detaylı şekilde araştır, ilk görev
olarak bunu istiyorum." Yalnız araştırma, model değişmedi: `tarim/ARASTIRMA.md` (GAEZ v4 yöntem belgesi, Zabel vd.
2014 ve tek tek etkenler; mevcut modelle karşılaştırma tablosu; sahibinin vereceği kararlar: girdi düzeyi, gösterim,
yıllar arası değişkenlik vekili). Araştırırken görülen: CLAUDE.md §6 "Dünyanın kimliği" tablosu eskimiş; yayındaki
veri Dünya'nın gün uzunluğu (23,934 saat) ve eksen eğikliğiyle (23,44°) üretilmiş (`data/atlas.json` → `gezegen`,
künyede kara payı %6,3, kara kuşağı 65°K-2°G, en yüksek 5.440 m), tablo hâlâ 15 saat ve 28° diyor.

### Tarım: ekin modeli (5 Aralık, `tarim-ekin` dalı, main'e birleşti)
Sahibi araştırmadan sonra: "16-17. yy teknolojisi… En uygun ekin diye olsun. İkinci ve üçüncü de olsun. Yıllar arası
değişkenliğe çok gerek yok." Tarım katmanı baştan: 22 ekin (EcoCrop gereksinimleri, GAEZ v4'ün sadeleştirilmiş
yöntemi; `tarim/ekin.py`, `tarim/ekinler.py`), harita varsayılan olarak en uygun ekin (`tarim*_ekin.png`), seçenek
"Verimlilik" (puan); kartta ilk üç ekin, beş etken, ekim zamanı, yılda ürün, nadas. Gerçek Dünya sınaması
(`tarim/dunya_sina.py`, WorldClim 10′): 33 tarihsel noktanın 31'i; tutmayan And yaylası patatesi ve Meksika yaylası
mısırı (yayla çeşitleri yok). Dünyam'da en uygun ekin: buğday %23,5, patates %10, nohut %7, arpa %6,5, çeltik %4;
elverişsiz %26. Puan ölçeği değişti (GAEZ sınıfları; kara ortalaması 57 → 38). Ayrıntı `TARIM.md`. Test 36/36.
Kart verisi yarım çözünürlükte (telefonda ~27 MB; eskisi tam çözünürlükte ~65 MB). SW v21. Verimlilik kipinde balon "ekin · puan/100" yazar (sınıf adı değil; sahibi: "sayı varken bir de kelimeyle anlatmaya ihtiyaç yok").
Telefonda bakılacak: renkler ve kartın okunurluğu; sahibinin kararı: ürün ağırlıkları (tahıl 1, kök 0,95, ağaç 0,9,
baklagil ve lif 0,85; kaynak değil seçim), ekin listesi.

### Ekin modeli düzeltmeleri main'de (6 Aralık; sahibi: "Al Maine")
`gercek-dunya` dalındaki tarım düzeltmelerinin Dünyam kısmı main'e alındı (3 Aralık'taki gibi Gerçek Dünya atlası alınmadı):
`tarim/ekin.py`, `ekinler.py`, `tarim.py`, `dunya_sina.py`, `data/tarim*`, kart metni (`app.js`), `TARIM.md`; tanı ve
düzeltmeler `tarim/GERCEK_EKSIKLER.md` (sayılar gerçek Dünya'dan; gerçek Dünya katmanı `gercek-dunya` dalında). En uygun ekin =
uygunluk × değer × yılda hasat; değer 2010 hasat alanından koşullu logitle kestirildi. Toprakta ekin toleransı, patateste
gece sıcaklığı, derece-gün sınırları, çeltikte teras, sızma, set içi birikim, su altı pH. Gerçek Dünya'da ekin kimliği
%23 → %45. Dünyam: buğday %35, mısır %19, çeltik %10, yulaf %3, zeytin %2 (önce buğday %24, patates %10, nohut %7, arpa
%6,5); arpa %0,7'ye düştü (değer modern tercihten; bozkırın en uygun ekini artık buğday). Telefonda bakılacak.

### Birleşik yangın kuralı (8 Aralık, `yangin-kurali` dalı; sahibi: "Bu yangın olayını ekleyemez miyiz modele?", sonra "1 olsun")
Gerçek Dünya karşılaştırmasından (`gercek-bitki-hayvan` dalı, `gercek/README.md` → "Bitki ve hayvanlar") sonra: yangın kuralı
yalnız kışı soğuk ormanlardan bütün enlemlere genişledi (`bitki/bitki.py` yangin_maske, yangin_hedef, su_acigi; `BITKI.md`).
Orman hücresi nem oranı < 0,90, kurak mevsim su açığı yıllık PE'nin %25'inden derin, bir büyüme ayında P < PE/2 ve düzse yanar;
yerine tropik savan, açık orman ya da bozkır. Sabit −300 mm denendi, çanağı %44'ten %34'e indirdiği için oran seçildi.
Dünyam: ılık yaprak dökmeyen orman %7,2 → 3,5, kuru ağaçlık ve açık orman %4,4 → 8,1, tropik savan 6,9 → 7,4, mevsimsel orman
2,5 → 2,0; savan sürüleri %16,4 → 20,2, ılıman orman 18,7 → 15,3. Tuzak Çanağı aynı (bozkır %44, bozkır sürüleri %37).
Gerçek Dünya: biyom uyumu %48,2 → 48,8, topluluk %59,6 → 59,7. Test 36/36. Main'e girmedi.

### Bitki ve hayvan düzeltmeleri (8 Aralık, `bitki-duzeltme` dalı; `yangin-kurali` main'e birleşti)
Sahibi: "yangin-kurali'yi maine al. Sonra önceki konuya geri dön. Bitki ve hayvan şeylerini düzeltme işine". Gerçek Dünya
analizinde önerilen iki bitki düzeltmesi (tropik ormanlar nem oranıyla; sıcak çöl yalnız BWh, `BITKI.md`) ve GLWD v2 ile sınanan
yeni sulak alan kuralı (`HAYVAN.md`). Gerçek Dünya: biyom uyumu %48,8 → 54,1 (kappa 0,50), topluluk 59,6, sulak alan GLWD
örtüşmesi %10 → 17. Dünyam: yağmur ormanı 0,5 → 2,5, sıcak çöl 6,9 → 4,1, soğuk çöl 12,8 → 15,6, sulak alan 6,6 → 5,6; çanak
bozkır %44, bozkır sürüleri %38. Test 36/36. Karar bekleyen: zenginlik sınıf eşikleri (gerçek Dünya'ya ayarlanırsa Dünyam'da
yüksek sınıflar %19 → %1). Main'e girmedi.

### İnce yağış yaşam katmanlarında (8 Aralık, `ince-yasam` dalı, `bitki-duzeltme`'nin üstünde; sahibi: "İnce yağışı yaşam katmanlarına ver, düzelt")
Bitki, toprak, tarım ve hayvan katmanları Yağış ve Köppen'in ince yağışını (`doku._yagis_carpan`) ve piksel başına su dengesini
kullanıyor (`yasam/ince.py`; `BITKI.md` → "İnce yağış"). `buzul/iklim_kos.py` önbelleğe aylık rüzgârı da yazıyor (U, V;
0,25° yeniden koşuldu, T ve P bit bit aynı). Biyomu değişen kara %3,8, sınır pikseli payı %4,6 → %6,9 (Köppen %5,6); paylar ve
Tuzak Çanağı değişmedi (bozkır %44, bozkır sürüleri %38). Veri görselleri 9,6 → 12,9 MB (çoğu kartın boşta yüklenen veri
görselleri). Test 36/36. Main'e girmedi; birleşirse `bitki-duzeltme` de gelir.

### Kaya illeri 4. sürüm (8 Aralık, `kaya-illeri` dalı; sahibi: "kaya yerleşimi işine geri dönelim artık")
`gorunum/` (araştırma, kaya illeri, yer şekli, toprak kalınlığı) `gorunum-arastirma` dalından main'in üstüne alındı. Kaya illeri
4. sürüm: Mor ve Sarı Sıradağları ekseni tektonik modelin çarpışma sınırından, yarık kenarları kıyı şeridi, Ulu Dağlar eşiği
düşük, alüvyon debiyle (%9,2 → %2,5), ikinci kaya şeritleri dağ çizgilerine paralel. Doğu Yay Dağları'nda tektonik model ile
hikâye çelişiyor (kuşak denizde, dağlar karada). Uygulamaya girmedi. Ayrıntı `gorunum/ARASTIRMA.md` → "Kaya illeri taslağı".

### Ön yay kuralı (8 Aralık, `tektonik-dogu-yay` dalı, `kaya-illeri`'nden; sahibi: "Dağlar karada kalsın, tektonik modeli düzelt")
Sahibin levha görüntüsünde Doğu Hendeği kıyıdan 300-720 km açıktaydı, volkan kuşağı denize düşüyordu. `tektonik/levhalar.py`
artık her kıta-okyanus dalma çiftinde hendeği üst levhanın kıyısından ~100 km'ye çeker (gerçek hendekler 80-200 km; kural
gezegen çapında). Doğu Hendeği kuşağı karada, yarımadanın doğu kıyısı boyunca. Bedeli: Doğu Dil / Doğu Okyanusu sınırında
Bird SUB %100 → %74, Ada Hendeği %79 → %64. Yeniden koşulanlar: tektonik zinciri (`levhalar`, `ozet`, `harita`, `uygulama`;
derinlik 16k'dan, değişmedi), toprak (Andosol %0,4 → %1,8), tarım, hayvan, kaya illeri (Doğu Yay Dağları kuşağı izler;
volkan yayı kayası %2,0 → %2,7), toprak kalınlığı. Ayrıntı `TEKTONIK.md` → "Ön yay kuralı". 8 Aralık'ta main'e girdi.

### Kaya katmanı uygulamada (8 Aralık, `kaya-uygulama` dalı; sahibi: "Kaya illerini uygulamaya koyalım")
Kadranda Yeryüzü > Kaya: 15 kaya grubu, il sınırları koyu ince çizgi. `gorunum/kaya_taslak.py` artık `data/kaya.png`,
`kaya_veri.png`, `kaya.json` da yazar (kaba 0,066° haritası sınıf göstergeleri çift doğrusal büyütülüp en ağırı seçilerek
0,033°'ye; kare basamak yok). Balonda grup ve il; kartın Yeryüzü bölümünde Kaya satırı (grup açıklaması, Dünya örneği, ilin
hikâyesi, içindeki ikinci kayalar). Veri ~0,5 MB. `sw.js` v23. Test 38/38 (Kaya katmanı GL dokusu, balon, kart satırı).
Grup adları yalnız kaya adı (sahibi: "bir standart belirle"; ör. "Volkan yayı" → "Andezit ve tüf", "Genç kıvrım kuşağı" → "Fliş"),
ortam kartta ayrı satırda. Mermer grubu eklendi (`mermer` dalı; sahibi: "Bizde mermer hiç yok gibi"): yaşlı dağ ilinin
kireçtaşı mermere döner, karanın %0,3'ü (Mor çekirdeği, Köprü, Mavi). Gerçek Dünya'yla son karşılaştırmada gevşek çökel
(%2,5), kristalin (%40) ve bazik (%9,7) gerçek kıtaların aralığı dışındaydı: gerçek Dünya'da ayarlanmış gevşek örtü kuralı
(`gorunum/gevsek_ayar.py`) eklendi, şimdi %36 / %30 / %3,6 (Afrika'ya benzer); Tuzak Çanağı'nın %70'i örtülü, bazalt kartta
"örtünün altında". Örtü haritada ana kayayı gizlediği için (sahibi) Kaya katmanı iki harita: varsayılan Ana kaya (örtüsüz),
seçenekle Yüzey (`kaya_yuzey.png`); `sw.js` v24, test 39/39. Sonra (sahibi: "çok kaba, özellikle zoom yapınca") ikinci kayalar
ve örtü ince ızgarada, paletli katmanlar yakında sınıf seçimiyle (`katSec`); kristalin %33 (Afrika %28,5 üstü). Ayrıntı `gorunum/ARASTIRMA.md`. Bilinen: kaya haritası taslak; il sınırları Dijkstra yayılımından, 0,066°'de basamaklı. Main'e girmedi.

#### Gerçek Dünya: ekin modeli (5 Aralık, `gercek-dunya`; sahibi: "Gerçek dünyaya da uygula bunu")
Tarım katmanı Dünyam'daki ekin modeline geçti: en uygun ekin haritası (varsayılan) ve Verimlilik, kartta ilk üç ekin ve beş
etken, balonda "ekin · puan/100". `gercek/uret/tarim_ekin.py` (z3, ~14 dk); `tarim/ekin.py` artık toprak özellik tablosunu
parametre alır (Dünyam'da sonuç aynı, Dünya sınaması 31/33). Eski puan döşemeleri (`tar`, `tary`, `tarv`) silindi; `tara`
(toprak türü) ve `tarim.json` (toprak adları) eski `tarim.py`'den kalıyor. Ayarsız yeni model, ayarlı eski modelle aynı düzeyde
(gözlem Pearson 0,46 / 0,42, GAEZ yağmurla 0,76 / 0,82). Kart verisi 53 MB (iki su seçeneği; dokunuşta iki döşeme, ~0,5 MB).
Kusurlar ve sayılar `gercek/README.md` → "Tarım katmanı". Test 46/46. Dünyam kartında "ekim sonunda ekilir" (Ekim ayı mı,
ekme mi belirsiz) → "ekim ayının sonunda ekilir"; bu düzeltme main'e bu dal birleşince gelir.

#### Ekin modelinin gerçek Dünya'daki eksikleri (5 Aralık, `gercek-dunya`; sahibi: "ne gibi eksikleri ortaya çıktı onu bul araştır")
Yalnız tanı, model değişmedi: `tarim/GERCEK_EKSIKLER.md`. 840 bin hücrelik örneklem; GAEZ v4 düşük girdi (ekin bazında, 20 ekin)
ve 2010 hasat alanıyla. Toplam elverişlilik iyi (GAEZ düşük girdi Spearman 0,79, gözlem Pearson 0,46), ekin kimliği zayıf:
gözlenen baskın ekin bizim ilk üçümüzde %49, birincimiz %23; ilk iki ekin ekilebilir alanın %73'ünde 3 puan içinde. Başlıca
nedenler: sıralama verime değil uygunluğa göre; toprak puanı ekinden bağımsız (manyok, yam, darı; Calcisol tahılı); gece
sıcaklığı yalnız don için (tropik ovada patates); ova çeltiğinin akış suyu ve teras yok; sulama yalnız ana nehirler; ekin
coğrafyası 1600'e göre değil. Öncelik tablosu belgede; 1-4 ve 6 Dünyam'ı da değiştirir, sahibinin onayı beklenir.

#### Ekin modeli düzeltmeleri (6 Aralık, `gercek-dunya`; sahibi: "Tamam düzeltmeleri yap")
`tarim/GERCEK_EKSIKLER.md` → "Düzeltmeler". En uygun ekin = uygunluk × değer × yılda hasat; değer 2010 hasat alanından
koşullu logitle kestirildi (blok çapraz doğrulama), karekökü alındı; kalori verimiyle sıralama denenip elendi (%12). Toprakta
ekin toleransı, patateste gece sıcaklığı, derece-gün sınırları, çeltikte teras + sızma + set içi birikim + su altı pH; gerçek
Dünya'ya HID 1900 sulama. Gerçek Dünya: ekin kimliği %23 → %45, ilk üç %49 → %68; toplam uyum hafif geriledi (gözlem
Pearson 0,46 → 0,43). Dünyam haritası da değişti: buğday %35, mısır %19, çeltik %10 (önce buğday %24, patates %10, nohut
%7, arpa %6,5); arpa %0,7'ye düştü (değer modern tercihten). Main'e girmedi; Dünyam verisi bu dalda. Test 46/46.

#### Gerçek Dünya'ya bitki ve hayvanlar (8 Aralık, `gercek-bitki-hayvan` dalı, `gercek-olcek`ten; sahibi: "Bitki ve hayvan katmanını gerçek dünyaya ekleyelim… Sonra karşılaştırma yapalım")
Gerçek Dünya atlasına iki katman: Bitki örtüsü ve Hayvanlar (Topluluklar / Tür zenginliği), ikisinde Gözlem / Model seçimi; kartın
Yaşam bölümünde üç satır, gözlem ve model yan yana. Gözlem: Ramankutty ve Foley 1999 (potansiyel bitki örtüsü), RESOLVE 2017
(ekobölgeler), Jenkins vd. 2013 (memeli, kuş, kurbağa tür sayısı); Dünyam'ın sınıflarına çevrildi. Model: Dünyam'ın bitki/hayvan
kodu WorldClim ve ETOPO ile. Sonuç (alan ağırlıklı, buzsuz kara): biyom %48 aynı (kappa 0,44), orman/açık/çöl/tundra %75;
topluluk %60 (RESOLVE'a model %63, RF'den türetilen gözlem %61 uyuyor); tür zenginliği Spearman 0,86. Başlıca farklar: yağmur
ormanı az (BIOME1'in α 0,80-0,95 örtüşmesi mevsimsel orman veriyor), tayga fazla (RF'nin kuzey karışık ormanı), ılık yaprak
dökmeyen orman fazla (Pampa, ABD güneydoğusu); zenginlikte AET tek başına formül kadar iyi. Model değiştirilmedi. Ayrıntı
`gercek/README.md` → "Bitki ve hayvanlar", görseller `gercek/kiyas/`. Test geçti (hızlı yakınlaşma denetimi bir koşuda 65/60
istekle düştü, tekrarında 10; zamanlamaya bağlı). Main'e girmedi.

## 2. Geçersiz tektonik hikâye (26 Eylül; 23 Kasım'da yeni hikâyeyle geçersiz)

### 1. Büyük Çarpışma (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

**Karar (sahip):** Duvar (3) ve çevresindeki dağlar, platolar, havzalar
(1, 2, 9 dahil) tek bir çarpışmanın ürünü: güneydoğudaki blok (sahibin
çizdiği alan; boylam ~0..33, enlem ~−2..33) kuzeydeki ana karaya çarptı.
Himalaya-Tibet benzeri, ama kuşak daha uzun.

**Ölçüler (0.1 derece):**
- Blok ~8,9 milyon km² (Hindistan'ın ~2 katı); ana kara ~37 milyon km².
- Blok Duvar'a boylam 7,6..33,1 arasında değiyor (~2.200 km).
- Duvar'ın 3000 m üstü kuşağı boylam −36,8..39,7 (~6.500 km).

**Seçilen yol A: tek sınır, iki davranış.**
- Doğuda (7,6..33) kıta çarpışması: dikiş hattı Duvar'ın güney eteğinde.
- Batıda (−37..7,6) okyanus tabanı hâlâ Duvar'ın altına dalıyor; Duvar'ın
  batı bölümü dalmayla yükselmiş (And tipi). İç deniz o okyanusun kalıntısı
  ve daralıyor; batı Duvar'ın güney yamacında volkan ve deprem beklenir.
  Asya benzeri: Hindistan ortada çarptı, Sumatra/Cava'da dalma sürüyor.
- Uzak etki (Tanrı Dağları/Altay benzeri): 9 (~900 km kuzey), 2 (~1.800 km).
- 1: bloğun kuzeybatı köşesinin kıvrım düğümü (Pamir benzeri); kuzey-güney
  uzanımı ve dünyanın en yüksek noktası (7.000 m) bununla açıklanır.
- Plato çanağı: kıvrılmamış sert eski blok (Tarım benzeri), çevresinde
  dağlar yükseldi; ortasının düz kalması bozkır isteğiyle uyumlu.
- Duvar'ın dibindeki alçak ova (bloğun kuzeyi): önülke havzası (Ganj ovası
  benzeri); Duvar'dan inen nehirler buraya döküldü.
- İç denizdeki takımadalar: dalma zonuna taşınan küçük kıta parçaları,
  "sıradaki çarpışma" (henüz karar değil, yalnız okuma).
- Elenen yol B (blok batıdan doğuya sürtünerek geldi, iç deniz arkasında
  açıldı): bloğun batı kıyısı iç denizin karşı kıyısına oturmuyor.

**Bu olayın DIŞINDA:** 5 (kuzeybatı yayı), güneybatı bloğu (4, 6, 10),
bloğun kendi dağları (7, 8, 11) ayrı ele alınacak.

**Küçük uyumsuzluk:** Duvar'ın iki yamacı eşit dik (asimetri 1,0);
Himalaya'da çarpan kıtaya bakan güney yamaç diktir. Arazinin elle
çizilmesinden; istenirse güney yamaç dikleştirilir.

### 2. Alt kıta: Anadolu benzeri kolaj (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

**Sahibin tasarımı:** blok Anadolu örnek alınarak çizildi; doğu ve batı
kıyısına paralel sıralar, arada platolar, havzalar, vadiler.
**Adlandırma (sahip):** 7 = doğu kıyısı sırası (ölçümdeki 7 ve 8 aynı
sıra), 8 = batı kıyısı sıraları, 11 = ortadaki eski kuşak.

**Ölçüler (1400 m eşik):**
- 7: ~2.370 km, 5.892 m, pürüz 502 (genç, etkin).
- 8: 160-430 km'lik kısa dik parçalar, pürüz 700-1000, en yüksek 5.594 m;
  aralarında denize açılan vadiler.
- 11 ve çevresi: 1.555 km, yalnız 3.488 m, pürüz 227 (eski, aşınmış).
- Bloğun %56'sı 900 m altında (ova ve havza).

**Hikâye (dört aşama):**
1. Eski kaynaşma: blok iki küçük kıtaydı; aradaki okyanus kapandı, 11 o
   dikişte yükseldi (Kırşehir kütlesi / İzmir-Ankara kenedi benzeri).
2. Doğu kenarı: blok kuzeye yürürken doğu kenarının altına okyanus daldı,
   7 yükseldi. 7'nin doğusundaki kapalı körfez **Karadeniz benzeri** yay
   ardı havzası: dalmanın arkasında kabuk gerilip açıldı (sahip seçti).
3. Batı kenarı gerilmesi (sahip onayladı): iç denizin Duvar altına dalan
   levhası geri çekildikçe bloğun batı kıyısı gerildi; 8 kısa dağlara ve
   denize açılan çöküntü vadilerine bölündü (Ege / Batı Anadolu benzeri).
   Sonuç: verimli vadiler, sıcak su kaynakları, depremler. İç denizdeki
   takımadalar Ege adaları karşılığı.
4. Büyük Çarpışma: blok Duvar'a dayandı; kuzeyi önülke havzası, iç kısım
   sıkışıp kabardı; kapalı havzalar tuzlu göl adayı (Tuz Gölü benzeri).

**Büyük yanal fay (sahip ekledi):** Kuzey Anadolu Fayı benzeri. Bloğun
yaylalarının kuzey kenarı boyunca, önülke ovasıyla yayla arasında,
doğudaki körfezden batı kıyısına kabaca doğu-batı uzanır. Sağ yönlü:
fayın güneyi batıya, serbest kenara (geri çekilen iç deniz levhasına)
kaçar; kuzeyi Duvar'a bağlı kalır. Büyük deprem hattı.

### 3. Yarımada ve 4: İtalya-Alpler benzeri (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

Sahibin tasarımı: güneybatı bloğunun doğusundaki yarımada İtalya'dan
esinli, omurgasında Apenin benzeri sıra; batıdaki kıtaya (güneybatı
bloğu) çarparak 4'ü (Alpler benzeri yay, arası vadili) yükseltti; ikisinin
arasında Po ovası benzeri ova.

**Ölçüler:** yarımada 1,58 milyon km² (İtalya'nın ~5 katı), omurga ~1.560 km,
en yüksek 5.143 m, karanın %3'ü 1.500 m üstü (ince omurga). Ova 0,53 milyon
km², ort. 640 m, 4'ün iç bükeyinde. 4: 1,07 milyon km², 6.706 m; ovaya bakan
iç yamaç dış yamaçtan biraz dik (0,91° / 0,83°), gerçek Alpler gibi.

**Seçilen yol (a):** yarımada alt kıtanın batıya uzanan çıkıntısıydı
(Adriyatik levhasının Afrika çıkıntısı olması gibi). Alt kıta kuzeye
yürürken saat yönünün tersine biraz döndü, çıkıntı batıya savrulup
güneybatı bloğuna çarptı ve 4'ü yükseltti. Yarımadanın doğu ucu alt
kıtanın güneybatı köşesine dar bir boğazla hâlâ değiyor.

**Dünyam'ın Akdeniz'i:** iç denizin güneyi genel yakınlaşma içinde geri
çekilen levhaların açtığı gerilme havzalarıdır: alt kıtanın batı kıyısı
(Ege), yarımadanın kuzeyindeki iç bükey körfez (Tiren benzeri).

**Sonraya:** Alp tipi büyük buzul gölleri için buzul çağı geçmişi gerekir
(4 ~11°K'de); tektonikten sonra ayrı karar.

### 4. 10 ve 6: batıdan gelen devasa çarpışma (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

Sahibin tasarımı: çizdiği güneybatı kıyı kuşağının tamamı tek bir devasa
çarpışma; içindeki düzlük onun platosu; çarpan batıdaki okyanus levhası,
güneybatıdaki düz yarımada o levhanın su üstündeki kısmı. Örnek And Dağları.

**Ölçüler:** kuşak 5,19 milyon km², en yüksek 5.924 m (6). Plato 10: 0,59
milyon km², ort. 2.278 m, eğim 0,12° (Altiplano benzeri, daha alçak ve
büyük). Güneybatı düz yarımada: 1,13 milyon km², ort. 156 m, en yüksek
712 m. 6: küçük ama en dik ve keskin yer (eğim 1,24°), genç ve etkin.

**Düzeltme (kabul edildi):** okyanus kabuğu 1,1 milyon km²'lik düz kara
olarak su üstüne çıkmaz; yarımada okyanus levhasının taşıdığı hafif bir
küçük kıta (Zelandia benzeri).

**Hikâye:**
1. And dönemi: batı okyanus levhası güneybatı bloğunun altına daldı,
   kıyıda volkanlı dağ kuşağı yükseldi.
2. Küçük kıta dalma hattına geldi, batamadı; ön kısmı bloğun altına
   sokulup kabuğu iki kat kalınlaştırdı, plato 10 kabardı (Tibet
   mekanizması). And gibi başlayıp Himalaya gibi biten çarpışma.
3. Bugün: batmayan artık güneybatı düz yarımada; çarpışma en son 6'da
   sürüyor; kuşağın geri kalanında volkanlar sönmüş.

Güneybatı bloğu doğudan (4) ve batıdan (bu çarpışma) sıkışan bir kıta.
Tuz düzlüğü / Titikaka benzeri göl istenirse plato ortasına sığ çanak
açmak gerekir (plato yüzeyi şu an dışarı akıyor); arazi kararı, sonraya.

### 5. 5 ve daire içi: İber Yarımadası benzeri (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

Sahibin tasarımı: 5 klasik alt kıta / üst kıta çarpışması; güneyindeki
yükseltiler eski çarpışmaların kalıntısı; bölge İber Yarımadası'ndan esinli.

**Ölçüler:** daire içi 3,24 milyon km² (İber ~0,58), ort. 535 m, %16'sı
700 m üstü, eğim 0,10°, pürüz 43: geniş, düz, eski yayla (Meseta
benzeri). 900 m'yi geçen tek grup 5'in eteği; eski dağlar aşınıp alçak
kabartılara dönmüş (Varisken kalıntısı benzeri). 5: 6.563 m, pürüz 626,
eğim 1,26°, yamaçlar eşit; genç (Pireneler benzeri, ~2.390 km).

**Hikâye:** daire içi çok eski dağlarıyla ayrı bir kıta parçasıydı; dağları
aşındı. Blok kuzeye yürüyüp ana karaya çarptı, 5 dikişte yükseldi.
Biskay Körfezi benzeri dönme EKLENMEDİ: iç denizin batı ucu okyanus
kalıntısı olarak kalıyor (bölüm 1, yol A).

**Omurga:** 5, Duvar, 4 ve 6 genç; güneydeki bütün parçalar (İber benzeri
blok, alt kıta, İtalya benzeri yarımada, batıdaki küçük kıta) aynı kuzeye
yakınlaşmanın içinde. Tetis kapanışının Dünyam karşılığı.

### 6. İç denizdeki takımadalar: Yunanistan-Ege benzeri (KARARLAŞTI, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

Sahibin tasarımı: Yunanistan'dan esinli, dağlık, iç denizin batıya yakın
ortasında.

**Ölçüler:** 1,17 milyon km², 8 ada, en büyüğü karanın %87'si (ana ada ve
küçükler). Boylam −20..−4, enlem 19..30. Kuzey kenarı kuzeye yay çiziyor,
güneye parmaklar uzanıyor (Mora, Halkidiki benzeri). Ort. 501 m, %12'si
1.000 m üstü; en yüksek 6.443 m (büyük volkan). Doğu ucu ile alt kıtanın
batı kıyısı arası ~260 km deniz.

**Hikâye:** iç deniz levhası geri çekildikçe dalma hattı güneye kaydı;
kenardan koparılan kabuk şeridi güneye çekilip gerildi, adalara bölündü.
Dalma hattı takımadanın güney açığında; adaların güneyinde volkan yayı
(Santorini benzeri), en büyüğü 6.443 m. Takımada ile alt kıtanın batı
kıyısı arasındaki deniz Ege'nin karşılığı; bölüm 2'deki batı kıyısı
gerilmesiyle birlikte iki yanlı Ege.

**Bölüm 1, yol A'ya düzeltme:** batıda okyanus Duvar'ın altına değil,
takımadanın altına dalar; takımada ile Duvar arasındaki deniz, geri
çekilmenin arkasında açılan gerilme havzasıdır.

### 7. Kuzeydoğu kaçış bloğu (sahip ekledi, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

**Sahip:** 9, 3 ve 2 arasına bir levha daha; ayrıntıyı Claude belirler.
**Ölçüler:** ~5,1 milyon km², ort. 1.567 m, %43'ü 1.500 m üstü, %42'si
700-1.500 m arası yayla; en yüksek 6.760 m (2).
**Hikâye (Claude; sahip ayrıntıyı bıraktı, kesin):** büyük çarpışmanın basıncı
kuzeydoğu bloğunu doğuya, açık okyanusa doğru sıkıştırıp itti (Hindistan
çarpışmasının Güney Çin ve Çinhindi'ni doğuya itmesi gibi, kaçış
tektoniği). Batı sınırı 9: plato bloğunun ittiği bindirme kuşağı. Kuzey
sınırı 2 boyunca sol yanal, güney sınırı Duvar'ın kuzey eteği boyunca
sağ yanal faylar. Dağlık ve yüksek olması sınırlarının hepsinin etkin
olmasından.

### 8. Bölüm 2'ye geometri düzeltmesi (Claude, 26 Eylül) — GEÇERSİZ (23 Kasım, yeni hikâye)

Bölüm 2'de "7'nin doğusundaki körfez dalmanın arkasında açıldı" yazıyordu;
bu sıra ters: yay ardı havzası çukurun öbür tarafında açılır. Doğru sıra
(doğudan batıya): doğu dalma çukuru (doğudaki yarımadanın açığında) →
doğudaki yarımada (etkin volkan yayı) → Karadeniz benzeri körfez (yay ardı
havzası) → 7 (aynı dalmanın körfez açılmadan önce yükselttiği eski kenar).
Körfez açılırken yarımadayı 7'den kopardı (Japon Denizi'nin Japonya'yı
Asya'dan koparması gibi; Batı Karadeniz de benzer biçimde açıldı).

### Levha haritası (ilk sürüm, yerini aşağıdaki modele bıraktı) — GEÇERSİZ (23 Kasım, yeni hikâye)

`tektonik/levha_haritasi.png`, üreten betik `tektonik/harita.py` (çizgiler
araziden ölçülür, adlar elle). Levhalar: Kuzey, Kuzeydoğu kaçış bloğu,
İber bloğu, Güneybatı bloğu, Yarımada, Alt kıta, Ege, Küçük kıta (batı
okyanusu levhasının üstünde), Batı okyanusu, Doğu okyanusu, İç deniz.
Okyanus ortası sırtları çizilmedi: okyanus tabanı verisi yok, karar sahibin.


## 3. Eski tarım modeli (1 Ekim - 4 Aralık)

### Eski model (1 Ekim - 4 Aralık, artık kullanılmıyor)

Sahibinin sorusu ("verimlilik yalnız toprak türüyle belirlenmez") buradan cevaplanır. Yaşanabilirlikteki
gıda etkeninde toprak yalnız bir çarpandı; burada tarımın kendi dört etkeni var. Alan ağırlıklı yüzdeler.

#### Etkenler (her biri 0-1)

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

#### Dağılım (kara, alan ağırlıklı)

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

#### Dünya sağlaması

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

#### Düzeltmeler (1 Ekim)

- **Yakutsk 32 → 14:** kalıcı donmuş toprak ısı etkenine eklendi (yıllık ortalama −1 °C'de başlar,
  −9 °C'de %70 kesinti). Sıcak yaz GDD'yi doldursa da kök bölgesi ve drenaj kısıtlı.
- **Amazon 65 → 54, Yunnan 71 → 60:** toprak eşlemesi 0-0.8 yerine 0.05-0.9; yıkanmış tropik toprak
  (Acrisol, Ferralsol) daha belirgin sınırlıyor, Çernozem ve Luvisol değişmedi.

Düzeltilemeyen, kapsam dışı: gübre, makine, ekin türü ve yılda ürün sayısı modelde yok. Burada yalnız doğal elverişlilik var, gerçek verim değil.

#### İnce ızgara (2 Aralık)

Çıktı artık harita dokusunun ~0,033° ızgarasında (`yasam/ince.py`): sıcaklık ince yükseklikle, yağış ve nem ara değerle; komşuluk maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür. Kaba ızgaradaki sınıf yine hesaplanır ve paylar "(kaba)" olarak yanında basılır.

Tarım haritası 2 Aralık'tan beri sürekli puandır: `tarim.png` paletli, indeks = puan + 1, renkler viridis (sahibi seçti); sınıflar kart ve lejant payları için duruyor.

## 4. Yaşanabilirlik katmanı (1 Ekim - 2 Aralık; sahibi: "bu katmanı tamamen kaldıralım")


**2 Aralık: katman uygulamadan kaldırıldı** (sahibi: "bunu boşver, bu katmanı tamamen kaldıralım"). Gerçek Dünya'ya uygulanan sürüm (`gercek-yasam` dalı, birleşmedi) GHS-POP 2020 nüfusuyla sınandı: eğim eğrisi (40-300 m / 9.7 km) gerçek arazide 1.2 milyar kişinin yaşadığı hücreyi "yaşanmaz" yapıyordu; düzeltmeden sonra da yaşanmaz sınıfta 514 milyon kişi kaldı (su erişimi yalnız nehirden, en sıcak ay 33-40 °C sınırı). `data/yasam*` silindi. `yasam/yasam.py` duruyor: Tarım ve Hayvanlar üreticileri `ss`, `TOPRAK_VERIM`, `su_agirligi` ve Dünya örneklerini oradan alır. Aşağısı kaldırılmadan önceki belge.

Yerleşik yaşam (bitki, hayvan ve insan) için çok etkenli endeks, 0-100. Üretici
`yasam/yasam.py` (~1 dk), çıktı `data/yasam.png` (geniş, yumuşak nehir çevresi,
varsayılan) ve `yasam_dar.png` (nehrin hemen yanı), her ikisi için `*_veri.png`,
`yasam.json`. Uygulamada Arazi sekmesi → **Yaşanabilirlik**; kartta sınıf, puan,
zayıf ve iyi yönler. Çizim yolu bitki örtüsü ve toprakla aynı (`BITKI.md`).

**Veri iş akışı (veri.yml) bunu üretmez.** Bağımlılıklar: `bitki/_bitki.npz`,
`toprak/_toprak.npz` (`toprak/toprak.py` yazar), `su/_akim.npz`, `su/_su.npz`,
`data/su.json`, `data/tektonik.json`. İklim değişirse sıra: bitki, toprak, yasam.

### Neden baştan (1 Ekim, sahibi)

İlk sürüm yalnız net birincil üretime (Miami/Lieth NPP) bakıyordu. Bu dünya
ılık ve nemli olduğu için NPP tavana yapışıyor, ilk sürümde karanın %52'si en
üst iki sınıftaydı: "sanki bütün dünya mükemmel ötesi yaşanabilir". Sahibi
etken listesini verdi (arazi, iklim, yağış, sıcaklık, suya ve denize erişim,
mevsimsel değişim, insan yaşamı için alan); NPP artık yalnız gıda etkeninin bir
parçası.

### Etkenler (her biri 0-1)

| # | etken | ağırlık | ne bakıyor |
|---|---|---|---|
| 0 | Sıcaklık | 3 | yıllık ortalama (nüfus yoğunluğu ~11-15 °C'de ana tepe, ~20-25 °C'de daha küçük ikinci tepe, çoğunlukla Hint muson bölgesi: Xu vd. 2020, PNAS; Gauss, 13 °C σ 12 ve 0.8 × 22.5 °C σ 5.5), en soğuk ay (0 at −40 °C, 1 at −12 °C), en sıcak ay (1 at 33 °C, 0 at 40 °C); üçünün en zayıfı |
| 1 | Su | 3 | nem oranı AET/PE (0.10 → 0, 0.60 → 1), nehir ve göl erişimi (aşağıda), aşırı yağış (> 2500 mm/yıl yarıya kadar ceza) |
| 2 | Gıda | 2 | Miami NPP (100 → 0, 900 g/m²/yıl → 1) ve büyüme sezonu GDD5 (400 → 0, 1700 → 1); küçük olan, çarpı (0.4 + 0.6 × toprak) |
| 3 | Mevsimsellik | 1.5 | yıllık sıcaklık aralığı (25 K → 1, 60 K → 0), kurak ay sayısı (P < 25 mm ve T > 5 °C; 3 → 1, 10 → 0), yağışın en yağışlı 3 aya yığılması (pay 0.50 → 1, 0.95 → 0, musonu cezalandırır); üçünün geometrik ortalaması. Kurak ay ve yığılma cezası nehir erişimiyle (w) azalır: sulanan yerde yağışın zamanı önemsiz |
| 4 | Arazi | 1.5 | yumuşatılmış eğim (40 m/hücre → 1, 300 → 0, `toprak/toprak.py` ile aynı yöntem) × yükseklik (2000 m → 1, 5000 m → 0; kalıcı yerleşim ~5100 m'de biter, 5400 m üstünde oksijen yetmez) |
| 5 | Toprak | 0 (gıdanın içinde) | WRB türünün tarımsal verimlilik sırası (Chernozem 1.0, Fluvisol 0.95, Kastanozem 0.85, Luvisol ve Andosol 0.8, Cambisol 0.7, Lixisol 0.55, Acrisol 0.45, Ferralsol 0.4, Podzol 0.35, Calcisol 0.3, Leptosol 0.2, Cryosol 0.15, Solonchak 0.1); yargıdır, ölçüm değil |
| 6 | Deniz | 0.5 | kıyıya uzaklık: 0.6 + 0.4 exp(−d/400 km) (balık, ticaret, ılımanlık; zorunlu değil, bonus) |
| 7 | Tehlike | 1 | çarpışma, dalma ve dönüşüm levha sınırı çevresi ~40 km (deprem, −0.15) ve volkan kuşağı (−0.30); en çok 0.6'ya iner |
| 8 | Hastalık | 2 | sivrisinek kaynaklı hastalık (sıtma) mevsimi: aylık ortalama 18-32 °C (18-22 ve 32-40 °C arası geçiş) ve yağış ≥ 80 mm (0-80 arası geçiş) olan bulanık ay sayısı (MARA/ARMA, Craig, Snow ve le Sueur 1999, Parasitology Today); 1 ay → 1, 7 ay → 0.5. Kış minimumu ve ardışıklık koşulu sadeleştirildi |
| 9 | Taşkın | 0.5 | büyük nehrin taşkın ovası: en yakın nehir hücresinden yükseklik (HAND benzeri; 3 m → tam, 25 m → yok), debi sınıfına göre ova genişliği (3, 6, 12 hücre) ve ağırlık (0.4, 0.7, 1), eğim, yağışın en yağışlı 3 aya yığılması; alçak kıyı (denize 2 hücre, 2-15 m: fırtına kabarması, delta). Etken = 1 − 0.35 × risk |
| 10 | Alan | çarpan | çevredeki ~50 km'de elverişli (≥ 0.5) kara payı: dar bir şerit ya da vadi 0.7, geniş ova 1.0 ("insan yaşamı için yeterli alan var mı") |

**Birleşim:** etkenlerin ağırlıklı geometrik ortalaması (bir etken 0 ise sonuç 0:
telafi edilemez), çarpı kritik dört etkenin (sıcaklık, su, gıda, arazi) en
zayıfının karekökü, çarpı alan etkeni. Kritik terim eklendi çünkü ortalama tek
ağır kısıtı söndürüyordu: 3640 m'deki La Paz ilk denemede 82 puan çıkıyordu.

**Sınıflar** (mutlak puan): Yaşanmaz < 25, Çok zor 25-45, Zor 45-62, Orta 62-78,
Elverişli 78-90, Çok elverişli >= 90; kalıcı buz ayrı. Eşikler ve ağırlıklar
seçimdir; aşağıdaki Dünya örnekleriyle sağlandı.

### Nehir ve göl kıyısı

Su etkeninde nem oranı, nehre yakınlık ağırlığı w (0..1) kadar 1'e yaklaşır
(alfa + w (1 − alfa)); gıda etkeninde AET olası buharlaşmaya (PE) yaklaşır.
Nehirler uygulamada çizilen gerçek çizgilerdir (`data/su.json`, bütün kademeler,
ham ızgara yolu değil). İki seçenek (uygulamada "Nehir çevresi" ayarı):
**Geniş, yumuşak** (varsayılan, debiye göre 2.5 / 5 / 8 hücre, ~9.7 km/hücre,
kosinüsle söner, göl kıyısı 3) ve **Nehrin yanı** (1 / 2 / 3 hücre, keskin). Yeni
modelde seçeneğin etkisi küçük (kara ortalaması 55.4 ve 55.3), çünkü yaşanabilir
bölgelerde su zaten sınırlayıcı değil; asıl fark kurak yerlerde.

### Gerçek dünya bölgeleriyle sağlama (1 Ekim, sahibi: "gerçek dünyadan bazı bölgelere de uygula")

Aynı etkenler, bölgelerin yaklaşık iklim normalleri ve arazisiyle (ezbere, kaba; toprak,
kıyı uzaklığı, nehir erişimi, alan elle). `python yasam/yasam.py` her koşuda basar.
Ölçüt: puan sırası gerçek nüfus yoğunluğu sırasına benziyor mu.

| bölge | puan | sınıf | zayıf yön | gerçek yoğunluk (kişi/km², kaba) |
|---|---|---|---|---|
| Po ovası | 96 | Çok elverişli | | ~250 |
| Kuzey Çin ovası | 96 | Çok elverişli | deniz | ~700 |
| Paris havzası | 91 | Çok elverişli | | ~200 |
| Ukrayna bozkırı | 85 | Elverişli | deniz | ~60 |
| Nil vadisi | 83 | Elverişli | sıcaklık | ~1500 (vadide) |
| Mezopotamya | 82 | Elverişli | sıcaklık | ~150 (nehirde) |
| Etiyopya yaylası | 80 | Elverişli | tehlike (yarık), deniz | ~150 |
| Yunnan yaylası | 72 | Orta | toprak (Acrisol) | ~120 |
| Ganj ovası (Lucknow-Varanasi) | 67 | Orta | sıcaklık (25.5 °C, nişin kenarı) | ~1000+ |
| Amazon ormanı | 42 | Çok zor | sıcaklık, toprak | ~2 |
| Kanada kalkanı | 21 | Yaşanmaz | sıcaklık, gıda | ~0.5 |
| Sibirya taygası | 2 | Yaşanmaz | sıcaklık | ~0.3 |
| Sahra içi | 0 | Yaşanmaz | su | ~0 |
| Tibet platosu (4500 m) | 0 | Yaşanmaz | gıda, arazi | ~2 |

**Sağlamanın bulduğu üç kusur, düzeltildi:**
1. Nil vadisi önce 28 ("çok zor") çıktı: 12 kurak ay cezalanıyordu, oysa nehirden
   sulanan yerde yağışın zamanı önemsiz. Kurak ay ve yığılma cezası artık nehir
   erişimiyle (w) azalıyor.
2. Ganj ovası 56 ("zor"), Mezopotamya 9 ("yaşanmaz") çıktı: en sıcak ay sınırı (28-36
   °C) fazla sertti; ikisi de binlerce yıllık yoğun tarım merkezi ve Xu vd.'nin ikinci
   nüfus tepesi tam bu sıcak ovalarda. Sınır 33-40 °C'ye çekildi.
3. İkinci sıcaklık tepesi yanlış yerdeydi: 27 °C kullanmıştım, Xu vd. ~20-25 °C diyor
   (kaynaktan doğrulandı, 1 Ekim). Düzeltince Nil 65 → 83, Mezopotamya 58 → 82 (ikinci
   nişin içindeler), Amazon 67 → 42 (gerçekte neredeyse boş). Dünyam'da güneydeki sıcak
   ovalar "zor"dan "orta / elverişli"ye çıktı.

**Kalan bilinen sapmalar (düzeltilmedi):** Ganj ovası dünyanın en yoğun yerlerinden ama
67 ("orta"): yıllık ~25.5 °C ile Xu'nun ikinci nişinin üst kenarında; yoğunluğunu muson
pirinç tarımı (yılda iki ürün) açıklıyor, modelde ürün türü yok. Ukrayna elverişli ama
seyrek: yoğunluğu tarih ve siyaset de belirler, endeks yalnız doğal koşullara bakar.
Bunları tek tek sabitlemek ölçütü bölgelere uydurmak olurdu, yapılmadı.

### Toprak gıdanın içinde (1 Ekim, sahibi: "bayağı verimli işaretlenmiş, öyle mi gerçekte de")

İlk dokuz etkenli sürümde toprak ayrı etkendi, ağırlığı 14.5'te 1.5. Güneybatıdaki
1500-2000 m Cwb yaylası (alanın %72'si Acrisol, toprak 0.51) bu yüzden 90 puanla
"çok elverişli" çıkıyordu: toprak puanı toplamı yalnız ~%6 düşürüyordu. Dünya'daki
subtropikal yaylalardan verimli olanlar (Kenya, Etiyopya) volkanik ya da besince
zengin topraklı; Acrisol'lü olanlar (Yunnan'ın kırmızı toprakları) teraslama ve
gübreyle ayakta. Şimdi toprak gıda etkeninin çarpanı: gıda × (0.4 + 0.6 × toprak);
en fakir toprakta bile %40 kalır (otlatma, ormancılık). Ayrı ağırlığı 0 (çift sayım
olmasın), kartta yine görünür. Gıda kritik dört etkenden biri olduğu için etkisi
belirgin. O yaylada medyan puan 90 → 76 ("orta"); içinden geçen nehir vadileri
(Fluvisol) 96 ile öne çıkıyor.

### Hastalık ve taşkın (2 Ekim, sahibi: "bunları da ekle")

İki etken eklendi (yukarıdaki tablo, 8 ve 9). Hastalık önce ağırlık 1 ve tam yükte 0.6
ile denendi: geometrik ortalamada eriyordu, Amazon yalnız 42.0 → 41.7. Ağırlık 2 ve
0.5 ile Amazon 40 (çok zor), Ganj 65 (4 uygun ay), Kuzey Çin 94.7; ılıman bölgeler değişmedi.
Taşkın ağırlığı bilerek küçük (0.5): Dünya'da taşkın ovaları en yoğun yerleşilen yerlerdir,
taşkın bir bedel ama yerleşimi engellemez.

Haritada hastalık tropik güneyde ve Duvar'ın güneyindeki sıcak, nemli ovada (yaz aylarında
4-6 uygun ay) çıkıyor; karanın %35'inde etken 0.9'un altında. Alüvyon ovasının (Fluvisol)
hücre ortalaması 79.2 → 76.6. Taşkın büyük nehirler boyunca ve Duvar eteğinde şeritler hâlinde;
karanın %14'ünde 0.9'un altında.

### Sonuç (kara alanına göre, 2 Ekim, son)

Yaşanmaz %22.7, çok zor %4.3, zor %6.0, orta %42.2, elverişli %15.9, çok elverişli %7.1,
buz %1.9. Kara ortalaması 56.0 puan (1 Ekim'de, iki etken yokken: %23.3, 4.3, 5.9, 37.8,
18.4, 8.4; 56.5). En iyi bölge ~13 °C ılıman ova kuşağı ile Duvar'ın
güneyindeki alüvyon ovası (önülke, `TOPRAK.md`); sıcak güney ovaları "orta / elverişli",
kurak plato "orta / zor", dağlar ve kuzey yaşanmaz.

### Sınırlar ve eksikler

- Yağış bu motorda iki kat fazla mevsimsel (CLAUDE.md §8); kurak ay ve yığılma
  cezaları bunu Dünya'dan fazla vurur.
- Su etkeni neredeyse hiçbir yerde sınırlayıcı değil (0.97): motorun yağışı Dünya'dan
  fazla. Gerçek kurak kuşak az.
- Eksik: kış yağışının kar olarak düşmesi, rüzgâr ve yangın, mineral kaynaklar,
  sıtma dışı hastalıklar (uyku hastalığı, şistozomiyaz). Taşkın yıllık debi sınıfından;
  aylık akış rejimi gelince taşkın mevsimi de ona bağlanabilir.
- Kıyıya uzaklık ızgara hücresiyle (~9.8 km, boylam yönünde 0.8 çarpanı) hesaplanıyor,
  yüksek enlemde kaba.
- Tarımsal verimlilik ayrı katman: `TARIM.md`.

## 5. Bitki ve toprakta eskimiş "Sıradaki" notları (Eylül)

### Sıradaki

- Azonal örtü: büyük nehir boyunca galeri ormanı, delta ve göl kıyısında
  sazlık/bataklık (su katmanından).
- Toprak (sahibinin sırası: bitki → toprak → yaşanabilirlik → sonra kurgu
  etiketli toplumlar).

### Sıradaki

Yaşanabilirlik (sahibinin sırası: bitki → toprak → yaşanabilirlik → sonra
kurgu etiketli toplumlar).

### Su: plato kolu, tatlı göl, tuz gölü (27 Eylül - 12 Aralık; GEÇERSİZ, 12 Aralık kaldırıldı)

Sahibi haritaya çizdi: "bozkırda platoya büyük bir kol, o kadar dağ var
oralarda"; sonra "platoya göl", "ikisi birlikte, tatlı göl 10.000 km²",
"küçük tuz gölü". Tasarımlar `uretim/su/duzelt.py`'de (`KURGU_NEHIRLER`,
`TATLI_GOL`, `TUZ_GOLU`); göl seviyeleri ve debiler yine su dengesinden.

- **Plato kolu:** plato doğusundan (49.4°K 17.5°D) batıya plato boyunca
  akar, 1'in güney ucu ile Duvar'ın batı ucu arasındaki ~2.250 m'lik sırtı
  bir boğazla keser, iç denize (36.4°K 8.0°B) dökülür. Yol çizilen hattın
  ~100 km'lik koridorunda en alçak geçitten geçer. Hikâye: öncül nehir;
  sırt yükselirken yatağını kazdı (İndus, Arun, Kolorado gibi), buzul
  erimesinde taşan plato suyu boğazı derinleştirdi.
- **Tatlı göl (10.066 km², 248 m derin, 792 m'de):** boğaz ağzının önünde,
  sert kaya eşiğinin tuttuğu bir çöküntü havzası. Nehir onu besler (yılda
  14.5 km³), yüzeyinden ~6.8 km³ buharlaşır, kalanı eşikten boğaza taşar:
  **~260 m³/s**. Platonun tek büyük tatlı suyu. Balkaş'ın üçte ikisi.
- **Tuz gölü (4.050 km², 102 m derin, 667 m'de, kapalı):** kuzeydeki
  dağlardan (2) inen kolun aşağı ucunda (48.5°K 14.5°D). Kol yılda ~2.6 km³
  getirir, göl bunu buharlaştıracak büyüklükte dengelenir ve taşmaz; kol
  artık plato koluna katılmaz. Büyük Tuz Gölü (Utah) boyutunda.
- **Su bütçesi sınırı:** plato kurak (yağış ~230-290 mm, açık su yılda
  ~970 mm buharlaştırır); nehrin suyu çevre dağlardan. Eski büyük tuz gölü
  (18.500 km²) yılda 12.5 km³ harcardı, tatlı göle yetecek su kalmazdı; bu
  yüzden tuz gölü küçük seçildi. Daha çok su istenirse 9 yarığının kapalı
  tuz gölleri (~46 km³/yıl) plato koluna bağlanabilir; o zaman o göller
  tatlanır ya da kurur.
- Ağızda, boğazdan sonra kıyı ovasının kollarıyla: 8.160 m³/s.

## 6. DURUM.md (9-17 Aralık 2026; 18 Aralık'ta arşive taşındı)

Bölümler taşındığı gün olduğu gibi; içindeki "Yayında" başlıkları o günkü durumdur.

### Yayında: `maden-arastirma` (17 Aralık main'e alındı, sahibi: "Maine al"; `main` (bitki-biome1) üstüne)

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

### Yayında: `bitki-biome1` (17 Aralık main'e alındı, sahibi: "Tamam maine al"; `main` (akinti-hareket) üstüne)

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

### Yayında: `akinti-hareket` (17 Aralık main'e alındı, sahibi: "Maine al"; 15-17 Aralık; `main` (tuval-16k) üstüne)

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

### Yayında: `tuval-16k` (14 Aralık main'e alındı, sahibi: "Maine al"; 14 Aralık; sahibi: atlas_ana_paket_6 ve EGRI.md; `main` üstüne)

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

### Yayında: `ince-16k` (14 Aralık main'e alındı, sahibi: "Maine al"; 13 Aralık; sahibi: "Sönümleme olayını çözmenin bir yolunu bulalım", sonra "İnce yüksekliği 16k'dan alma düzeltmesini ayrı dalda uygula"; `volkan-ic-deniz` üstüne)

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

### Yayında: `volkan-ic-deniz` (14 Aralık `ince-16k` ile birlikte main'e alındı; 13 Aralık; sahibi: "İç denize bir Volkan kuşağı istiyorum", sonra v33 paketleri "Birkaç volkan ekledim"; `main` (v28) üstüne)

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

### Yayında: `arazi-ana-28` (13 Aralık; sahibi: v28 paketleri, sonra "main'e al bunu"; `arazi-ana-26` (v26) üstüne, ikisi birlikte main'de)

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

### Yayında (ara adım, v28 ile aşıldı): `arazi-ana-26` (13 Aralık; sahibi: v26 paketleri, sonra "Zinciri tamamen koş"; `main` (v25) üstüne)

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

### Yayında: `arazi-ana-25` (13 Aralık; sahibi: "Bunlarla dene", sonra "main'e al bu son yaptığımızı"; v25 paketleri, `arazi-ana-11` üstüne, ikisi birlikte main'de)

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

### Yayında (ara adım, v25 ile aşıldı): `arazi-ana-11` (12 Aralık; sahibi: "Bunlarla yap tekrar", v21 paketleri)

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

### Yayında: `plato-kolu-kaldir` (12 Aralık; main'e alındı, sahibi: "Al")

Sahibi, ekran görüntüsüyle: "Şu nehir çok düz. Ayrıca … sadece aşağı akmıyor", sonra "Kaldır". Sebep 27 Eylül'deki kurgu plato kolu
(`uretim/su/README.md`); kural ve onun tatlı ve tuz gölü kaldırıldı, su ve aşağısı yeniden koşuldu (iklim önbellekleri paket 9'unki;
`izler.json` bayt bayt aynı çıktı). Paylar 0,5 puandan az değişti; bozkır %43,4 ve %39,2.

### Yayında: `gercek-esitleme` (11-12 Aralık; sahibi: "gerçek dünya kısmına eklemediğimiz şeyleri ekle"; 12 Aralık main'e alındı, sahibi: "main'e al hepsini", görselle: "Yalnız gercek-esitleme")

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

### Yayında: `profil-hazirlik` işleri (10 Aralık main'e alındı; sahibi: "main'e al")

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

### Dalda: `profil-hazirlik` (önizlemede, main'e alınmadı)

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

### Yayında (main) özeti, 10 Aralık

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

## 7. Tektonik paket turları (23 Kasım - 12 Aralık; 18 Aralık'ta `atlas_tektonik_son` ile geçersiz)

`uretim/tektonik/README.md`'den taşındı. İçindeki `HIKAYE.md`, `levha_kimlik_8k.png`, `uzak_okyanus.png` ve ön yay kuralı artık yok.

### PAKET 9 / v21 (12 Aralık, `atlas_tektonik_paket`, `arazi-ana-11` dalı; sahibi: "Bunlarla yap tekrar")

Levha kimliği, `levhalar_hikaye.json`, `sinirlar_hikaye.json` ve `HIKAYE.md` paketten; arazi `atlas_ana_paket` v21 (en yüksek
5.540 m), kayıt paketinki (`kayit.json`). Bird sınıflandırması yeniden koşuldu; ayrılma (ayrışan) sınırlarda amaçlanan türe
uyum: Kuzey / Ada Bloğu OSR %47, Doğu Dil / Uzun Yarımada OSR %71, Orta Blok / Doğu Havza CRB %61, Doğu Dil / Orta Blok OSR
%100 (191 km). Çarpışmalar %100 ve %100, dalmalar %83, %75, %63. Yanal amaçlı iki sınır yine dalma çıkıyor (Kuzey / Doğu Havza
%37, Doğu Dil / Doğu Havza %39); Orta Blok / Uzun Yarımada yanal %64. Okyanus yer tutucu sınırların hiçbiri ölçülemedi (Bird
sınıfı yok, hepsi çerçevenin dışında), bu yüzden paketin "üç okyanus sınırı tutarlı" iddiasını doğrulayamadım. Tabloda paketin 10
levhasına ek Büyük Okyanus Levhası (11. levha) görünüyor; bu önceki sürümlerden kalma yer tutucu.

### ÖN YAY KURALI (8 Aralık, sahibi: "Dağlar karada kalsın, tektonik modeli düzelt", `tektonik-dogu-yay` dalı)

Sahibin levha görüntüsünde (`kaynak/levha_kimlik_8k.png`) Doğu Hendeği Doğu Dil'in kıyısından 300-720 km açıkta çiziliydi.
Yay kuralı (cephe hendekten 150 km içeride) bu yüzden Doğu Hendeği volkan kuşağını denize koyuyordu; hikâyedeki Doğu Yay
Dağları ise karada. Gerçekte hendek kıyıya yakındır: And'da ~80-150 km, Japonya'da ~200 km; ön yay 100-300 km ve kıyı
çoğunlukla onun içinde (Dickinson 1973; Syracuse ve Abers 2006).

`levhalar.py`, hikâyede "dalma" olan her levha çiftinde, biri kıta (karası kendi alanının %5'inden fazla) biri okyanus ise:
üst levhanın denizdeki parçası, kendi karasından `ON_YAY_KM` (100 km) uzaksa, kıyı ile hendek arasındaysa (hücre dalan levhaya
en yakın kıyı noktasından daha yakın) ve hendeğe 900 km'den yakınsa dalan levhaya geçer. Hendek çizgisi sonra ~125 km'lik
Gauss ile düzleştirilir (kıyı girintisini izlemesin); kıyıya 50 km'den yakın deniz üst levhada kalır. Bölgeye özel değil,
bütün dalma çiftlerine aynı kural. Değişen hücreler (0,088°): Doğu Dil → Doğu Okyanusu 38.458, Kuzey → Doğu Okyanusu 24.303
(2'nin doğu açığı), Ada Bloğu → Doğu Havza 3.252. Sahibin görüntüsüyle karşılaştırma (`karsilastir`) kuralı uygulanmış görüntüyü
okur.

Sonuç: Doğu Hendeği kuşağı yarımadanın doğu kıyısı boyunca karada, sahibin etiketli haritasındaki Doğu Yay Dağları çizgisinin
güney yarısıyla örtüşüyor. Bedeli: hendek kıyıyı izlediği için Doğu Dil / Doğu Okyanusu sınırında Bird SUB payı %100 → %74
(kalanı OTF: kıyının levha hareketine paralel kesimleri); kuzey kesimde kuşak kısa parçalara bölünüyor. Ada Hendeği SUB %79 →
%64. Aşağı katmanlar: Andosol karanın %0,4'ünden %1,8'ine (kuşak artık karada), kaya illerinde Doğu Yay Dağları kuşağın
cephesini izler. Derinlik (`data/derinlik.png`) sahibin 16k haritasından geldiği için değişmedi.

### HİKÂYE GÜNCELLEMESİ 3 (3 Aralık, `atlas_tektonik_paket_4`, `arazi-ana-5` dalı)

Sahibinin son Merak haritasıyla (`atlas_ana_paket_5`: kendi batimetrisi, kara değişiklikleri, Köprü Kıstağı geri eklendi) güncel
hikâye. Levha kimliği, hız tablosu ve sınır tablosu yenilendi (küçük piksel ve uzunluk düzeltmeleri; levhalar ve hızlar aynı).
**Kayıt** sahibin değerleriyle: tuval = (ana/4) × (1.29076, 1.29210) + (−542.28, −212.50), IoU 0,954; atlas k5 çerçevesinde
(57 satır kuzey) olduğu için `kayit.json` oy −269,50. Hikâyedeki enlemler kaydırılmamış çerçevede (kıta 60°K..7°G); atlasta 5,01° kuzeyde.

Sahibi: "dört ayrışan sınırın dördü de çözüldü". Yeni sınıflandırmayla (Bird; yaklaşma = SUB+OCB+CCB, ayrılma = OSR+CRB,
yanal = OTF+CTF; görüntüde çizili km):

| sınır | tablo | hesap yanal / yaklaşma / ayrılma | beklenen | uyum | en büyük fark |
|---|---|---|---|---|---|
| Kuzey Levhası / Doğu Okyanusu Levhası | dalma | 4 / 89 / 7 | 5 / 88 / 7 | %89 | 1 puan |
| Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma | 0 / 100 / 0 | 0 / 100 / 0 | %100 | 0 puan |
| Kuzey Levhası / Ada Bloğu | ayrılma | 19 / 32 / 50 | 18 / 34 / 48 | %50 | 2 puan |
| Doğu Dil Levhası / Uzun Yarımada Bloğu | ayrılma | 26 / 6 / 67 | 24 / 4 / 73 | %67 | 6 puan |
| Doğu Okyanusu Levhası / Kutup Levhası | dalma | 0 / 100 / 0 | 0 / 100 / 0 | %100 | 0 puan |
| Doğu Dil Levhası / Doğu Havza Levhası | yanal | 38 / 52 / 11 | 34 / 25 / 40 | %38 | 29 puan |
| Kuzey Levhası / Doğu Dil Levhası | kıta çarpışması | 20 / 79 / 0 | 16 / 84 / 0 | %79 | 5 puan |
| Kuzey Levhası / Orta Blok | kıta çarpışması | 0 / 100 / 0 | 0 / 100 / 0 | %100 | 0 puan |
| Kuzey Levhası / Doğu Havza Levhası | yanal | 38 / 43 / 19 | 49 / 31 / 20 | %38 | 12 puan |
| Orta Blok / Uzun Yarımada Bloğu | yanal | 65 / 15 / 20 | 62 / 15 / 23 | %65 | 3 puan |
| Ada Bloğu / Doğu Havza Levhası | dalma | 21 / 79 / 0 | 18 / 82 / 0 | %79 | 3 puan |
| Orta Blok / Doğu Havza Levhası | ayrılma | 30 / 9 / 61 | 29 / 19 / 52 | %61 | 10 puan |
| Doğu Dil Levhası / Orta Blok | ayrılma | 0 / 0 / 100 | 15 / 3 / 82 | %100 | 18 puan |

Doğu Havza Levhası'nın iki kenarı (Doğu Dil / Doğu Havza 29 puan, Kuzey / Doğu Havza 12 puan) ve Orta Blok / Doğu Havza
(10 puan) hâlâ ayrışıyor; sebep 29 Kasım'daki gibi: atlas hızı küre üstünde tohumdaki vektörden bir Euler kutbuyla uygular, C
biçimli levhanın tohumdan uzak kenarlarında yön döner. Doğu Dil / Orta Blok görüntüde yalnız 172 km (küçük örnek). Kural gereği
tablo esas.

### HİKÂYE GÜNCELLEMESİ 2 (29 Kasım, `atlas_tektonik_paket_3`, `arazi-ana-3` dalı)

Sahibi dört ayrışan sınırın sebebini kendi kaynak tablosunda buldu ve tabloyu hızlardan beklenen dağılıma göre düzeltti
(`kaynak/sinirlar_hikaye.json` → `beklenen_yaklasik_pay`). Hız değişikliği yalnız Doğu Havza Levhası: kuzeybatıya 0,8 yerine
batıya 0,5 cm/yıl. Levha kimlik görüntüsü aynı. Hikâyeden "eşik bozkırın sebebi" iddiası kalktı.

Bird (yaklaşma = SUB+OCB+CCB, ayrılma = OSR+CRB, yanal = OTF+CTF; görüntüde çizili km) ile sahibin beklenen payı:

| sınır | tablo | hesap yanal / yaklaşma / ayrılma | beklenen | uyum |
|---|---|---|---|---|
| Kuzey / Doğu Okyanusu | dalma | 3 / 90 / 7 | 5 / 87 / 8 | %90 |
| Kuzey / Ada Bloğu | ayrılma | 18 / 34 / 48 | 18 / 34 / 49 | %48 |
| Orta Blok / Doğu Havza | ayrılma | 29 / 8 / 63 | 30 / 20 / 51 | %63 |
| Kuzey / Doğu Havza | yanal | 30 / 48 / 22 | 46 / 33 / 21 | %30 — baskın hesapta yaklaşma |
| Doğu Dil / Doğu Havza | yanal | 37 / 49 / 15 | 37 / 26 / 37 | %36 — baskın hesapta yaklaşma |
| Ada Bloğu / Doğu Havza | dalma | 21 / 79 / 0 | 18 / 82 / 0 | %79 |

Diğer kıta sınırları 5 puan içinde. Doğu Havza'nın iki kenarı 15-23 puan ayrışıyor ve baskın tür yaklaşma çıkıyor: atlas hızı
küre üstünde bir Euler kutbuyla (tohumdaki hız vektöründen) uygular; C biçimli levhada tohumdan uzak kenarlarda yön döner, düz
yaklaşık bunu görmez. Kural gereği tablo esas.

**Volkan yayları:** yer tutucu okyanus levhalarının (Batı Okyanusu, Kutup, Güney Okyanusu) sınırlarında artık yay çizilmez
(tabloda Doğu Okyanusu / Güney Okyanusu "dalma" oldu, açık okyanusta yay çıkıyordu). Kuzey / Doğu Okyanusu "dalma" olduğu için
2'nin doğu açığında yay var (3,9-5,8 cm/yıl). **Ada Hendeği yayı kayboldu:** Doğu Havza'nın yeni hızıyla hendekte yaklaşma
medyanı 0,53, en çok 0,83 cm/yıl; yay eşiği (`YAY_ESIK`) 1,0 cm/yıl. Hikâyede 10 MYÖ'den beri Ada yayı volkanları var.

### HİKÂYE GÜNCELLEMESİ (29 Kasım, sahibi: "tektonik hikâye güncellendi; atlastaki tektonik katmanı yeniden yaz", `arazi-ana-3` dalı)

Kaynak: `girdi/tektonik/HIKAYE.md` (yeni sürüm; yer adları artık atlas enlem ve boylamıyla, kıta 60,0°K ile 7,1°G). Arazi aynı anda
değişti: sahibin kıyısı düzeltilmiş son Merak haritası (`girdi/dunyam_ana_16k.png`, 16 bit, 16000 × 7719), atlas tuvali
`atlas_ana_paket_2`'den. 23 Kasım bölümündeki yöntem (kimlik görüntüsü → kayıt → levha; Bird sınıflaması; uzak okyanus levhaları
atlastan) geçerli; aşağıdaki farklar eklendi.

- **Kayıt** sahibin değerleriyle: tuval = (ana/4) × (1.28959, 1.29214) + (−540.80, −213.03). Yeni 16k'nın kara maskesi (eşik 15000)
  tuvale IoU 0.994 ile oturuyor (eski kayıtla 0.980). `kaynak/kayit.json`.
- **Yeni olaylar** (`ozet.py` zaman çizelgesi): 12 MYÖ Kaynak eşiği (hikâyede bozkırın sebebi), 6 MYÖ Doğu Hendeği'nin güneyinin
  tortuyla dolması. Köprü Kıstağı'nın yeri hikâyedeki tabloya göre (25.4°K, 28.1°B). Mor'un en yüksek doruğu hikâyede 6,4 km.
- **Yer adları**: hikâyedeki 24 ad `ozet.json` → `yer_adlari`, OZET.md bölüm 6 ve kıta haritasında; aynı adlı dağ işareti yakınsa
  etiket yazılmaz.
- **Volkan yayları** yalnız hikâyenin sınır tablosunda "dalma" olan çiftlerde (`uygulama.py`); tabloda olmayan çift (görüntü
  kırıntısı, ör. Doğu Okyanusu / Orta Blok) yay vermez.

**Bird ile amaçlanan tür** (görüntüde çizili kesimler; ayrıntı OZET.md bölüm 5). Uyanlar: Doğu Hendeği SUB %100, Mor CCB %81,
Sarı CCB %100 (CCB 52 + kıyıda SUB 48), Ada Hendeği SUB %76, Kanal fayı OTF %65, Güneydoğu Kanalı OSR %69. Ayrılanlar (tablo esas):
Kuzey / Doğu Okyanusu (amaç yanal, Bird SUB %90), Kuzey / Doğu Havza ve Doğu Dil / Doğu Havza (amaç yanal, SUB %53-60),
Orta Blok / Doğu Havza (amaç yanal, CRB %71), Kuzey / Ada Bloğu sınırda (ayrılma, OSR %45 + SUB %32 → uyum %48).
23 Kasım'dakiyle aynı tablo; yeni hızlar sonucu değiştirmedi.

**Hikâye ile arazinin ayrıldığı yerler** (ölçüm, 29 Kasım):

- **Kaynak eşiği** (düzeltildi, 29 Kasım): ilk ölçümüm (~550 m, 30.5°K 3.8°D) YANLIŞTI. Tohum olarak bozkır poligonunun
  800 m'nin altındaki bütün hücrelerini almıştım; poligonun güneybatı ucu geçidin iç deniz tarafına taşıyor (36.4°K 2.1°D ve
  36.1°K 0.4°D'de 30 kadar hücre), taşma eşiğin ötesinden başladı; 30.5/3.8 de değme noktalarının ortalamasıydı. Sahibin tohumuyla
  (çanak tabanı 41.7°K 4.8°D, tam tuval 4096 × 2048, 8 komşulu en-alçak-tepeli yol): main arazisinde 886 m, arazi-ana-3'te 875 m;
  geçit 36.4-36.5°K 0.5°D, denize 35.7°K 0.2°D'de iner (sahibin ölçümü 882 m, aynı yer). Sahibi gediği kapatan bir sırt ekledi
  (en çok 367 m; ölçümü ~991 m). **Yeni arazide** (atlas_ana_paket_3, aynı yöntem): tuvalde 987 m (geçit 36.2°K 0.3°D), model 0.25° ızgarasında 1004 m (36.3°K 0.3°D), 0.5°'de 989 m. Hikâye: "çanaktan iç denize en alçak geçit yaklaşık 1000 m" — uyuşuyor.
- **Mor'un doruğu**: hikâye 6,4 km; 16k haritadaki tek doruk atlas hücresinde (~10 km) ortalamaya girip 5,5 km'ye iniyor (sahibi: hikâyede "6,4 km (atlas çözünürlüğünde 5,5 km)").

### YENİ HİKÂYE (23 Kasım, sahibi: "tektonik hikâye değişti; atlastaki tektonik katmanı bu yeni hikâyeye geçir")

**Bu bölüm geçerli olandır. Aşağıdaki 1-8 numaralı bölümler ve "Levha haritası" eski hikâyedir, GEÇERSİZ;
karar tarihçesi olarak duruyor.** Eski adlar (Duvar, Alt Kıta, İber, Ege, Yarımada, Güneybatı, And tipi batı
çarpışması) artık kullanılmaz.

**Kaynak.** Sahibin Merakproject deposundaki `tarih/olaylar.py` (tek kaynak); atlasa paket olarak geldi:
`girdi/tektonik/HIKAYE.md` (hikâyenin tamamı, kendi başına okunur), `girdi/tektonik/levha_kimlik_8k.png` (her piksel
levha kimliği, 16k ana haritanın yarısı), `kaynak/levhalar_hikaye.json` (hızlar, yönler, Kuzey sabit),
`kaynak/sinirlar_hikaye.json` (amaçlanan sınır türleri). Yeni ana arazi `girdi/dunyam_ana_16k.png`.

**Özet.** Kıta yedi parçadır; bugün iki çarpışma etkin: 3, 2'nin altına (Mor Sıradağları, 50 MYÖ'den beri);
5, 4'ün altına (Sarı Sıradağları, 8 MYÖ'den beri). Doğu Okyanusu Doğu Hendeği'nde 3'ün altına dalar; iç
denizdeki ada (6) yay ardı gerilmesiyle güneye çekilir (Ada Hendeği); Güneydoğu Kanalı açılan yarık; 7 Kanal
Fayı boyunca kuzeybatıya kayar. 3 MYÖ'de Köprü Kıstağı 1 ile 4 arasındaki boğazı kapattı.

**Arazi (Köprü Kıstağı).** `_mk_heightmap.py`, `_egri_kur.py` ve `_akinti_kur.py` bu repoda yok (DURUM.md
"Çalışma biçimi"), o yüzden aynı ilkeyle elle girildi: 16k harita tuvale kara maskesi IoU'su en büyük
ölçek+kayma ile kaydedildi (`girdi/tektonik/kayit.json`, IoU 0.951; 16k'da kara > 13996, 13996 sığ deniz).
Yalnız kıstak değişti: 25.2°K 27.7°B, 164 tuval pikseli, 80-400 m, mevcut `elev_curve`'ün tersiyle griye.
Eğri değişmedi, `_egri_kur.py --yaz` koşulmadı (CLAUDE.md §9). Tuvalde körfez ile iç deniz zaten bağlı
değildi (aradaki en dar kara ~35 km) ve hiçbir akıntı yolu boğazdan geçmiyor: akıntılar değişmedi.
Ayrıntı `girdi/dunyam.json` → `_heightmap_kaynak`.

**Levha modeli (`uretim/tektonik/levhalar.py`, yeniden yazıldı).**
- Kıta levhaları 1-7 sahibin görüntüsünden, `kayit.json` ile enlem ve boylama (piksel ×2 ile 16k).
- 16k çerçeve küreden büyük (kayıtla 108°K..110°G, 227°B..225°D'ye düşer); 8, 9, 10 o çerçevede düz
  çizgilerle bölünmüş yer tutucu. Bu yüzden uzak okyanus levhaları atlasın eski gezegen ölçekli modelinden
  korundu (`kaynak/uzak_okyanus.png`): Batı Okyanusu Levhası = eski Uzak Okyanus, Kutup Levhası = eski Kuzey
  Kutup, Güney Okyanusu Levhası = eski Güney Kutup, Büyük Okyanus Levhası (11) yalnız atlasta. Sırtlar ve
  çukur eskisiyle aynı yerde.
- Kıta ile uzak sırtlar arasındaki okyanus en yakın kıta levhasına verildi (edilgen kenar: kıta ile
  önündeki okyanus aynı levha). Sonuç: çerçevenin dışında Orta Blok ve Uzun Yarımada güneye uzanan şeritler,
  Kuzey Levhası batı ve kuzey okyanusunu kaplar (123.6 milyon km²).
- Hızlar sahibin tablosundan; Euler vektörü tohum noktasındaki hızdan. Doğu Dil Levhası dönerek ilerler:
  Euler vektörüne saat yönünün tersine 0,3°/My eklendi. Doğu Okyanusu'nun tohumu kayıtla Büyük Okyanus'a
  düşüyordu; levhanın ortasına (7.8°K 65.3°D) alındı.
- Sınırlar kimlik rasterından çıkarılır (komşu levhalar arası kenar, zincir, ~55 km'lik adımlar); sınıf
  Bird (2003) ölçütüyle hesaptan. Uzunluklar sahibin tablosundakinden ~%15-25 uzun: raster kenarı basamaklı.
- Volkan yayları (`uygulama.py`) hikâye tablosunu esas alır: amaçlanan türü dalma olmayan çiftte yay
  çizilmez (Bird orada dalma bulsa bile). Eski "sönmüş batı kuşağı" kuralı kalktı.

**Bird sınıfı ile amaçlanan tür (madde 4).** Yalnız sahibin görüntüsünde çizili kesimler sayıldı; uyum =
amaçlanan türe uyan sınıfların uzunluk payı. Hikâyenin kuralı: ayrılırsa tablo esas.

| levhalar | amaçlanan | Bird baskın | uyum | görüntüde km | sınıf payları |
|---|---|---|---|---|---|
| Kuzey Levhası / Doğu Okyanusu Levhası | yanal | dalma | %4 | 5734 | SUB %78, CCB %12, CRB %6, CTF %4 |
| Doğu Dil Levhası / Doğu Okyanusu Levhası | dalma | dalma | %100 | 4484 | SUB %100 |
| Kuzey Levhası / Ada Bloğu | ayrılma | okyanus sırtı | %49 | 3565 | OSR %45, SUB %29, OTF %19, CRB %5, CCB %3 |
| Doğu Dil Levhası / Uzun Yarımada Bloğu | ayrılma | okyanus sırtı | %71 | 3620 | OSR %68, OTF %24, SUB %3, CRB %3, CTF %2 |
| Doğu Okyanusu Levhası / Kutup Levhası | yanal | okyanusal yakınlaşma | %0 | 109 | OCB %100 |
| Kuzey Levhası / Doğu Dil Levhası | kıta çarpışması | kıta çarpışması | %81 | 3445 | CCB %79, OTF %18, SUB %2, CTF %2 |
| Kuzey Levhası / Orta Blok | kıta çarpışması | kıta çarpışması | %100 | 3738 | CCB %51, SUB %49 |
| Kuzey Levhası / Doğu Havza Levhası | yanal | dalma | %21 | 2570 | SUB %49, CRB %22, CTF %15, OTF %7, CCB %6, OSR %2 |
| Doğu Dil Levhası / Doğu Havza Levhası | yanal | dalma | %25 | 3009 | SUB %49, CTF %22, OSR %11, CCB %11, CRB %4, OTF %4 |
| Orta Blok / Uzun Yarımada Bloğu | yanal | okyanus dönüşüm fayı | %63 | 3419 | OTF %52, SUB %13, CTF %11, OSR %10, CRB %10, CCB %5 |
| Ada Bloğu / Doğu Havza Levhası | dalma | dalma | %74 | 1900 | SUB %74, OTF %26 |
| Orta Blok / Doğu Havza Levhası | yanal | kıta yarığı | %18 | 1284 | CRB %74, OTF %13, CCB %8, CTF %4 |
| Doğu Dil Levhası / Orta Blok | ayrılma | okyanus sırtı | %100 | 55 | OSR %100 |

Ayrılanlar (uyum %50'nin altı):
- **Kuzey / Doğu Okyanusu (2'nin doğu açığı):** amaçlanan yanal, Bird %79 dalma. Doğu Okyanusu batıya
  6,5 cm/yıl gidiyor, sınır ise kuzey-güney uzanıyor: hareket sınıra dik, yakınlaşma ~3,9 cm/yıl. Yanal olması
  için ya Doğu Okyanusu'nun bu kesimde kuzey ya da güneye gitmesi ya da sınırın doğu-batı uzanması gerekir.
- **Doğu Havza'nın üç sınırı** (Kuzey, Doğu Dil, Orta Blok ile): amaçlanan yanal, Bird karışık (dalma,
  yarık, yanal). Doğu Havza yavaş (0,8 cm/yıl kuzeybatı) ve sınırları kıvrımlı: yönün küçük değişimi sınıfı
  değiştiriyor. Orta Blok / Doğu Havza'da Bird %74 kıta yarığı (Orta Blok batıya, Doğu Havza kuzeybatıya,
  aradaki sınır onları ayırıyor).
- **Kuzey / Ada Bloğu:** amaçlanan ayrılma, Bird %45 sırt + %5 yarık, %29 dalma. Ada güneye 0,7 cm/yıl
  gidiyor; adanın kuzeyi ayrılıyor ama güneybatı kesimde Kuzey Levhası adanın güneyinde kaldığı için
  aynı hareket yakınlaşma oluyor.
- Uyanlar: Mor Sıradağları (%81), Sarı Sıradağları (%100, kıyı kesimi dalma), Doğu Hendeği (%100), Ada Hendeği
  (%74), Güneydoğu Kanalı (%71), Kanal fayı (%63).
- Yer tutucu sınırlar (8, 9, 10 ile) görüntüde çizgi olarak var ama çerçeve kenarında; kürede yerleri eski
  modelden, karşılaştırılmadı.

## 8. DURUM.md (18-22 Aralık 2026; 22 Aralık'ta arşive taşındı)

Bölümler taşındığı gün olduğu gibi; içindeki "main'de" ve "Yayında" başlıkları o günkü durumdur.

### Doğal koridor görünümü (22 Aralık, dal `koridor-gorunum`; 22 Aralık'ta main'e alındı)

Sahibi: "Doğal koridorlar görünümünü daha okunabilir hale getirelim". Görselle sorulan üç seçenekten "A: Bant,
karartılmış zemin": veri aynı, kara karartılır, yoğunluk magma rampasıyla. Yalnız uygulama değişti; test 79/79.

### Tekne rotası (21 Aralık, dal `tekne-rota`; 22 Aralık'ta main'e alındı)

Sahibi: "Ulaşım sekmesinde tekne gemi olayının daha iyi çalışmasını sağlayalım. Her nehre akış yönüne göre ve akış hızına
göre dönemin şartlarına uygun şekilde bir hız yapalım. Aynı zamanda bunlar gerçekten nehir kolunu takip etsin, göllerde
vesaire de çalışsın, denizde okyanusta da". Nehir ağı `data/ulasim_nehir.json` (su.json kollarından, 23.475 kenar): tekne
kolun hücre sırasıyla gider, rota çizgisi kolun eğrisini izler. Akış hızı aylık debi ve yatak eğiminden (Manning, ortanca
~1,1 m/s); tekne hızı akış hızından (sabit güçlü çekme ya da kürek; Ren çekme teknesine ayarlı): akıntı yönünde ortanca 73,
karşı 23 km/gün. Debi 100 m³/s altı, akış 3 m/s üstü (çağlayan) ve donuk ay kapalı. Göller ızgarada korunur (65 gölün
hepsi), nehir ağzı ve göl çıkışı göle bağlı; nehirden denize geçiş gemi değişimi (1 gün). Deniz kuralı değişmedi (CLIWOC
yelkenlisi). Tarayıcı ve üretici tekne rotalarında da aynı süre (46 denetim süresi, 14'ü kol boyunca).
Sahibi rotanın "bazen karaya kaydığını" söyledi; nedenler (kapalı kesim, yürümenin çekilmekten hızlı olması) görselle
sorulunca "C: Nehirde kal" ve "Evet, göster" seçti: tekne kipinde kara hızı yayanın üçte biri (rota nehirde kalır), kartta
ayak başına karadaki yolun nedeni (nehir donuk, debi düşük, çağlayan, kestirme, nehre ya da kıyıya varış), haritada ayın
kapalı kesimleri kesik gri. Bedeli: donuk aylarda tekne yolculuğu çok uzar (örnek 650 km: Ağustos 19, Nisan 192 gün). Test 79/79.
22 Aralık, sahibi: "Ani yükseklik farkından dolayı olan bazı yerler çok bozuyor. Bunun elle yapılmış olduğunu unutma."
Akış hızı artık süreklilikle (genişlik w = 7,2 Q^0,5, derinlik eğimden çözülür; dik yatak sığlaşır): yıllık çağlayan
22.283 km'den 2.770 km'ye, Ağustos'ta ovada (300 m altı) 8.281 km'den 1.221 km'ye.
Bilinen: büyük menderesi karadan kestirebilir;
bazı büyük nehirlerin yayladan denize indiği son kesim çağlayan sayılıp kapalı. Ayrıntı `uretim/ulasim/README.md` "Nehir".

### Ulaşım düzeni (21 Aralık, dal `ulasim-gorunum`; 21 Aralık'ta main'e alındı)

Sahibi: "görüntü olarak çok aklıma yatmadı, erişilebilirlik olarak da sıkıntılı kullanımı. Ay değiştirmek sorun oluyor,
nokta koyduktan sonra kaldırmak sorun oluyor, ... gelen şey her yeri kaplıyor". Süre bantları kaldırıldı (görselle
sorulan dört seçenekten "D: Bant yok"); haritanın altında kart (toplam, ayaklar, Geri al, Temizle, araç); ay cetveli
ulaşımda; noktaya dokunmak kaldırır; dokunuş balon ya da iklim kartı açmaz. Test 78/78. Önizleme
`ulasim-gorunum-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Ayrıntı `uretim/ulasim/README.md` "Uygulama".

### main'de: ulaşım katmanı (20 Aralık, sahibi "Maine al"; dal `ulasim`)

Sahibi: "yürüyüş hesaplama olayı ... Ona bakalım. Direkt yapma ama"; kararlar (araçlar hepsi, görünümler hepsi, aylık,
yolsuz arazi), sonra "Başla". Araştırma `belge/arastirma/ULASIM.md` (dal `ulasim-arastirma`, `ulasim` onu içerir); yöntem,
sayılar ve VARSAYIM listesi `uretim/ulasim/README.md`. Gerçek Dünya ayarı `gercek/uret/ulasim_ayar.py` ->
`uretim/ulasim/ayar.json` (yelkenli hızı CLIWOC'a uydurulmuş R² 0,88; sefer sınamasında ortanca mutlak log hata 0,23,
kıyas 0,30; eğim ölçeği SRTM karolarında 2,57; deniz buzu eşiği OISST'de -1,1 °C). Dünyam `uretim/ulasim/ulasim.py` ->
`data/ulasim*.png`, `ulasim.json`. Uygulamada İnsan > Ulaşım: süre ve yol (telefonda anlık Dijkstra; sahibi "çizgiler benim koyduğum
noktalardan teker teker hesaplansın": her dokunuş yeni nokta, yol noktadan noktaya, toplam ayakların toplamı), geçilebilirlik,
doğal koridorlar; araç ve ay seçicisi. Test 76/76 (dört yeni: çok noktalı yol da; tarayıcı süreleri üreticinin denetimiyle aynı, dokununca süre ve
yol, koridor). Önizleme `ulasim-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Açık: telefonda hız ve görünüm gözle
denenmedi (su kipi CPU 4 kat yavaşlatmada 6,6 s); kara hızlarının gözlem sınaması yok; CLIWOC gemileri 1750-1854'ün,
sahibin çağından hızlı olabilir.

### main'de: doğal tehlikeler ve deprem fayları (20 Aralık, sahibi "Maine al"; `tehlike`, `tehlike-fay` dalları)

Sahibi: "Depremleri gerçekçi fay hattı şeklinde yapmayı deneyelim"; görselle "D". Deprem göstergesine fay terimi
eklendi (GEM etkin fay veritabanıyla gerçek Dünya'da ayarlı; Spearman 0,60 → 0,73); Dünyam'da faylar kıtasal levha
sınırları ve deformasyon kuşağındaki dağ önleri (VARSAYIM: gerçek fayları rastgeleden ~2 kat iyi bulur). Fay izleri
deprem haritasında çizgi. Önizleme `tehlike-fay-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Ayrıntı
`uretim/tehlike/README.md` "Faylar".

### main'de: `tehlike` (18-19 Aralık; 20 Aralık'ta main'e alındı)

Sahibi "Başla", "Devam et". On tehlike ve uygulama katmanı (Yeryüzü > Tehlike) hazır; önizleme
`tehlike-dunyam-atlas-mobil.qarb0natalha2434.workers.dev`. Kurallar `uretim/tehlike/kural.py`, gerçek Dünya ayarı
`gercek/uret/tehlike_ayar.py` -> `uretim/tehlike/ayar.json`, Dünyam `uretim/tehlike/tehlike.py` -> `data/tehlike*.png`,
`tehlike.json`. Gözlemle ayarlı: deprem (GEM), volkan (GVP), tsunami (NOAA), taşkın (JRC), yangın (GFED5), tropik fırtına
(IBTrACS), fırtına (NCEP; uyum zayıf, kara Spearman 0,30), heyelan (NASA yöntemi, makalenin sınıf payları). Gözlemsiz
VARSAYIM kural: çığ, ani sel. Sahibinin 19 Aralık kararları uygulandı (eşik mutlak, tsunami 10 km/20 m, birleşikte en yüksek
tehlike, gruplu iki satır). Görünüm görselle (sahibi "Görüntüler çok aşırı sade ve düz"): tek tehlikede çok düşük boyanmaz, gri kabartmalı zemin, açıktan koyuya; birleşikte yalnız yüksek ve çok yüksek (`belge/arastirma/TEHLIKE.md` §3.1). Test 72/72. Yapılmayan: Gerçek Dünya atlasında tehlike haritası; birleşik haritada lejant süzgeci
ve uzak ölçek genel haritası. Ayrıntı ve bütün varsayımlar `uretim/tehlike/README.md`.

### main'de: `tehlike-arastirma` (18 Aralık; 20 Aralık'ta main'e alındı)

Sahibi: yeni katman olarak doğal tehlikeler ("3 mantıklı"); bileşenler deprem, volkan, tsunami, tropik fırtına, taşkın,
heyelan ve "Toprak kayması, sel, yangın, çığ, fırtına gibi şeyler de"; görünüm birleşik ve tek tek ("İkisi de"); Gerçek
Dünya'da ayar ("Evet"). Araştırma ve plan `belge/arastirma/TEHLIKE.md` (on bileşen, her birinin girdisi, kuralı, gözlem
verisi ve zayıflığı; önerilen sıra). Kod yazılmadı.

### Yayında: 18 Aralık küçük işler (hepsi main'de)

- **`maden-gri`** (sahibi: "maden katmanında belli birşey olmayan yerler şuan beyaz, çok göz alıyor"; görselle "B: Açık gri",
  sonra "Bir ton daha karart"): maden ili olmayan zemin krem beyaz (232, 228, 219) → gri (128, 128, 126). Yalnız palet ve
  `maden.json` `bos.renk` değişti; aile renkleri aynı (`uretim/maden/README.md` "Renkler").
- **`karar-18-aralik`** (sahibi: "İki kararı da sor"; görselle seçti): tür zenginliği eşikleri gerçek Dünya'ya ayarlı
  (0,30 / 0,77 / 0,82 / 0,92; Dünyam'da yüksek ve çok yüksek %18,6 → %0,7; Gerçek Dünya atlasında model döşemeleri yeniden
  sınıflandı, gözlem 0,2 adımla kaldı, sınıf uyumu %51,1 → %63,9; `uretim/hayvan/README.md`). Derin Göl Yarığı ve Mavi
  Dağlar kireçtaşı varsayımları karar oldu, kod değişmedi (`uretim/kaya/README.md`).
- **`belge-18-aralik`**: eski DURUM bölümleri ve geçersiz tektonik turları arşive (`belge/gecmis/GUNLUK.md` §6, §7).
- **`belge-18-aralik-2`** (sahibi: "Dokümanları güncelle.", sonra "Maine al"): DURUM ve `gercek/README.md` bu işlere göre.

### Yayında: `tektonik-son` (18 Aralık main'e alındı, sahibi: "Maine al"; `main` (maden-arastirma) üstüne)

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

## 9. DURUM.md (23-25 Aralık 2026; 25 Aralık'ta arşive taşındı)

Bölüm taşındığı gün olduğu gibi.

### Dünyam'ın kendi hayvanları (main'e 25 Aralık'ta alındı, dal `hayvan-turleri`; sahibi: "main'e al")

Sahibi: "Onaylıyorum, atlasa eklemeye başla" (beş örnek ekrandan sonra). 118 yaşayan, 2 sönen tür. Yöntem ve varsayımlar
`uretim/hayvan/README.md`, arayüz `uygulama/README.md`.
- "Kaç tür" haritası "Tür zenginliği"nin yerine geçti; balonda üç resim; kartta türler üstte, iklim altta; hayvan sayfası; 12
  dönemlik göç haritası; bütün hayvanlar listesi (arama, süzgeç).
- İkinci tur (sahibi: "Biraz daha geliştirilebilir gibi hissediyorum", örnek ekranlardan sonra "Onaylıyorum, dala ekle"): göç haritasında dönem cümlesi, renk açıklaması ve yeni varılan yer, tarih satırlarında küçük harita.
- Üçüncü tur (sahibi: "Haritada kart çıkma işi kalksın, 4 ve 5 i de yap"): haritadaki hayvan resimleri kalktı; hayvan sayfasında
  resmin altındaki "Boyu" düğmesine insanla boy karşılaştırması (beş türde tahmin) ve besin zinciri (avları, düşmanları; çıkarım) geldi. 120 kesik resim ~3,5 MB, açıldıkça iner.
- Dördüncü tur (sahibi: "Uzun uzun açıklamalar yerine daha kompakt şekilde daha çok bilgi", taslaktan sonra "Onaylıyorum, dala ekle"): uzun
  tarifin yerine 120 türe yaşayış künyesi (`uretim/hayvan/tur/kunye.txt`, çoğu tahmin); tarif kapalı "Görünüşü"nde.
- `sw.js` `AD` v43: 120 küçük resim (~1 MB) uygulamayla iner; büyük resim ve dönem haritası açıldıkça iner, sonra çevrimdışı durur.
- Denenmedi: gerçek telefonda dokunuş ve akıcılık.
- Kusurlar (25 Aralık, dal `hayvan-kusur`; sahibi: "Bu kusurları düzelt"): kutuda ağırlık iki kez yazmıyor; atlas değişip yerler
  yenilenmediyse hayvan ekranlarında uyarı (`uretim/hayvan/iz.py`).
- **Sıradaki:** insan konusu, ayrı ve en sona (sahibinin kararı).

## 10. DURUM.md (23-26 Aralık 2026; 26 Aralık'ta arşive taşındı)

Maddeler taşındığı gün olduğu gibi; hepsi main'de.

- **Gök kipi** (23 Aralık, dal `claude/sharp-planck-w1fupv`; karttaki "Buradan göğe bak" ya da haritadaki ay düğmesi): üç ay, evreler,
  tutulmalar, zaman kadranı ve akış hızı, uzay görünümü (`uzay.js`), atlas verisinden 3B zemin (`arazi.js`). Yöntem
  `uretim/gok/README.md`, arayüz ve sahibinin istekleri `uygulama/README.md`. Denenmedi: gerçek
  telefonda dokunuş ve akıcılık. Sahibinin kararı: ayların adları (şimdilik iç, orta, büyük), takvimin başlangıcı.
- **Gök kipinin zemini yeniden** (25 Aralık, main'de): 70 görünüm türünün her biri kendi sahnesiyle
  (`arazi_tur.js`), gerçek nehir ve göllerle, gölge, bulut, mevsim ve karla. Neyin veri neyin varsayım olduğu `uygulama/README.md` →
  "Arazi". Ekran kartı iki kareden fazla gerideyse yeni kare beklenir (`mesgul`).
  Hız turu (25 Aralık, dal `claude/sharp-planck-w1fupv`): `uygulama/README.md` → "Arazi", "Hız".
  Denenmedi: gerçek telefonda akıcılık. Bitki resimleri işlemcide
  boyanır (`willReadFrequently`): ekran kartında boyanınca ilk kare ekran kartsız makinede 9-22 sn bekliyordu.
- **Gök olayları haritada** (23 Aralık; `tutulma.js`; karttaki "Tutulma yolları" ya da olay listesindeki "Haritada"): güneş tutulmasının
  yolu, örtülme eğrileri, yürüyen gölge; ay tutulması ve üç ayın buluşması nereden görünür; "En iyi yere git", "Buradan izle". Yalnız
  büyük ayın tutulmaları. Üç ayın birden Güneş'in önünden geçişi 1000 yılda yok, ortalama 4000 yılda bir; olay
  listesinde sıklığı ve takvim dışı örneği ("Örneği izle", `gok_ornek.json`) var (`uretim/gok/README.md`; 25 Aralık'ta main'e alındı). Denenmedi: gerçek telefon.
- **Kıyı ve renk sınırları yakında** (23 Aralık, dal `kiyi-keskin`): kıyı 10 km'lik tuval yerine sahibin 16k
  haritasından, ince girinti üretilmiş; sınıf sınırları eğri. Ayrıntı `uygulama/README.md`. Denenmedi: gerçek telefonda akıcılık.
- **Yatak değiştirme riski** (23 Aralık, dal `yatak-degistirme`): Tehlike > Su > Yatak, nehirler sınıf renginde, nehir
  kartında cümle. Gerçek Dünya'da 174 olaya ayarlı. Yöntem `uretim/tehlike/README.md`.
- **Dünyam'ın kendi hayvanları** (25 Aralık, dallar `hayvan-turleri`, `hayvan-kusur`): 118 yaşayan, 2 sönen tür. "Kaç tür" haritası, yer
  kartında türler, hayvan sayfası (resim, insanla boy, künye, besin zinciri), 12 dönemlik göç haritası, "Bütün hayvanlar" listesi.
  Yerler `goc-ve-evrim-simulasyonu` reposunda bu atlastan hesaplandı; atlas değişirse uygulama "yerleri eski" yazar
  (`uretim/hayvan/iz.py`). Yöntem ve varsayımlar `uretim/hayvan/README.md`, arayüz `uygulama/README.md`.
- **Deniz hayvanları** (26 Aralık, dal `hayvan-turleri`, main'de; sahibi: "Onaylıyorum, dala ekle"): 23 tür. Denize dokununca balon ve
  kart, "Deniz" süzgeci, hayvan sayfası, denizi boyayan göç haritası. Yöntem, varsayım ve sınırlar `uretim/hayvan/README.md` → "Deniz hayvanları".
  Bekleyen: Desmostylus ve dev deniz kaplumbağasının yeni resimleri (eskileri geçici). Denenmedi: gerçek telefon.
  Dal `deniz-kusur` (main'de; sahibi: "Bu kusurları düzelt"): avcı balinanın yerine 100 km avlanma payı, haritanın kenarı solar.
- **Göl hayvanları** (26 Aralık, dal `hayvan-turleri`, main'de; sahibi: "Ekle"): 6 tür. Göle ya da semenderin ırmağına dokununca liste, "Göl" süzgeci,
  hayvan sayfası, göle yaklaşan göç haritası. Yöntem ve varsayımlar `uretim/hayvan/README.md` → "Göl hayvanları". Denenmedi: gerçek telefon.
- **Zemin kusurları** (26 Aralık, dal `zemin-kusur`, main'de; sahibi: "Bu kusurları düzelt"): yamaca yapışık göletler, gökteki
  çapraz çizgiler, fiyort, kum denizi (sırtlar yumuşak, keskin sırtlı kumul yok). Ne değişti: `uygulama/README.md` → "Arazi", "Su düz durur". Denenmedi: gerçek telefon.
- **Gerçek Dünya'da "Buradan bak"** (26 Aralık, dal `gercek-bakis`, main'de; sahibi: "Bunun bir benzerini gerçek dünya atlasına da
  uygulamak istiyorum. Gerçek görüntülerle"): uydu görüntülü 3B arazi, gerçek Güneş, Ay ve yıldızlar, yörenin fotoğrafları. Yöntem
  `gercek/README.md` → "Buradan bak". Sahibi telefonda baktı: "daha yüksek çözünürlüklü ve okunabilir olsun… fotolar çok alakasız": Esri
  anahtarıyla ~1 m görüntü, yer adları, fotoğraf seçimi yeniden yazıldı. Sahibi kendi anahtarını girdi, "Tamam oldu"; anahtar main'in
  adresinde bir kez daha girilecek. Fotoğraflar artık en yakından uzağa dizilir.
- **İnsan** (28 Aralık, dal `insan-cagi`; 31 Aralık'ta main'e alındı, sahibi: "main'e al"): hayvan tarihi 12 dönemden 17'ye çıktı, 5,65 milyon yıl
  önceden başlar, bugün insanın çağı (sahibi: "Onaylıyorum, tarihleri kaydır ve insanı haritaya koy"). İnsanın yoğunluk haritası, sayfası ve
  geçmişi; on halk haritada numarayla, her birinin sulu boya çizimi ve künyesi (sahibi: "Onaylıyorum, dala ekle"). Dal beklerken main'e
  giren açılış ve kaydırma işleriyle birleştirildi, insan katmanı aynı yükleme yolunu kullanıyor. `uretim/insan/README.md`.
- **On birinci halk** (1 Ocak, dal `on-birinci-halk`, aynı gün main'e alındı): sahibi 8 ile 10 arasındaki büyük nehir havzasını işaretledi ("Şu kısmı çok mu göz ardı
  ediyoruz sanki?"). Merkez havzadaki nüfusun ağırlık noktası (9,5° B 45,5° K); 85 bin kişi, 8 175'ten 130'a, 10 195'ten 160'a iner. Dayanağı
  tür reposunda `tarim-07-havza-denetimi.md`, görünüşü `insan-51-halklar.md`.
