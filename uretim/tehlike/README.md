# Doğal tehlikeler

Sahibinin isteği (18 Aralık): yeni katman "3 mantıklı" (doğal tehlikeler); bileşenler "Deprem ve volkan, Tsunami, Tropik
fırtına, Taşkın ve heyelan, Toprak kayması, sel, yangın, çığ, fırtına gibi şeyler de olsun isterim"; görünüm "İkisi de"
(birleşik harita ve tek tek); Gerçek Dünya "Evet, kurallar orada ayarlansın"; sonra "Başla", "Devam et". Araştırma, kaynaklar
ve sıra `belge/arastirma/TEHLIKE.md`'de; bu belge yöntemi, sayıları ve varsayımları tutar.

**Durum (19 Aralık):** on tehlike ve uygulama katmanı hazır (dalda `tehlike`). Gerçek Dünya atlasında tehlike katmanı yok
(kurallar orada ayarlandı, harita olarak gösterilmiyor).

```
python -I gercek/uret/tehlike_ayar.py            # ~20 dk; deprem, volkan, tsunami -> uretim/tehlike/ayar.json (ham veri gerekir)
python -I gercek/uret/tehlike_ayar.py --tsunami  # ~15 sn; yalnız bir bölüm; öbürleri: --taskin --yangin --tropik
python -I gercek/uret/tehlike_ayar.py --heyelan  #   --heyelan --cig --firtina --sel --fay (her biri 0,5-10 dk; ayar.json'un öbür
                                                 #   bölümleri korunur)
python uretim/tehlike/tehlike.py                 # ~1 dk; Dünyam -> data/tehlike*.png, data/tehlike.json
python gercek/uret/yatak_ayar.py                 # ~30 sn; yatak değiştirme ayarı -> ayar.json "yatak"
python uretim/tehlike/yatak.py                   # ~1 dk; Dünyam -> data/tehlike_yatak.json, .png (nehir ağı değişince)
```

Dosyalar: `kural.py` (kurallar; Dünyam ve gerçek Dünya aynı kodu çağırır), `ayar.json` (gerçek Dünya'da uydurulan
katsayılar ve sınıf eşikleri; ara ürün, izlenir, elle düzenlenmez), `tehlike.py` (Dünyam üreticisi). Girdiler: tektonik
(`uretim/tektonik/sinirlar.geojson`: Bird sınıfı, yaklaşma ve yanal hız cm/yıl, üst levha), kaya ızgarası ve ince yükseklik
(`data/kaya_veri.png`, `kaya.json`, `maden.oku`), sahibin volkanları (`girdi/tektonik/tarih.json` yer_sekilleri.volkanlar),
nehirler (`data/su.json`), motorun bugünkü iklimi 0,25° (`uretim/buzul/_iklim_bugun025.npz`: sıcaklık, yağış, rüzgâr) ve
deniz yüzeyi sıcaklığı (`data/dolasim.png`). Tektonik, kaya, su ya da iklim değişince yeniden koşulur. ayar.json yalnız kural.py değişince yeniden üretilir (ham veri bulutta
indirilebilir; `gercek/README.md`).

Çıktı (ince ızgara, kaya ile aynı): `data/tehlike_<ad>.png` her tehlikenin paletli haritası (deniz saydam, 0 boş zemin
maden katmanının grisi, 1-5 açıktan koyuya), `data/tehlike_birlesik.png`, kart için `data/tehlike_veri.png` (R = deprem·36 +
volkan·6 + tsunami, G = heyelan·36 + çığ·6 + taşkın, B = sel·36 + tropik·6 + fırtına) ve `tehlike_veri2.png` (yangın; on
tehlike 24 bite sığmıyor), `data/tehlike.json` (adlar, renkler, tonlar, açıklamalar, alan ağırlıklı paylar, birleşik
payları). Sınıflar göreli: 1 çok düşük … 5 çok yüksek, 0 yok. Bir
sınıfın Dünyam'da gerçek Dünya'dakiyle aynı anlama gelmesi için eşikler Dünya'da gözlemin sınıf paylarına getirilir, aynı
eşik Dünyam'a uygulanır (tür zenginliğindeki gibi).

## Sahibinin kararları (19 Aralık)

- **Eşik mutlak:** "Mutlak eşik kalsın". Gerçek Dünya'nın eşiği Dünyam'a aynen uygulanır; Dünyam'ın yavaş levhaları daha
  az tehlike demektir, sınıf 5 Dünya'da da 5 olacak yer demektir. Paylar Dünya'ya eşitlenmez.
- **Tsunami şeridi:** "10 km, 20 m kalsın" (aşağıdaki tsunami kuralı artık sahibinin kararı).
- **Birleşik harita:** "En yüksek tehlike". Hücre en yüksek sınıflı tehlikenin rengini, sınıfı tonla alır; eşitlikte sıra
  deprem, tsunami, volkan, tropik fırtına, taşkın, sel, heyelan, çığ, yangın, fırtına. Kart hepsini sıralar.
- **Görünüm (görselle, 19 Aralık):** tek tehlikede "B": çok düşük ve yok boyanmaz, açık gri zemin (176, 172, 164) kabartmayı
  gösterir; düşükten çok yükseğe açıktan koyuya (deprem ColorBrewer YlOrRd, öbürleri kendi renginin beyazla %30 ve %62
  karışığı, kendisi, %60'a koyulaşmışı). Birleşikte "C": yalnız yüksek ve çok yüksek boyanır (`BIRLESIK_ESIK` 4). Gerekçe
  `belge/arastirma/TEHLIKE.md` §3.1: eski görünümde çok düşük sınıf karanın %58'ini beyaza yakın pembeye boyuyor, kabartmayı
  bastırıyordu; birleşikte on renk dört tonla karışınca harita alacalı ve okunmazdı.
- **Görünüm seçici:** "Gruplu iki satır": üstte Birleşik | Yer | Su | Hava, altta seçilen grubun tehlikeleri (Yer: deprem,
  volkan, tsunami, heyelan, çığ; Su: taşkın, sel; Hava: tropik fırtına, fırtına, yangın).

## Ortak: sınır noktaları

Levha sınırı ~10 km'lik noktalara bölünür; her noktada uzunluk, göreli hız (mm/yıl), Bird (2003) sınıfı ve dalma sınırında
üst levhanın hangi yanda olduğu. Dünyam'ın hızları gerçek Dünya'dan yavaş (dalmada ortanca 22 mm/yıl, PB2002'de 63): hız
kurallara girdiği için Dünyam'ın dalma kıyıları aynı geometride Dünya'dakinden biraz daha az tehlikeli çıkar. Bu kuraldan
gelir, bir ayar değildir.

## Deprem

Kural (Bird ve Kagan 2004'ün tektonik yarısı): gösterge = taban + Σ L · e^(a_sınıf) · v^b · e^(-d / r_sınıf). Gözlem: GEM
Küresel Deprem Tehlike Haritası v2023.1, 475 yıllık tekrar, kaya zemin en büyük yer ivmesi (PGA), 0,25°'ye ortalanmış;
GEM'in kapsadığı kara (~60°G'nin kuzeyi). Katsayılar log(PGA) ile log(gösterge) arasındaki doğrusal bağın alan ağırlıklı
kalanını en aza indirir (Powell).

| sınıf | SUB | CCB | OCB | CRB | CTF | OTF | OSR |
|---|---|---|---|---|---|---|---|
| ağırlık (e^a) | 1 | 0,023 | 0 | 0,085 | 0,43 | 1,95 | 0,75 |
| r (km) | 77 | 225 | – | 101 | 33 | 32 | 12 |

Hız üssü b = 1,36. Sınıf sınırları **VARSAYIM**: GEM ivmesi 0,05, 0,1, 0,2, 0,4 g (gözlem payı %54, 15, 15, 11, 4).
Gerçek Dünya karasında model sınıfı %55,9 tam, %86 bir sınıf farkla tutar; Spearman 0,60, log PGA'da R² 0,44. Hata nerede:
Tibet, İran, Orta Asya ve Batı ABD'nin sınırdan uzak geniş deformasyonu düşük; Doğu Afrika yarığı düşük; PB2002'nin Amur
levhası sınırı (Moğolistan-Çin) gözlemde olmayan bir kuşak çizer. Geçmiş deprem kataloğu (GEAR1'in öbür yarısı) Dünyam'da
yok; kıta içi depremler gelmez.

Bu levha sınırı terimi tek başına Dünyam'da sınırlara koşut geniş, düzgün bantlar çizer. 20 Aralık'tan beri üstüne fay
terimi eklenir (aşağıda); Dünyam payları fay teriminden sonraki.

### Faylar (20 Aralık)

Sahibi: "Depremleri gerçekçi fay hattı şeklinde yapmayı deneyelim"; dört seçenek görselle sunuldu, seçim "D" (fayları
izleyen tehlike ve fay izleri haritada çizgi). Kural (`kural.fay_terim`): gösterge = levha sınırı terimi + Σ L · e^a · s^b
· e^(-√(d² + h²) / r); L fay parçasının uzunluğu (km), s kayma hızı (mm/yıl), d uzaklık. Gerçek Dünya ayarı
(`tehlike_ayar.py --fay`): GEM Küresel Etkin Fay veritabanı (GAF-DB; sırt ve dalma arayüzü dışında 13.700 fay, ~203.000
nokta; kayma hızı yoksa veritabanının ortancası 1 mm/yıl), GEM PGA'ya 0,1°'de (her dördüncü kara hücresi), levha sınırı
terimi sabit. Sonuç: a 2,10, r 72,8 km, b 0,81, h 15,4 km. Uyum: R² 0,436'dan 0,613'e, Spearman 0,599'dan 0,733'e; sınıf
tam tutma %65 (eskisi %56), bir sınıf farkla %94 (eskisi %86). Eşikler yeniden gözlem paylarına getirildi.

Dünyam'da fay izi verisi yok; iki kaynaktan kurulur:
- **Levha sınırı fayları** (`kural.sinir_faylari`): kıtasal sınırlar (CCB, CRB, CTF) fay sayılır. Kayma = sınır hızı × gerçek
  Dünya'da o sınıf sınırın 25 km içindeki GAF faylarının toplam kayma payı (CTF 0,29, CCB 0,16, CRB 0,12).
- **Dağ önü fayları** (`kural.kenar_faylari`, **VARSAYIM**): deformasyon kuşağında (sınırdan 25 km öte, beklenen fay
  yoğunluğu sıfırdan büyük) kabartmanın Canny kenarları: ~1/15° ızgarada 3 hücre düzgünleştirme, kuşaktaki eğim
  büyüklüğünün %85 yüzdeliği üstü, 60 km'den uzun çizgiler. Kayma, gerçek Dünya'nın "sınıf ve sınıra uzaklığa göre fay
  kayması yoğunluğu" tablosundan (ayar.json `deprem_fay.yogunluk`, sınır hızıyla çarpılır; çarpışmada 1.200 km'ye
  uzanır, dönüşüm fayında 500 km'de söner) yakındaki kenarlara paylaştırılır. Gerçek Dünya'da aynı kural: kenarların
  %26'sı bir GAF fayına 10 km içinde (kuşakta rastgele hücrede %12,5, yani ~2 kat); GAF faylarının %14'ü bir kenara 10 km
  içinde. Yani bölgesel yoğunluk Dünya'ya ayarlı, tek tek fay izleri değil; dağ önü fayı olmayan bir yerde fay çizilebilir,
  gerçek bir fayın yeri kaçabilir.

**Birlikte ayar denendi, kullanılmıyor (20 Aralık).** Sahibi: "Levha sınırı kuralını fay terimiyle birlikte yeniden
ayarla". `tehlike_ayar.py --fay --birlikte` levha sınırı teriminin 13 katsayısını (SUB ağırlığı ölçek, OCB sıfır) fay
teriminin 4 katsayısıyla aynı Powell aramasında çözer (2.380 değerlendirme, ~40 dk). Sonuç: R² 0,613'ten yalnız 0,621'e;
sınır menzilleri daralmadı, biraz genişledi (SUB 77 → 95 km, CTF 33 → 50 km, taban 7,8 → 31); fay menzili 73 km'den 226
km'ye, h 15 → 46 km. GEM haritası (yumuşatılmış sismisiteyi de içerir) geniş kuşakları seviyor; 226 km ise hesabın 100
km'lik fay kesmesini (`FAY_MENZIL`) aşar ve fayların çevresinde 100 km'de birden biten lekeler çizer. Dünyam haritası
gözle neredeyse aynıydı. Sahibi görselle: "Öncekine dön". Varsayılan `--fay` levha sınırı terimini sabit tutar.

Dünyam'da 1.110 sınır fayı noktası, 9.400 dağ önü fayı noktası. Payları (alan ağırlıklı, 1-5): %57, 21, 14, 7, 2 (fay
teriminden önce %58, 11, 15, 13, 3: çok yüksek ve yüksek fayların çevresine daralır). `data/tehlike_deprem.png`'de
palet 7 dağ önü fayı, 8 fay sayılan levha sınırı (CCB, CRB, CTF, SUB, OCB) çizgisi; lejantta "Dağ önü fayı (VARSAYIM)" ve
"Levha sınırı". Denizdeki sınır çizgisi uygulamada görünmez (katman yalnız karada çizilir).

## Volkan

Kural: volkanlar Poisson nokta süreci; yoğunluk = taban + dalma yayı (üst levha yanında, hendekten mu geride, sigma
genişlikte Gauss halka, v^b ile) + dalan levha yanı + çarpışma, kıta yarığı ve sırt (uzaklıkla üstel). Gözlem: Smithsonian
GVP Holosen volkanları (1.209; 949'u 50 km içinde bir kara hücresinde). Halka şekli ve menziller ızgarada taranır, her
şekilde katsayılar negatif olmayan EM ile en büyük olabilirliğe getirilir. Sonuç: mu = 300 km, sigma = 75 km, b = 1,5
(Syracuse ve Abers 2006 yay ile hendek arasını 240 ± 62 km ölçmüştü; GVP'de üst yandaki volkanların uzaklık dağılımı
150-325 km'de yoğun). Çarpışma katkısı sıfıra iner (Dünya'daki çarpışma volkanlarını sınır geometrisi açıklamıyor); dalan
yan zayıf, yarık r = 25 km, sırt r = 50 km.

Gözlem sınıfı en yakın etkin volkana uzaklıktan (çekirdek e^(-d/50 km) toplamı), **VARSAYIM** sınırlar 200, 150, 100,
50 km ve "birden çok volkan yakın" (toplam ≥ 1,5); gözlem payı %83 yok, 3, 4, 4, 4, 2. Model %78,7 tam, %87 bir sınıf
farkla tutar ama bunun çoğu boş alandır: volkanlı hücrelerde %18,5 tam, %56 bir sınıf farkla. Model kuşağın yerini verir
(en yüksek sınıfta %41 tam, %81 bir farkla), kuşak içinde hangi dağın etkin olduğunu bilemez.

Dünyam'da sahibin `tarih.json`'a koyduğu volkanlar gözlenen volkan sayılır: hücre, modelin sınıfı ile bu volkanlardan
gelen gözlem sınıfının büyüğünü alır. Doğu kıyısındaki volkanlar modelin en yüksek kuşağına düşer; iç güneydeki iki volkan
yalnız kendi çevresini yükseltir (kara alanının %0,8'i). Dünyam payları (0-5): %77, 7, 8, 4, 4, 1.

## Tsunami

Kural: kaynak dalma noktaları (~50 km'lik kümeler); kıyı hücresine katkı L · v^b · e^(-d / r), yalnız büyük daire yolu açık
denizse (kaynak ve kıyı uçlarından 40 km hariç yolda kara yok; 2.000 km menzil). Gözlem: NOAA NCEI tarihsel tsunami
tırmanmaları (hazard-service API), 1900 ve sonrası, deprem kaynaklı, geçerlilik ≥ 3, tırmanma ≥ 1 m: 260 olay, 16.432
kayıt. Kıyı hücresinin (0,25°, denize komşu kara) gözlemi 50 km içindeki ayrı olay sayısı. **VARSAYIM** sınıf sınırları
1, 2, 3, 5, 8 olay (126 yılda); gözlem payı %82 yok, 11, 3, 2, 1, 0,4. r ve b Spearman ile taranır: r = 150 km, b = 1.
Model kıyı hücrelerinde %77 tam, %93 bir sınıf farkla; olaylı hücrelerde %19 tam, %72 bir farkla; Spearman 0,45. Pasifik
çevresini bulur. Gözlemde uzak kaynaklı tsunamiler (Hawaii) ve ölçüm yoğunluğu (Japonya) var; model ikisini de bilmez.
Heyelan ve volkan kaynaklı tsunamiler yok.

Dünyam'da kıyı hücreleri 0,1° kaba ızgarada okyanusa (kesit kenarına bağlı deniz) komşu kara; yol denetimi kaba karayla.
İnce ızgarada (sahibinin kararı, 19 Aralık): okyanusa komşu kara pikseli ve kıyıdan 10 km içindeki 20 m altı kara, en yakın kıyı hücresinin
sınıfını alır. Payı kıyı uzunluğuna göre (alan payı kıyı şeridi olduğu için küçük, %0,3): %80 yok, 15, 3, 2, 0,6, 0,1
(Dünya'da kıyı hücrelerinin %18'i tehlikeli). En yüksek sınıflar doğu kıyısında, Doğu Hendeği'nin karşısında; iç denizin
kıyıları (Ada Hendeği) düşük.

## Nehir taşkını

Kural: her debi bandı için (50, 200, 1.000, 5.000 m³/s) en yakın nehre uzaklık d ve nehirden yükseklik h (HAND benzeri);
gösterge = (Q/1000)^g · e^(-max(h,0)/h0) · e^(-d/d0), bantların en büyüğü. Gözlem: JRC GloFAS v2.1.2 (Baugh vd. 2024) 100 yıllık
taşkın haritası, 1/30° hücrede su altında kalan pay; nehirler HydroRIVERS (Lehner ve Grill 2013), yükseklik ETOPO 2022.
Sonuç h0 = 5 m, d0 = 20 km, g = 0,2 (debi üsleri sıfıra indi). **VARSAYIM** sınıf sınırları su altında kalan pay %5, 15, 30,
50, 75; gözlem payı %78 yok, 7, 5, 3, 3, 4. Model %71 tam, %84 bir sınıf farkla; taşkınlı hücrelerde %14 tam, %51; Spearman
0,46. Yerel engebe eklemek uyumu artırmadı. Dünyam (su.json'un ince nehirleri ve debileri): %72 yok, 8, 5, 5, 5, 6; taşkın
nehir boylarında, çöl kuşağında yok.

## Orman yangını

Kural: gösterge = ss(yıllık yağış; 200, 1.500 mm) · ss(kurak ay; 0, 8) · ss(en sıcak ay; 15, 20 °C) (ss yumuşak basamak).
Kurak ay: ortalaması 5 °C üstü ve yağışı yarım potansiyel buharlaşmanın (Oudin, FAO-56 atmosfer üstü ışınım) altında. Gözlem:
GFED5 yanan alan (Chen vd. 2023), 2001-2020, tarım ve ormansızlaştırma yangınları çıkarılmış; iklim WorldClim 2.1. Hepsi
0,25°'de. **VARSAYIM** sınırlar yıllık yanan pay ‰1, %1, %3, %10, %30; gözlem payı %46 yok, 21, 11, 10, 6, 6. Model %40 tam,
%78 bir farkla; yanan hücrelerde %22 tam, %70; Spearman 0,59. Dünyam: %45 yok, 22, 11, 10, 3, 9; en yüksek güneydeki savan
kuşağında.

## Tropik fırtına

Kural: 1°'de doğum = deniz yüzeyi sıcaklığı 26-28 °C arasında yumuşak basamak × enlem 8-15° arasında basamak, aylar
toplamı; iz çekirdeği doğumun batısına ve kutbuna sürüklenmiş Gauss (kutba 5°, genişlik 5°), karada kıyıdan uzaklıkla
e^(-d/100 km). Gözlem: IBTrACS (1980 ve sonrası, 2.066 kasırga), 100 km içinden geçen ≥ 64 kn fırtına, on yılda. **VARSAYIM**
sınırlar 0,1, 0,5, 1, 2, 4. Model %92 tam, %98 bir farkla (çoğu boş alan); fırtınalı hücrelerde %23 tam, %74; Spearman 0,39.
Hata: model fazla ekvatorda (Hindistan yüksek), Japonya ve ABD doğu kıyısı eksik (gerçek izler kuzeydoğuya döner, çekirdek
dönmez). Dünyam'da deniz yüzeyi sıcaklığı motorun (`data/dolasim.png`, atlas bölgesi; bölge dışı doğum yeri sayılmaz): kara
payı %2,6, 14-36°K kıyıları.

## Heyelan

Yöntem: NASA'nın küresel heyelan yatkınlığı haritası (Stanley ve Kirschbaum 2017, Nat Hazards 87). Kaya puanı ve faya uzaklık
bulanık gama ile (γ = 0,9), eğim çarpımla; makalenin orman kaybı ve yol girdileri insan etkisi olduğu için alınmadı, fay yerine
levha sınırları. Makalenin haritası indirilemedi (NASA'nın harita sunucusuna ağdan erişilemiyor) ve bulanık eşikleri (0,11,
0,49, 0,67, 0,75) kullanılamaz: makalenin eğimi 90 m'lik eğimin 1 km'deki en büyüğü, buradaki 1/30° ortalama eğim (gerçek
Dünya karasında ortanca 0,36°). Bu yüzden eşikler gerçek Dünya'da makalenin sınıf paylarına konur: her sınıf bir üsttekinin
iki katı, en yüksek %3 (piksel sayısıyla, makaledeki gibi; buzsuz kara 60°G-72°K). **VARSAYIM:** kaya puanları (makalenin
Tablo 3'ü yaşsız: genç volkanik 0,9-1, gevşek ve kırıntılı tortul 0,7-0,8, kristalin 0,2-0,4), eğim üyeliğinin orta noktası
3° ve üssü 2, fay ölçeği 400 km. Sonuç bu üçüne duyarsız: denetim noktalarında (1° içindeki ortalama sınıf, 0-4) Himalaya 3,0,
Japonya 3,1, Kafkas 2,7, And 2,4, Alpler 2,3, Apalaş 1,1, Doğu Brezilya 0,7; Sahra 0,2, Amazon, Kanada Kalkanı, Sibirya ovası 0.
Makalenin çok yüksek bulduğu Apalaş ve Doğu Brezilya düşük kalır: kaba eğim alçak, dik yamaçlı dağları göremiyor.
Dünyam'da (1-5; uygulamada çok düşük 1): %59, 28, 10, 2, 0,9; Dünyam'ın arazisi Dünya'dan pürüzsüz.

## Çığ

Küresel çığ gözlemi bulunamadı: kural **VARSAYIM**. Gösterge = eğim üyeliği (heyelanla aynı) × kar üyeliği; kar donlu
ayların (ortalaması 0 °C altı) yağışı, orta noktası 300 mm, üssü 2. Sınırlar 0,05, 0,15, 0,3, 0,5, 0,7. Gerçek Dünya
denetimi (WorldClim ve ETOPO, ~5 km; 0,7° içinde ortalama ve en yüksek sınıf): İskandinav 3,0/5, Kafkas 2,5/5, Alpler 2,2/5,
orta Şili Andları 2,1/5, Japon Alpleri 1,4/5, Kayalıklar 1,3/4, Tien Şan 0,9/4, Himalaya'nın güney yamacı 0,4/4; Sahra,
Amazon, Sibirya ovası 0. Dünyam'da motorun 0,25° iklimi ince yüksekliğe motorun düşüş oranıyla (5,2 K/km) indirilir: %8
karada çığ, kuzeydeki yüksek dağ kuşaklarında.

## Ani sel

Küresel ani sel gözlemi bulunamadı: kural **VARSAYIM**. Gösterge = en yağışlı ayın yağışı (orta 150 mm, üs 2) × 10 km
çevredeki en dik eğimin üyeliği. Sınırlar çığdaki gibi. Denetim (0,5° içinde ortalama ve en yüksek sınıf): Tayvan 4,7/5,
Kerala Ghatları 4,1/5, Himalaya eteği 4,0/5, Liguria 3,4/4, Doğu Karadeniz 2,5/4, Apalaş 1,4/2; Umman dağları 0,5/2, Teksas Tepe
Ülkesi 0/1. Kurak bölgelerin sağanak selleri (Teksas, Arabistan vadileri) aylık yağışla görülmez; bu bilinen eksik. Dünyam:
%71 yok, 15, 8, 5, 2, 0,6; dik ve yağışlı dağ yamaçlarında.

## Orta enlem fırtınası

Gözlem: NCEP/NCAR Reanalysis 1 (Kalnay vd. 1996, NOAA PSL), 6 saatlik 10 m rüzgâr 2011-2020; ızgara kutusu (1,875°) ortalaması
12 m/s'yi aşan gün, yılda (17 m/s, yani fırtına gücü, kara kutularında neredeyse hiç aşılmıyor). Kural: log(gün + 0,5) = a +
b · f·|∂T/∂y| + c · W + d · kıyıdan uzaklık; f·|∂T/∂y| en baroklin ayın meridyen sıcaklık eğimi (K/1000 km, |sin enlem| ile;
Eady büyümesinin kaba karşılığı), W en rüzgârlı ayın ortalama rüzgâr vektörünün boyu, ikisi de 1,875° ölçeğinde. W karada en
yakın denizden alınır: Dünyam motoru kara rüzgârını pürüzlülükle yavaşlatmıyor (orta enlem karasında ortanca 5,7 m/s, NCEP'te
2,7), olduğu gibi alınsa Dünyam'ın karası fırtınalı çıkardı. Uydurma deniz ve karada birlikte (en küçük kareler); yalnız
karada uydurulunca katsayılar fiziğe ters döndü (içeri gidildikçe fırtına artıyor), çünkü NCEP'in kara rüzgârını yüksek
yaylalar (Tibet, Moğolistan) belirliyor; yükseklik terimi de aynı nedenle alınmadı. Sonuç a = -0,51, b = 0,071, c = 0,39,
d = -0,80 (1.000 km başına). Sınıf eşikleri modelde gözlemin kara paylarına getirilir; **VARSAYIM** gün sınırları 0,5, 2, 5,
15, 40; gözlem payı %77 yok, 10, 5, 4, 2, 0,7. Uyum zayıf: kara Spearman 0,30 (bütün hücrelerde 0,48), %67 tam, %84 bir
farkla. Kıyıları (İskandinav, Patagonya, Yeni Zelanda) bulur, iç yaylaları ve Büyük Ovaları bulamaz. Dünyam: %65 yok, 20, 7, 5,
2, 0; iç denizin kuzey kıyısında ve doğu kıyısında, 35-45°K.

## Yatak değiştirme (23 Aralık)

Sahibi: hangi nehirler "stabil (en azından genellikle, nil gibi)", hangileri "tahmin edilemez (sarı nehir gibi)"; "Yatak
değiştirme riski olayına bakalım"; yeri görselle: "Tehlike katmanında". Alan değil nehir boyu boyanır; birleşik haritaya girmez.

Kural (`yatak_kural.py`, iki dünyada aynı kod): lojistik puan = çamur yoğunluğu (BQART akısı / debi) + ova payı (~15 km içinde
yataktan en çok 10 m yüksek kara) + 25-100 km yukarının eğimi (dağ eteği) + ±25 km eğim + ağza yakınlık (e^(-km/60)); kol boyunca
~±15 km düzlenir. Gözlem: Gearon vd. 2024 (Nature), Landsat'ta 174 yatak değişimi; 6 km içinde debisi 10 m³/s üstü nehir (HydroRIVERS)
bulunan 120 ayrı kesim. Ayırma gücü (AUC) 0,92; 60° × 3 kuşaklık bölge dışarıda bırakılınca 0,88. Sınıf sınırları gerçek Dünya nehir
boyunun %60, 85, 95'inde (**VARSAYIM**); olayların %57'si çok yüksek, %24'ü yüksek, %14'ü seyrek, %4'ü kararlıda. Sağlama: Sarı Nehir
ovası yüksek, deltası çok yüksek, Kosi yüksek, Pilcomayo çok yüksek; Asvan altında Nil seyrek, deltası çok yüksek; Tuna ve Amazon kararlı.

Dünyam (3 m³/s üstü; göllerin arkasındaki havzanın çamuru düşülür): nehir boyunun %49'u kararlı, %30 seyrek, %14 yüksek, %7 çok yüksek.

Sınırlar: sınıf görelidir, yıl olarak sıklık vermez. Kayaç hesaba katılmaz: Sarı Nehir'in çamuru lös yüzünden ~30 kg/m³, burada 1,3 çıkar.
Gözlem uydu çağıdır (1984 sonrası, setli nehirler eksik sayılır) ve 10 m³/s altı ayarın dışındadır. Yıldan yıla akış
değişkenliği yok (motor tek ortalama yıl üretir). Nehir ağı değişip `yatak.py` koşulmazsa uygulama görünümü gizler.

## Birleşik harita ve uygulama

Birleşik harita sahibinin kuralıyla (yukarıda), yalnız yüksek ve çok yüksek: kara payı deprem %12,7, yangın %9,3, taşkın
%9,2, heyelan %1,6, sel %1,2, fırtına %1,0, volkan %0,3, çığ %0,3; yüksek tehlike olmayan kara %64,5. Tsunami ve tropik
fırtına birleşik haritada hiç öne çıkmaz: tsunaminin yüksek sınıfı karanın %0,01'i ve o kıyılarda deprem de yüksek, eşitlikte
deprem önce gelir; tropik fırtına Dünyam'da yükseğe hiç çıkmaz (en çok orta). Tek tek görünümlerinde görünürler.

Uygulama (Yeryüzü > Tehlike, `uygulama/app.js` "doğal tehlikeler"): lejantta iki satırlı seçici, haritalar ilk gerektiğinde
yüklenir, balon noktadaki sınıfı, ayrıntı kartı "Doğal tehlikeler" bölümünde düşük ve üstü bütün tehlikeleri sıralar (birleşik harita yalnız yüksek ve üstünü gösterse de).
Uzak ölçekte genel harita (sade.py) yok: haritalar zaten yumuşak.
