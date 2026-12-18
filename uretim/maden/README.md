# Maden yatakları

Uygulamada Yeryüzü > Maden, üç görünüm: **İller** (maden illerinin alanı), **Yataklar** (noktalar), **Damarlar**
(damar tipi yatakların çizgileri). Üretici `maden.py` (~1 dk). Araştırma, kaynaklar ve sahibinin kararları
`belge/arastirma/MADEN.md`'de; bu belge yöntemi, sayıları ve varsayımları tutar.

```
python uretim/maden/maden.py
```

Girdiler: `data/kaya_veri.png` ve `kaya.json` (ana kaya, il, yüzey çökel türü; ince ızgara ~0,033°), `data/yukseklik.png`
(ince yükseklik, `kaya_taslak.py` ile aynı ölçek), `uretim/buzul/_iklim_bugun025.npz` (aylık sıcaklık ve yağış),
`uretim/buzul/_izler.npz` (son buzul çağı buzu), `data/su.json` (nehirler, `uretim/ortak/yasam.py`). Kaya, iklim, buzul
ya da su değişince yeniden koşulur; başka katman maden çıktısını okumaz.

Çıktılar (`data/`): `maden.png` (yakın görünüm), `maden_genel.png` (uzak görünüm), `maden_veri.png` (R = aile kodu,
G = olasılık × 200, 10'luk adımla), `maden.json` (aileler ve tonları, türler, yataklar, damarlar, paylar). Paletin
indeksi: 0 deniz, 1 "belirgin maden ili yok", her aileye üç ton (çekirdek, orta, kenar). `_maden_T.npz` (izlenmez) tür
başına olasılık haritalarını tutar, ayar için.

![Maden illeri, uzak görünüm](gorsel/maden.png)

## Sahibinin istekleri (17 Aralık)

İlk sürümden sonra: "Zoom ile değişim özelliğini bitki ve görünüm katmanlarına benzer hale getir (detayların ortaya
çıkması açısından). Noktaları ayrı bir seçenek olarak ekleyelim, modern-17.yy ayrımına gerek yok. Sadece güncel
bilinenler olsun yeter… İkinci seçeneğe bunlar yerine damarları koy. Ayrıca zoom yapınca doygunluk değişmesi olayını da
düzelt… boyamaları düz çizgiler şeklinde yapma, alternatif şeyler yap. İklim lejantında olduğu gibi lejantta basılanın
haritada kalması olayını yapalım. Renkleri daha uygun yapalım." Soruların cevabı: görünümler "İller | Yataklar |
Damarlar"; damar "damar tipi yataklar çizgi"; boyamada "ikisi de" (şerit gibi alanlar ve düz renk dolgusu).

- **Ölçekle ayrıntı:** uzakta `maden_genel.png` (olasılık ~8 km'lik çekirdekle yumuşatılıp sınıflanır, ~500 km²'den
  küçük parçalar ayıklanır, iki ton), yakında `maden.png` (ayrıntılı, alacalı, üç ton). İki haritanın renkleri aynı;
  ilk sürümdeki yakında soluk, uzakta doygun ayrım kalktı. Yataklar ve damarlarda da uzakta yalnız büyükler (yatakta
  büyük ve dev, damarda en kalın sınıf), yaklaştıkça küçükleri görünür.
- **Doku:** olasılık alanları sabit tohumlu, çok ölçekli gürültüyle ~10-20 km bükülür (sınırlar il sınırının düz
  çizgisini izlemez) ve aile başına bir yoğunlaşma alanıyla çarpılır (cevher bölgeleri kümelenir: bant düz renkli şerit
  değil, kümeler ve boşluklar olur; nehir koridoru, fay kuşağı ve havza kenarı gibi şerit biçimli kurallarda daha güçlü).
  Yakında ton, olasılık ve ince gürültüden: çekirdek koyu, kenar zemine karışık, içi alacalı. Bu bir görüntü kararıdır:
  alanın büyüklüğü ve yeri kuraldan gelir, gürültü yalnız sınırı ve içini bozar.
- **Şerit gibi görünen üç kural** genişletildi: nikel kuşağı dikişe ~150 km (Norilsk sokulumları fayın ~50 km iki
  yanında; 70 km haritada ince şerit veriyordu), bantlı demir havzası kalkanın platforma ~100 km'lik kenarını da kapsar
  (Hamersley dizisi Pilbara kalkanının üstünde durur), plaser yalnız orta ve büyük nehirlerde ve ~10-20 km genişlikte
  koridorda (küçük dereler dallanan bir ağ çiziyordu).
- **Renkler:** maden haritalarının alışılmış eşleşmesi: altın sarı, porfiri bakır turuncu, tortul bakır malakit yeşili,
  ofiyolit serpantin yeşili, kurşun ve çinko kurşun grisi, kalay mor, bantlı demir hematit kırmızısı, kömür siyah, petrol
  kahve, tuz buz mavisi, laterit pas rengi, nikel çelik mavisi. Maden ili olmayan zemin gri (128, 128, 126; 18 Aralık,
  sahibi: "belli birşey olmayan yerler şuan beyaz, çok göz alıyor", dört seçenekten görselle "B: Açık gri" (150, 150, 148), sonra "Bir ton daha karart"); önce krem beyazdı
  (232, 228, 219). Ailelerin orta ve kenar tonları yine krem zemine karışır (`TON_ZEMIN`), aile renkleri değişmedi.
- **Lejant:** bir aileye dokununca haritada yalnız o kalır (iklim lejantı gibi); öbür ailelerin alanı zemin rengine
  döner, nokta ve damarlar süzülür; "Hepsi" ya da aynı aileye yeniden dokunmak süzgeci kaldırır.
- **17. yüzyıl görünümü kalktı.** Türlerin 17. yüzyıl durumu `TURLER`'de ve MADEN.md §12'de araştırma kaydı olarak
  duruyor; uygulamada gösterilmiyor.

## Yöntem

Maden sistemleri yaklaşımı (McCuaig vd. 2010; MADEN.md §1, §9): bir yatak için kaynak, yol, tuzak ve korunma birlikte
gerekir. Dünyam'da bilinen yatak olmadığı için olasılık bilgiye dayalı kurallarla kurulur (bulanık mantık, MADEN.md §9):
her tür için 0-1 bir değer = ortam (ilin tektonik ortamı ve yaşı) × yan kaya ya da bitişiklik × korunma (yaş, iklim,
buzul). Kurallar gezegen çapındadır; yer seçimini hikâye yapar. İllerin ortamı ve yaşı `IL_ORTAM` tablosunda, il adıyla
(her il adının tabloda olduğu koşuda denetlenir).

**Alan (maden ili):** tür olasılıklarından aile olasılığı (en büyüğü); 0,35'i aşan ailelerden en olasısı hücrenin
sınıfı, eşitlikte küçük ve özgül aileler önce (`ONCELIK`). ~100 km²'den küçük parçalar boşa katılır. Kimberlit (boru
birkaç yüz metre) ve bataklık demiri (her serin nemli ovada dağınık, düşük tenörlü; alan olarak kuzey ovalarının nehir
ağını kaplıyordu) yalnız yatak olarak gösterilir.

**Yatak (nokta):** her tür için hücre başına olasılık = tür olasılığı × tür yoğunluğu × hücre alanı; sabit tohumla
(`TOHUM = 2026`) çekilir, büyükten küçüğe yerleştirilir, ~3 hücre (~10 km) yakınında başka yatak varsa atlanır. Boy
log-normal çekilir ve dört göreli sınıfa ayrılır (küçük, orta, büyük, dev). Tenör ve tonaj sayısı verilmez: doğrulanmamış
sayı uydurmamak için. **Yatakların yeri ve boyu VARSAYIMDIR**; alanın büyüklüğü ve yeri kuraldan gelir.

| aile | kural (özet) | pay |
|---|---|---|
| Porfiri ve epitermal | yay grubu, yay illerinde; porfiri korunması exp(−yaş/120 My), epitermal exp(−yaş/40 My); yağış < 600 mm ise porfirinin bir kısmı süperjen | %1,6 |
| Temas yatakları | granit ya da yay kayası kireçtaşına (mermere) 8 km'den yakın, kontağın iki yanı | %0,2 |
| Ofiyolit | ofiyolit grubu: kromit ve Kıbrıs türü masif sülfür | %0,3 |
| Damar altını | yeşil taş (1,0) ve orojen illerinde granite 25 km'den yakın şist-fliş (0,6); Arkeen yeşil taşta Algoma demiri | %3,3 |
| Kalay ve tungsten | orojen illerinin graniti; 500 milyon yıldan genç olanlar güçlü | %2,4 |
| Kurşun ve çinko | platform kireçtaşı, dağ kuşağına 40-200 km (MVT); yarık illerinin tortulu (SEDEX) | %1,9 |
| Tortul bakır | tuz grubunun (kızıl kumtaşı ve kaya tuzu) başka tortulla değdiği kenar | %0,9 |
| Tuz | tuz grubunun içi; yıllık yağışı 600 mm'den az yerde tuzla (yüzey türü 6) | %4,1 |
| Kömür | Köz ön ülke havzasının tortulu, Köz kıvrım kuşağına 120-220 km içinde | %0,6 |
| Petrol ve gaz | Batı kıyısı ve Batı Körfezi tuzları (bazalt ve yarık kayası dışı), Sarı Ön Havzası'nda sıradağa 60-250 km | %1,7 |
| Nikel, bakır, platin | Tuzak Çanağı'nda Çanak Sıraları dikişine 20-170 km rampa (VARSAYIM) | %0,5 |
| Bantlı demir | Ak güney platformunun Ak Kalkan'a 30-140 km rampa içi ve Ak Kalkan'ın platforma 20-110 km rampa kenarı (VARSAYIM) | %0,6 |
| Laterit | en soğuk ay 15-18 °C üstü, yağış 1000-1600 mm rampa, rölyef 700-300 m rampa; alüminyumca zengin kayada boksit, ofiyolitte nikel lateriti | %1,2 |
| Plaser | orta ve büyük nehirlerin ~10-20 km koridoru, altın, kalay ya da kimberlit kaynağına 25-180 km, rölyef 1200-500 m rampa, son buzul çağı buzunun dışında | %0,8 |
| Kimberlit | Arkeen kalkan illerinin kalkan kayası (yalnız yatak) | 34 yatak |
| Bataklık demiri | en sıcak ay 9-24 °C, en soğuk ay 3-6 °C altı, yağış > 450-600 mm, düz, alüvyon, buzul ya da karışık örtü, nehre 20 km (yalnız yatak) | 64 yatak |

Paylar kara alanına göre, cos(enlem) ağırlıklı; toplam ~%20, kalanı "belirgin maden ili yok". 876 yatak, 1.845 damar.

## Damarlar

Damar tipi türler: orojenik altın, epitermal altın-gümüş, kalay-tungsten, pegmatit (`DAMAR`). Her türün olasılığından
(yoğunlaşma alanıyla çarpılmış) sabit tohumla damar kuşağı tohumları çekilir; her tohumdan 1-4 koşut damar (kademeli,
2-5 km aralıkla). **Doğrultu** yerel yapı doğrultusudur: ince yükseklik alanının yapı tensöründen sıradağ ve kıvrım
eksenine koşut yön; tutarlılığın düşük olduğu düz yerde yumuşak rastgele bir alan. Orojenik altın bu doğrultudan
±12° sapar (kayma zonlarıyla dağ kuşağına koşut), epitermal ve kalay ±30-35°, pegmatit ±55°. **Uzunluk** harita
ölçeğinde bir lode sistemidir (medyan altın 20, kalay 12, epitermal 10, pegmatit 6 km); tek bir damar gerçekte 0,1-3 km.
İki ucu karada olmayan damar atılır. Uygulamada hafif yaylı ve dalgalı çizgi; kalınlık üç sınıf. 1.845 damar.
**Damarların yeri, doğrultusu ve uzunluğu VARSAYIMDIR**; dağılımı kuraldan gelir.

## Varsayımlar (sahibine söylendi)

- **`IL_ORTAM`:** her ilin ortamı ve yaşı hikâyeden okundu (o zamanki `girdi/tektonik/HIKAYE.md`, 18 Aralık'ta silindi, yerine `tarih.json`; `data/kaya.json` il notları);
  hikâyede yazmayan yerlerde yorum: Kaynak Sırası 2000 MYÖ orojen, Kızıl kenar kuşağı 1800 MYÖ orojen, Köz mikro kıtası
  345 MYÖ orojen.
- **Tuzak Çanağı'nın altı** (sahibi: "Sen karar ver, VARSAYIM yaz"): bazaltın altında ince, tuzlu bir platform örtüsü;
  bu yüzden Norilsk türü Ni-Cu-PGE yalnız derin fay boyunca, Çanak Sıraları dikişine yakın kenarda.
- **Bantlı demir havzası** (sahibinin seçtiği yer "Ak Kalkan güney kenarı"): ~2400-1900 MYÖ çökelmiş, 1850 MYÖ yay
  eklenmesiyle kıvrılmış (Lake Superior benzeri). `HIKAYE.md` değişmedi.
- **Kömür ve petrolün yaşları:** Köz ön ülke havzasının (305 MYÖ) bataklık kömürü, Batı kıyısının (195-180 MYÖ) organik
  çamuru; hikâyede yer ve yaş var, kömür ve petrol yok.
- **Yatakların yeri ve boyu; damarların yeri, doğrultusu ve uzunluğu** (yukarıda).

## Gerçek Dünya sınaması (17 Aralık)

`gercek_sina.py` (WorldClim 2.1 10' ve USGS MRDS; girdiler repoda değil, betiğin başında). Yalnız laterit kuralı
sınanabildi: kuralları bugünkü iklim ve yer şekliyle yazılan tek aile o; öbürleri hikâyenin kaya illerine dayanıyor ve
gerçek Dünya'da onların karşılığı (yaşlı orojen, yay, ofiyolit haritası) Gerçek Dünya atlasında yok.

Ölçü: kuralın kapsadığı kara payı (|enlem| < 60°, alan ağırlıklı) ve o alana düşen MRDS yatağı payı; kaldıraç = isabet /
alan (1 rastgele demek).

| kural | laterit boksit ve nikel lateriti (n = 550) isabet | kara alanı | kaldıraç |
|---|---|---|---|
| iklim (en soğuk ay 15-18 °C, yağış 1000-1600 mm) | %63,5 | %21,6 | 2,9 |
| iklim × rölyef 450-200 m | %52,0 | %18,3 | 2,8 |
| iklim × rölyef 900-400 m | %59,6 | %20,3 | 2,9 |
| iklim × yükseklik > 60-200 m (ilk taslak) | %40,5 | %17,1 | 2,4 |
| iklim × yükseklik > 0-30 m | %62,7 | %21,0 | 3,0 |

Karar: "iyi drenaj" için konan yükseklik terimi kıyı lateritlerini (Weipa, Boké gibi deniz kıyısındaki platolar)
dışarıda bırakıyordu, 0-30 m'ye indi; rölyef terimi kaldıraç eklemedi, gevşetildi (700-300 m; Dünyam'ın penceresi
~25 km, sınamanınki ~55 km). Karst boksitleri (n = 123, Akdeniz ve Karayip) kural dışında kalmalıdır, çünkü eski bir
iklimde oluştular; bugünkü iklimle yakalananlar (%84) çoğunlukla Jamaika'dakiler, rastlantı. MRDS ABD ağırlıklı bir
derlemedir; tropik yatakları eksik sayar, oranlar bu yüzden kaba.

Sınanmayan eşikler: plaserin kaynağa uzaklığı ve rölyefi, bataklık demirinin iklimi, tuzlanın yağış sınırı. Bunlar
MADEN.md §3.5 ve §5'teki kaynaklardan; doğrulanmadı.
