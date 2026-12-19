# Doğal tehlikeler

Sahibinin isteği (18 Aralık): yeni katman "3 mantıklı" (doğal tehlikeler); bileşenler "Deprem ve volkan, Tsunami, Tropik
fırtına, Taşkın ve heyelan, Toprak kayması, sel, yangın, çığ, fırtına gibi şeyler de olsun isterim"; görünüm "İkisi de"
(birleşik harita ve tek tek); Gerçek Dünya "Evet, kurallar orada ayarlansın"; sonra "Başla", "Devam et". Araştırma, kaynaklar
ve sıra `belge/arastirma/TEHLIKE.md`'de; bu belge yöntemi, sayıları ve varsayımları tutar.

**Durum:** deprem, volkan, tsunami hazır (dalda). Taşkın, sel, heyelan, çığ, yangın, fırtınalar ve uygulama katmanı sırada.

```
python -I gercek/uret/tehlike_ayar.py            # ~20 dk; gerçek Dünya ayarı -> uretim/tehlike/ayar.json (ham veri gerekir)
python -I gercek/uret/tehlike_ayar.py --tsunami  # ~15 sn; yalnız tsunami bölümü
python uretim/tehlike/tehlike.py                 # ~25 sn; Dünyam -> data/tehlike_veri.png, data/tehlike.json
```

Dosyalar: `kural.py` (kurallar; Dünyam ve gerçek Dünya aynı kodu çağırır), `ayar.json` (gerçek Dünya'da uydurulan
katsayılar ve sınıf eşikleri; ara ürün, izlenir, elle düzenlenmez), `tehlike.py` (Dünyam üreticisi). Girdiler: tektonik
(`uretim/tektonik/sinirlar.geojson`: Bird sınıfı, yaklaşma ve yanal hız cm/yıl, üst levha), kaya ızgarası ve ince yükseklik
(`data/kaya_veri.png`, `kaya.json`, `maden.oku`), sahibin volkanları (`girdi/tektonik/tarih.json` yer_sekilleri.volkanlar).
Tektonik ya da kaya değişince yeniden koşulur. ayar.json yalnız kural.py değişince yeniden üretilir (ham veri bulutta
indirilebilir; `gercek/README.md`).

Çıktı: `data/tehlike_veri.png` ince ızgarada (kaya ile aynı), R deprem sınıfı 1-5 (deniz 0), G volkan 0-5, B tsunami 0-5.
`data/tehlike.json` alan ağırlıklı paylar ve gerçek Dünya uyumu. Sınıflar göreli: 1 çok düşük … 5 çok yüksek, 0 yok. Bir
sınıfın Dünyam'da gerçek Dünya'dakiyle aynı anlama gelmesi için eşikler Dünya'da gözlemin sınıf paylarına getirilir, aynı
eşik Dünyam'a uygulanır (tür zenginliğindeki gibi).

## Sahibinin kararları (19 Aralık)

- **Eşik mutlak:** "Mutlak eşik kalsın". Gerçek Dünya'nın eşiği Dünyam'a aynen uygulanır; Dünyam'ın yavaş levhaları daha
  az tehlike demektir, sınıf 5 Dünya'da da 5 olacak yer demektir. Paylar Dünya'ya eşitlenmez.
- **Tsunami şeridi:** "10 km, 20 m kalsın" (aşağıdaki tsunami kuralı artık sahibinin kararı).
- **Birleşik harita:** "En yüksek tehlike". Hücre en yüksek sınıflı tehlikenin rengini, sınıfı tonla alır; eşitlikte sıra
  deprem, tsunami, volkan, tropik fırtına, taşkın, sel, heyelan, çığ, yangın, fırtına. Kart hepsini sıralar.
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

Dünyam payları (alan ağırlıklı, 1-5): %58, 11, 15, 13, 3.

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
