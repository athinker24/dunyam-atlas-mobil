# Maden yatakları

Uygulamada Yeryüzü > Maden ("17. yüzyıl" ve "Tümü"). Üretici `maden.py` (~30 sn). Araştırma, kaynaklar ve sahibinin
kararları `belge/arastirma/MADEN.md`'de; bu belge yalnız yöntemi, sayıları ve varsayımları tutar.

```
python uretim/maden/maden.py
```

Girdiler: `data/kaya_veri.png` ve `kaya.json` (ana kaya, il, yüzey çökel türü; ince ızgara ~0,033°), `data/yukseklik.png`
(ince yükseklik, `kaya_taslak.py` ile aynı ölçek), `uretim/buzul/_iklim_bugun025.npz` (aylık sıcaklık ve yağış),
`uretim/buzul/_izler.npz` (son buzul çağı buzu), `data/su.json` (nehirler, `uretim/ortak/yasam.py`). Kaya, iklim, buzul
ya da su değişince yeniden koşulur; başka katman maden çıktısını okumaz.

Çıktılar (`data/`): `maden.png` ve `maden_17.png` (yakın görünüm, paletli, soluk renk), `maden_genel.png` ve
`maden_17_genel.png` (uzak görünüm, aynı indeks, doygun renk), `maden_veri.png` (R = aile indeksi, G = olasılık × 200),
`maden.json` (aileler, türler, yataklar, paylar). Paletin indeksi: 0 deniz, 1 "belirgin maden ili yok", 2-17 aile.
`_maden_T.npz` (izlenmez) tür başına olasılık haritalarını tutar, ayar için.

![Maden illeri ve yataklar (Tümü)](gorsel/maden.png)

## Yöntem

Maden sistemleri yaklaşımı (McCuaig vd. 2010; MADEN.md §1, §9): bir yatak için kaynak, yol, tuzak ve korunma birlikte
gerekir. Dünyam'da bilinen yatak olmadığı için olasılık bilgiye dayalı kurallarla kurulur (bulanık mantık, MADEN.md §9):
her tür için 0-1 bir değer = ortam (ilin tektonik ortamı ve yaşı) × yan kaya ya da bitişiklik × korunma (yaş, iklim,
buzul). Kurallar gezegen çapındadır; yer seçimini hikâye yapar. İllerin ortamı ve yaşı `IL_ORTAM` tablosunda, il adıyla
(her il adının tabloda olduğu koşuda denetlenir).

**Alan (maden ili):** tür olasılıklarından aile olasılığı (en büyüğü); 0,35'i aşan ailelerden en olasısı hücrenin
sınıfı, eşitlikte küçük ve özgül aileler önce (`ONCELIK`). ~100 km²'den küçük parçalar boşa katılır. Kimberlit (boru
birkaç yüz metre) ve bataklık demiri (her serin nemli ovada dağınık, düşük tenörlü; alan olarak kuzey ovalarının nehir
ağını kaplıyordu) yalnız simgeyle gösterilir.

**Simge (yatak):** her tür için hücre başına olasılık = tür olasılığı × tür yoğunluğu × hücre alanı; sabit tohumla
(`TOHUM = 2026`) çekilir, büyükten küçüğe yerleştirilir, ~3 hücre (~10 km) yakınında başka yatak varsa atlanır. Boy
log-normal çekilir ve dört göreli sınıfa ayrılır (küçük, orta, büyük, dev). Tenör ve tonaj sayısı verilmez: doğrulanmamış
sayı uydurmamak için. **Simgelerin yeri ve boyu VARSAYIMDIR**; alan kuraldan kesindir.

| aile | kural (özet) | pay (Tümü) |
|---|---|---|
| Genç yay | yay grubu, yay illerinde; porfiri korunması exp(−yaş/120 My), epitermal exp(−yaş/40 My); yağış < 600 mm ise porfirinin bir kısmı süperjen | %1,9 |
| Temas yatakları | granit ya da yay kayası kireçtaşına (mermere) 8 km'den yakın, kontağın iki yanı | %0,2 |
| Ofiyolit | ofiyolit grubu: kromit ve Kıbrıs türü masif sülfür | %0,4 |
| Damar altını | yeşil taş (1,0) ve orojen illerinde granite 25 km'den yakın şist-fliş (0,6); Arkeen yeşil taşta Algoma demiri | %4,7 |
| Granit kalayı | orojen illerinin graniti; 500 milyon yıldan genç olanlar güçlü | %3,4 |
| Kurşun ve çinko | platform kireçtaşı, dağ kuşağına 40-200 km (MVT); yarık illerinin tortulu (SEDEX) | %2,8 |
| Tortul bakır | tuz grubunun (kızıl kumtaşı ve kaya tuzu) başka tortulla değdiği kenar | %1,0 |
| Tuz | tuz grubunun içi; yıllık yağışı 600 mm'den az yerde tuzla (yüzey türü 6) | %5,1 |
| Kömür | Köz ön ülke havzasının tortulu, Köz kıvrım kuşağına 120-220 km içinde | %0,8 |
| Petrol ve gaz | Batı kıyısı ve Batı Körfezi tuzları (bazalt ve yarık kayası dışı), Sarı Ön Havzası'nda sıradağa 60-250 km | %1,5 |
| Nikel, bakır, platin | Tuzak Çanağı'nda Çanak Sıraları dikişine 10-70 km (VARSAYIM) | %0,3 |
| Bantlı demir havzası | Ak güney platformunun Ak Kalkan'a 25-90 km içi (VARSAYIM) | %0,3 |
| Laterit | en soğuk ay 15-18 °C üstü, yağış 1000-1600 mm rampa, rölyef 700-300 m rampa; alüminyumca zengin kayada boksit, ofiyolitte nikel lateriti | %1,1 |
| Plaser | nehir hücresi, altın, kalay ya da kimberlit kaynağına 25-180 km, rölyef 1200-500 m rampa, son buzul çağı buzunun dışında | %1,8 |
| Kimberlit | Arkeen kalkan illerinin kalkan kayası (yalnız simge) | simge |
| Bataklık demiri | en sıcak ay 9-24 °C, en soğuk ay 3-6 °C altı, yağış > 450-600 mm, düz, alüvyon, buzul ya da karışık örtü, nehre 20 km (yalnız simge) | simge |

Paylar kara alanına göre, cos(enlem) ağırlıklı; toplam ~%25, kalanı "belirgin maden ili yok". 1.184 yatak simgesi.

## 17. yüzyıl görünümü

Sahibi: "İki şekilde olsun o zaman. Biri 17.yy diğeri de tamamı olacak şekilde." Her türün 17. yüzyıl durumu MADEN.md
§12'deki tablodan (`TURLER`'in 7. alanı): **işlenir** (simge tam boy), **kısmen** (yalnız üst zon, yüzey ya da plaser;
simge küçük: porfiri, Kıbrıs türü masif sülfür, pegmatit, petrol, Ni-Cu-PGE), **bilinmez** (gizli: kromit, kimberlit
borusu, boksit, nikel lateriti). Bütün türleri bilinmeyen aile (laterit) 17. yüzyıl haritasında "maden ili yok" olur.
Kartta her yatağın 17. yüzyıl notu yazar.

## Varsayımlar (sahibine söylendi)

- **`IL_ORTAM`:** her ilin ortamı ve yaşı hikâyeden okundu (`girdi/tektonik/HIKAYE.md`, `data/kaya.json` il notları);
  hikâyede yazmayan yerlerde yorum: Kaynak Sırası 2000 MYÖ orojen, Kızıl kenar kuşağı 1800 MYÖ orojen, Köz mikro kıtası
  345 MYÖ orojen.
- **Tuzak Çanağı'nın altı** (sahibi: "Sen karar ver, VARSAYIM yaz"): bazaltın altında ince, tuzlu bir platform örtüsü;
  bu yüzden Norilsk türü Ni-Cu-PGE yalnız derin fay boyunca, Çanak Sıraları dikişine yakın kenarda.
- **Bantlı demir havzası** (sahibinin seçtiği yer "Ak Kalkan güney kenarı"): ~2400-1900 MYÖ çökelmiş, 1850 MYÖ yay
  eklenmesiyle kıvrılmış (Lake Superior benzeri). `HIKAYE.md` değişmedi.
- **Kömür ve petrolün yaşları:** Köz ön ülke havzasının (305 MYÖ) bataklık kömürü, Batı kıyısının (195-180 MYÖ) organik
  çamuru; hikâyede yer ve yaş var, kömür ve petrol yok.
- **Simgelerin yeri ve boyu** (yukarıda).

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
