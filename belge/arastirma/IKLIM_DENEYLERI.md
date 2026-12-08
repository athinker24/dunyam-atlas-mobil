# İklim denemeleri (arazi sabit) — `deney-iklim` dalı

> 23 Kasım - 7 Aralık iklim denemelerinin günlüğü. Seçilen ayarlar `girdi/dunyam.json` notlarına işlendi (`uretim/iklim/README.md`).
> Belgenin andığı karşılaştırma görselleri (`deney/*.png`) ve tarama çıktıları 9 Aralık'ta repodan silindi, git geçmişinde
> duruyor; tarama aracı artık `uretim/iklim/tara.py` (çıktısı `uretim/iklim/_tara/`, izlenmez).

Arazi `arazi-ana-2` (sahibin ana haritası, son sürüm) olduğu gibi; yalnız `girdi/dunyam.json` → `params`
ve `girdi/dunyam.currents.json` bellekte değiştirilir, dosyalar değişmez.

    python uretim/iklim/tara.py ad '{"convective_c": 0.20}' 0.5            # params
    python uretim/iklim/tara.py ad '{"akinti": {"Jir 2 dogu": {"anomaly_c": -2}}}' 0.5   # akıntı (ad öneki)
    python uretim/iklim/tara_ciz.py "taban_0.5|başlık" "ad_0.5|başlık" ...       # deney_1.png gibi panel

Önce `taban` koşulmalı (sınıfı değişen payı ona göre). Sonuçlar `deney/sonuc.jsonl`'a eklenir.
Ölçüt: bozkır bölgesi (37-49°K, 5°B-28°D) bozkır payı; main %43 (0.25°), bu arazide %32 (0.25°), %25.8 (0.5°).
0.5° taraması yönü gösterir; seçilen kol 0.25°'de doğrulanmalı (CLAUDE.md §7.2: engellenme çözünürlüğe bağlı).

## 1. tarama (23 Kasım, 0.5°, tek tek)

| deneme | bölge yağışı | bölge bozkırı | B | bölge dışı sınıf değişen |
|---|---|---|---|---|
| taban | 498 | 25.8 | 7.3 | — |
| convective_c 0.20 | 455 | 48.4 | 13.5 | 9.0 |
| monsoon_k 0.9 | 478 | 37.8 | 9.5 | 13.6 |
| eddy_blend 0.01 | 449 | 33.6 | 10.0 | 13.4 |
| land_recycle 0.5 | 438 | 31.6 | 9.4 | 11.4 |
| blocking_dz_m 600 | 465 | 30.8 | 8.4 | 4.2 |
| blocking_spread_km 2000 | 431 | 30.2 | 8.2 | 5.5 |
| rh_ocean 0.70 | 454 | 30.3 | 9.5 | 7.0 |
| batı kıyı akıntısı −2 °C | 487 | 26.7 | 9.4 | 5.4 |
| batı kıyı akıntısı 0 | 491 | 26.4 | 8.0 | 3.1 |
| jir akıntıları ×0.5 | 496 | 25.7 | 7.4 | 2.4 |
| storm_c 40 | 502 | 25.8 | 9.3 | 6.9 |
| k_itcz 0.5 | 548 | 14.1 | 7.4 | 21.1 |

Akıntılar bölgeye neredeyse etkisiz. En güçlü kol convective_c (bedeli dünya genelinde kurak payı);
bölge dışına en az dokunan engellenme.

## 2. birleşimler (23 Kasım)

0.5°'de: engellenme 600 + yayılım 2000 %36.1 (dışı %8.8); 450 + 2000 %42.3 (%11.1); 600 + 2000 + muson 1.1
%46.9 (%13.6). 0.25°'de engellenme çok daha sert (§7.2), hedefi aştı; daha yumuşakları 0.25°'de doğrudan
denendi (`deney_2.png`):

| deneme (0.25°) | bölge bozkırı | bölge yağışı | B | bölge dışı sınıf değişen |
|---|---|---|---|---|
| şimdiki | 32 | 474 | 10.1 | — |
| blocking_dz_m 700 | 36.8 | 462 | 11.3 | 3.4 |
| blocking_dz_m 750 + blocking_spread_km 1600 | 40.3 | 416 | 12.0 | 6.4 |
| blocking_spread_km 2000 | 40.0 | 410 | 12.5 | 7.6 |
| 600 + 2000 | 52.5 | 396 | 15.4 | 11.4 |
| 600 + 2000 + monsoon 1.1 | 59.0 | 381 | 16.5 | 15.3 |

Hedefe (main %43) en yakın, bedeli en düşük: blocking_dz_m 750 + blocking_spread_km 1600. Bozkır
platonun güneyindeki şeride de yayılıyor (B'nin artışının bir kısmı oradan).

## 3. Akdeniz'i azaltmak (24 Kasım, taban engellenme 700)

Akdeniz (Cs) kuşak salınımından (k_itcz, yazı kurutur) ve kış fırtına yağışından (storm_c, kışı ıslatır) gelir.
0.5°'de (taban Cs %18.8, bölge bozkırı %28.6): storm_c 40 Cs %16.4 (bozkır %29.4, B +2.0, dışı %7.2);
storm_c 25 %14.4 (%29.7, B +3.3, %12.1); storm_contrast_sigma_k 5 %17.0 (%27.7, B +0.8, %6.6).
Bozkırı geri götürenler (elendi): k_itcz 0.55 (bozkır %21), belt_shift_decay 0.1 (%15), convective_c 0.32
(%20), monsoon 1.6 (%22.5). Akdeniz'den çıkan alan çoğunlukla Cwa'ya geçer (kış kurak olur).

0.25° (`deney_3.png`; taban Cs %18.2, bozkır %36.8, B %11.3):

| deneme | Cs | bölge bozkırı | B | bölge dışı değişen |
|---|---|---|---|---|
| storm_c 40 | 16.1 | 37.1 | 13.4 | 6.7 |
| storm_contrast_sigma_k 5 | 16.6 | 35.5 | 12.0 | 5.7 |

İkisinde de kurağa geçen alanın çoğu ~45°K 10°B çevresi (Dsc, Dsb, Dfb, ET: kışı fırtına yağışıyla ıslanan
kuzeybatı). storm_c sahibinin "kış yağışı ve kar çok az" isteğinden (`_firtina`); azaltmak kışı kurutur.

## 4. Akdeniz neden az değişti (24 Kasım, `deney-akdeniz` tabanı: engellenme 700 + sigma 5)

Akdeniz'in enlem dağılımı (0.5°, karanın yüzdesi): 30-40°K 2.3, 20-30°K 9.2, 10-20°K 5.2. Kış yağışı ayarları
yalnız 30-40°K ve 20-30°K'nin kuzeyine ulaşır; kullanıcının telefonda gördüğü "yalnız kuzeybatı kıyısında
küçük değişim" bu. 0.25°'de 20-30°K Cs'nin çoğu gerçek (yazın 3-5 ay < 40 mm); 10-20°K Cs'nin yarısı tek ya da
iki kurak ay: yağış Haziran-Ağustos 104-137 mm, yalnız Nisan ~3 mm (kuşakların katı kayması, CLAUDE.md §8);
Köppen Nisan'ı yaz yarıyılı saydığı için Cs. Bütün Cs içinde tek kurak yaz ayı olan 2.9 puan (toplam 16.6).

| deneme (0.5°) | Cs | 20-30°K | 10-20°K | bölge bozkırı | B |
|---|---|---|---|---|---|
| sigma 5 (taban) | 17.0 | 9.2 | 5.2 | 27.7 | 8.7 |
| + storm_c 40 | 15.0 | 8.2 | 5.1 | 28.3 | 10.4 |
| + storm_c 30 | 14.1 | 7.8 | 5.0 | 28.7 | 11.0 |
| monsoon 2.0 | 15.0 | 7.6 | 5.2 | 17.7 | 5.5 |
| monsoon 2.0 + blocking 500 | 14.9 | 7.6 | 5.2 | 18.4 | 6.2 |
| convective 0.34 + blocking 500 | 17.5 | 10.3 | 4.9 | 18.9 | 5.8 |
| monsoon 2.6 + blocking 450 | 13.6 | 6.9 | 5.1 | 13.7 | 4.9 |

Yazı ıslatan kollar (muson, konvektif) güneydeki Cs'yi azaltır ama bozkırı da ıslatır; sert engellenme
kurtarmaz (nem havzaya batı sırtından değil güneyden ve iç denizden girer). 10-20°K hiçbir kola tepki vermez.

## 5. Yeni bozkır hedefi, Dünya parametreleri (29 Kasım, `deney-bozkir` dalı)

Taban `deney-dunya` (gün 23.934 sa, eğiklik 23.44°, `params` boş = motor varsayılanı). Ölçüt artık sahibin poligonu
(`bozkir_hedef.json`; `tara.py` ve `ciz.py` onu kullanır). Taban bölgede yağış 1295 mm (0.5°), Nisan-Eylül 115-228 mm/ay:
ısınan platonun muson alçağı nemi batı alçaklığından (batı rüzgârı) ve iç denizden çeker. Eşik ~380 mm.

Yalnız daha önce DENENMEMİŞ düğmeler (0.5°; bölge bozkırı / bölge B / bölge yağışı / dünya B / bölge dışı değişen):
taban 13.2 / 14.3 / 1295 / 27.3 / –. Etkili: `convective_smooth_km` 800 27.9/41/769/35.0/27, 1200 34.0/53/559/49.6/50;
`c_eddy` 1.0 26.3/37/587/40.9/32, 0.5 38.6/61/343/56.3/51; `monsoon_max_hpa` 8 17.3/22/909/27.8/15;
`reach_factor` 1.5 17.1/21/908; `drag_land_h` 8 20.2/27/807/29.1/32; `p_low` 1006 15.1/20/950/29.1/17.
Etkisiz ya da ters: `monsoon_ocean_damp`, `moist_rate`, `moist_subsid_scale`, `div_var_frac`, `precip_efficiency`,
`evap_length_km`, `relief_lift_frac`, `p_high`, `p_polar`, `v_min`, `eddy_scale_deg`, `lapse_k_per_km`, `heat_cap_land`,
`maritime_efold_km`; akıntılar (iç deniz 0 ya da −3 °C, hepsi 0, doğu kıyısı −6 °C) en çok 16-18.
En verimli birleşim `p_low` + `monsoon_max_hpa` + `drag_land_h` (batı rüzgârını, muson alçağını ve kara üstü taşınımı birlikte
zayıflatır). 0.25° (`bozkir_3.png`):

| deneme | bölge bozkırı | bölge B | bölge yağışı | dünya B | kara yağışı | bölge dışı değişen |
|---|---|---|---|---|---|---|
| taban | 18.7 | 23.2 | 1186 | 29.1 | 1153 | – |
| p_low 1005 + muson 8 + sürtünme 7 | 41.3 | 58.7 | 421 | 36.6 | 914 | 36.6 |
| p_low 1006 + muson 8 + sürtünme 8 (SEÇİLDİ) | 44.7 | 66.4 | 360 | 39.7 | 898 | 41.0 |

Tavan: bölgede güneyden kuzeye güçlü yağış eğimi var. Ortalama eşiğe inince güney-orta çekirdek BWk olur, kuzey kenar Dwb
kalır; küresel düğmeler eğimi kaydırır, daraltmaz. 0.5°'te en çok %44 (p_low 1008 + muson 6 + sürtünme 8, dünya B 46.5).
Bütün poligonu bozkır yapmak yalnız bölgesel bir kuralla olur (dünya dosyasında bölge maskesi); denenmedi. Sahibi: "tamamının olmasına gerek yok, bir kısmı çöl olabilir".

**Muson kelepçesi:** `monsoon_max_hpa` 8 GitHub'da tutarlılık kontrolünü düşürdü (hücre-ayların %1.23'ü kelepçede, eşik %1). Aynı zayıflatmayı
`monsoon_k_hpa_per_k` ile yapmak (0.35 / 0.45 / 0.6 + p_low 1006 + sürtünme 8, 0.5°) bölge bozkırını %22'de bıraktı (B %45-48): muson
duyarlılığı yağışın mevsimselliğini ve dolayısıyla eşiği de düşürür, bölge çöle kayar. Kelepçe 10-14'e çıkıp sürtünme artınca (0.5°,
`tara.py` artık `muson_doyma` yazar): 10/8 sa %42.7 (doyma %0.74), p_low 1007 + 10/8 %45.6, 12/9 sa %46.2 (%0.32), p_low 1007 + 14/10 sa %47.9 (%0.15).
0.25°: p_low 1006 + muson 12 + sürtünme 9 bölge bozkırı **51.1**, bölge B 61.0, yağış 466, dünya B 37.7, kara yağışı 948, dışı 38.7, doyma 0.3 (SEÇİLDİ);
p_low 1007 + 14 + 10: 51.2 / 62.4 / 429 / 39.4 / 935 / 41.7 / 0.15.

## 7. Akdeniz batı kıyısında, Dünya parametreleriyle (30 Kasım, `deney-dunya` dalı)

Taban Cs %1.9-2.4, yalnız %17-19'u batı kıyısında. 0.5° (`akdeniz_dunya_1.png`): storm_c 40/60/90 30-45°K batı şeridinde Cs %7 → %8/%9/%11
(zayıf); Jir 2 doğu kenarı akıntısı −3 → %31, −5 (500 km) → %47, −5 (700 km) %48, −7 (600 km) %47; yazın −6 kışın −1 %35;
−5 + storm_c 60 %51 (kıyı dışı Cs 2.1 → 2.9); −5 + k_itcz 0.3 %37 (ekvator Af 44 → 26). Dünyam ayarlarının (k_itcz 0.6) tersine burada
soğuk akıntı kıyıyı kurutmuyor, Akdeniz yapıyor: Cs kuşak salınımından değil akıntının yaz kuraklığından geliyor, iç kesime yayılmıyor.
0.25°: taban şerit %6, batı kıyısında %19; −5 → şerit **%38**, batı kıyısında **%55**, kıyı dışı Cs 1.5 → 1.5; + storm_c 60 → %42 / %52, kıyı dışı 2.0.
SEÇİLDİ: −5 °C, 500 km, kış fırtınası kapalı.

## 8. Çöl ve ada, Dünya parametreleriyle (30 Kasım, `deney-dunya`)

Sahibi: "çöl çok dünya genelinde, adanın iklimini de düzeltmek lazım". Not: Dünya'nın aynı enlemlerinde (60°K-7°G) karanın %23'ü
BW; bu dalda %12.6. Taban: §7'nin soğuk batı kıyısı akıntısı. Ada = iç denizdeki büyük ada (20-30°K). 0.5° (`col_ada_1.png`, `col_ada_2.png`):

| deneme | kara B | ada BW / BS / C | 18-36°K BW | batı şeridi Cs | ekvator Af / Aw | dışı |
|---|---|---|---|---|---|---|
| taban | 27.7 | 78 / 20 / 2 | 27 | %47 | 44 / 10 | – |
| k_itcz 0.3 | 28.0 | 71 / 26 / 3 | 29 | %37 | 26 / 24 | 25 |
| k_itcz 0.4 | 24.7 | 56 / 21 / 23 | 19 | %40 | 13 / 41 | 37 |
| iç deniz +5 (sabit) | 24.5 | 63 / 25 / 4 | 20 | %48 | 50 / 11 | 21 |
| p_high 1015 | 32.6 | 97 / 3 / 0 | 30 | %27 | 21 / 41 | 32 |
| storm_c 60 | 26.7 | 65 / 32 / 3 | 22 | %51 | 44 / 10 | 6 |
| k 0.3 + iç deniz +5 | 19.9 | 16 / 59 / 12 | 8 | %61 | 26 / 24 | 36 |
| k 0.4 + iç deniz +5 | 22.0 | 0 / 37 / 42 | 12 | %39 | 13 / 37 | 42 |
| **k 0.3 + iç deniz aylık +5 (genlik korundu)** | 17.9 | 0 / 44 / 29 | 7 | %62 | 26 / 23 | 37 |
| k 0.35 + iç deniz aylık +5 | 17.7 | 0 / 24 / 35 | 7 | %58 | 17 / 31 | 43 |

0.25°: seçilen — kara B 18.9, ada BW 1 / BS 45 / C 20, 18-36°K BW 7, batı şeridi Cs %62 (Cs'nin %73'ü batı kıyısında), ekvator Af 25 / Aw 22,
bozkır poligonu BS 19.7. SEÇİLDİ. Bedel: ekvator yağmur ormanının ~%40'ı savana döner.

## 9. Adayı Akdeniz yapmak (30 Kasım, `deney-dunya`; UYGULANMADI)

Taban §8 (k_itcz 0.3, iç deniz her ay +5, yazın en sıcak +10.6). Ada (20-30°K) Cs 10 / BS 44 / Cw 18 / A 27: yağış yazın.
Kollar: iç denizin mevsimliğini çevirmek (kışın ılık, yazın serin), kış fırtınası (storm_c), k_itcz. 0.5° (`ada_akdeniz.png`),
ada Cs / BW / BS / A: iç deniz kış +10 → 6 / 17 / 54 / 20; storm_c 60 → 14 / 0 / 35 / 28; kış +10 + st60 → 18 / 7 / 50 / 22;
kış +10 + k 0.35 + st60 → 36 / 0 / 33 / 31; + k 0.4 → 36 / 0 / 8 / 57 (A: kış çok ılık, en soğuk ay ≥ 18 °C);
kış +5 yaz +1 + k 0.35 + st90 → **46 / 0 / 48 / 7**; aynı st120 → 49 / 0 / 41 / 10; kış +3 → 50 / 25 / 22 / 3 (çöl döner);
kış +5 + k 0.4 + st90 → 52 / 0 / 28 / 20 (ekvator Af 14).
0.25° ZAYIFLADI: kış +5 + k 0.35 + st90 → ada 32 / 15 / 47 / 6; st120 → 36 / 9 / 48 / 7; kış +6.5 + st120 → 36 / 4 / 45 / 16.
Bedel (0.25°): ekvator Af 25 → 18, kara B 18.9 → 20.0-21.4, bölge dışı değişen ~%44. Ada 20-30°K'de (gerçek Cs kuşağı 30-45°'nin
güneyi): kışı ılıtınca A, soğutunca BW olur; ince çözünürlükte ada arazisinin yağış gölgesi sertleşir.

## 10. Dünyayı 5° kuzeye kaydırmak (30 Kasım, `deney-dunya-k5` dalı; sahibi: "5 derece kuzey olan iyi gibi")

`deney-dunya`'nın son ayarları (batı kıyısı soğuk akıntısı, k_itcz 0.3, iç deniz +5) üzerinde tuval 57 satır (5.01°) kuzeye; kara ~65°K..2°G.
Kaydırma betiği heightmap, kabartma ve tektonik kaydı, uzak okyanus, akıntı enlemleri, uretim/su/duzelt.py, buzul KUTU, Köprü Kıstağı,
testte dokunma enlemi ve bozkır poligonunu birlikte kaydırır. 0.5° (şimdiki / +5° / +10°): ada Cs 10 / 77 / 46 (10°'de gerisi Cf);
A 16.4 / 11.0 / 4.7, B 17.9 / 24.6 / 32.4, C 28.7 / 22.8 / 17.3, D 29.4 / 30.8 / 31.5, E 7.6 / 10.8 / 14.1; 30-45°K batı şeridi Cs %62 / %29 / %43;
ekvator Af %26 / 1 / 0; poligon BS 13.5 / 1.6 / 0; kara yağışı 1263 / 1050 / 899.
+5°'te batı şeridini geri getirme denemeleri (Jir 2 doğu kenarı 800 km; Jir 1 doğu kenarı −6, 500 km; ikisi): şerit %26-29, etkisiz.
Akıntılar kaydırıldığı gibi bırakıldı.

## 11. Savanı azaltmak, bozkırı geri kazanmak (30 Kasım, `deney-dunya-k5`)

Taban: 5° kuzey (§10). 0.5°: kara Aw / çanak B (BS) / ada Cs / E / bölge dışı değişen:
taban 8.3 / 1.6 (1.6) / 77 / 10.8 / –; deniz seviyesi 12 °C 5.0 / 1.5 / 82 / 13.2 / 31; 11 °C 3.9 / 1.4 / 83 / 14.8 / 44; 13 °C 6.4 / 1.6 / 82 / 11.9 / 16;
k_itcz 0.2 7.9 / 2.7 / 70 / 10.8 / 21; kuru üçlü (p_low 1006, muson 12, sürtünme 9) 8.0 / 25 (21) / 51 / 9.5 / 38 (kara B 32);
çanağa bölgesel kural (convective_c 0.2, moist_crit_frac 0.8) 8.3 / 25 (21) / 77 / 10.8 / 0.7; 12 °C + aynı 5.0 / 25 (21) / 82 / 13.2 / 31;
12 °C + güçlü kural (0.15 / 0.85) 5.0 / 36 (30) / 82 / 13.2 / 31; 12 °C + 0.1 / 0.9 5.0 / 51 (40) / 82; 13 °C + 0.15 / 0.85 6.4 / 36 (30) / 82 / 11.9 / 17.
**Bölgesel kural REDDEDİLDİ** (sahibi: "o bölgeye özel bir şey uydurduysan olmaz, bir şey oluyorsa dünyanın genelinde bir kural olmalı"); `uret.bolge_uygula` geri alındı, yalnız 13 °C kaldı. Bozkır yalnız gezegen çapında geçerli kurallarla aranır. (tara.py'deki `bolge` seçeneği de bu yüzden ölçüt olarak kullanılmaz.)

### 11b. Bozkır yalnız gezegen çapında kurallarla (30 Kasım; taban 5° kuzey + 13 °C)

0.5° (çanak BS / çanak yağışı / kara B / bölge dışı değişen): taban 1.6 / 1074 / 25.2 / –; blocking_dz_m 600 2.8 / 990 / 25.3 / 0;
450 4.0 / 937 / 25.4 / 4; blocking_spread_km 2000 3.2 / 788 / 25.8 / 3; 600 + 2000 6.1 / 661 / 26.5 / 4; reach_factor 1.5 3.7 / 799 / 27.3 / 11;
land_recycle 0.15 2.4 / 1003 / 26.2 / 3; 450 + 2000 9.5 / 589 / 26.9 / 6; 450 + 3000 11.4 / 515 / 27.8 / 6; **300 + 2500 15.7 / 475 / 28.4 / 8**;
450 + 2000 + reach 1.5 14.7 / 452 / 29.3 / 12. Savan (Aw 6.4) ve ada (Cs ~82) değişmez. `kuresel_bozkir.png`.
0.25° (engellenme daha sert, §7.2): taban çanak BS 4.6 (yağış 964), kara B 24.4, kara yağışı 972, ada Cs 85;
**blocking_dz_m 300 + spread 2500: çanak BS 26 (B 28, yağış 411), kara B 32.1, yağış 803, dışı 14, ada Cs 74 (BS 11)**;
450 + 3000: çanak BS 23 (B 24, yağış 418), kara B 30.9, yağış 792, dışı 12, ada Cs 79. Henüz uygulanmadı (sahibine soruldu).

### 12. Karasallık için iki yeni gezegen kuralı (30 Kasım; 0.25°, taban 5° kuzey + 13 °C)

Motora iki anahtar eklendi, ikisi de varsayılanda kapalı (kapalıyken taban bit bit aynı, doğrulandı):
`maritime_barrier_m` (sırt engeli: denizel iz yolundaki en yüksek yüzey eksi hücre yüzeyi `maritime_barrier_free_m` 300'ü aşınca
yukarı-akış denizelliği exp ile söner) ve `cold_pool_k_per_100m` (kapalı havzada kış soğuk hava birikimi: öncelikli taşkın derinliği,
tavan 500 m, kış ağırlığı = 1 − ay ışınımı / yıllık ortalama, rüzgâr sönümü exp(−|V|/5)). Çanağın %61'i 0.25°'de kapalı havza.
Çanak (BS / B / yağış / en soğuk ay / en sıcak ay), kara (B / BS / değişen, dışı):
taban 4.6 / 4.6 / 964 / −14.5 / 16.5, 24.4 / 18.7 / –; sırt 600 6.5 / 7.9 / 950 / −14.5 / 17.3, 25.7 / 19.9 / 6.5 (5.7);
sırt 300 6.5 / 7.8 / 949 / −14.5 / 17.4, 25.8 / 20.0 / 7.8 (7.0); soğuk hava 3 4.4 / 4.4 / 966 / −15.0 / 16.5, 24.4 / 18.6 / 0.4;
soğuk hava 6 3.5 / 3.5 / 968 / −15.6 / 16.5, 24.2 / 18.5 / 0.9; sırt 600 + soğuk 3 6.0 / 7.3 / 951 / −15.1 / 17.3, 25.6 / 19.8 / 6.5.
Sonuç: bozkırı kurtarmıyor. Çanak zaten karasal (kış −14.5); sorunu yağış (964 mm, eşik ~277). Sırt engeli çanağın güney şeridinde
yazı ısıtıyor (iç denizin serinletmesi kesiliyor), BSk dar bir şerit kazanıyor; iz çizgilerinden ince şerit desenleri çıkıyor.
Soğuk hava kışı en çok çukurun ortasında birkaç derece soğutuyor, eşiği düşürdüğü için BS azaltıyor. `karasallik_koppen.png`,
`karasallik_fark.png`.

### 13. On yerel süreç, her biri gezegen çapında (30 Kasım; 0.25°, taban 5° kuzey + 13 °C)

`uretim/iklim/motor/yerel.py` ve `uretim/iklim/motor/moisture.py`'ye anahtarlar eklendi, hepsi varsayılanda kapalı (kapalıyken 1° koşu bit bit aynı, doğrulandı).
Çanak (BS / B / yağış / en soğuk / en sıcak ay), kara (B / BS / Cs / yağış), çanak dışında sınıf değişen, ada Cs:
taban 4.6 / 4.6 / 964 / −14.5 / 16.5, 24.4 / 18.7 / 4.3 / 972, –, 85;
1 enerji sınırlı geri buharlaşma (`recycle_t_ref_c` 20) 5.1 / 5.1 / 922, 24.7 / 18.7 / 4.2 / 943, 1.0, 85;
2 toprak nemi (`soil_conv_k` 0.5, iki geçiş) 4.8 / 4.8 / 962, 27.6 / 18.6 / 3.9 / 942, 9.8, 83 (subtropik çöller genişler, 18-36°K BW 17 → 24);
3 siklon (`storm_c` 40) 3.7 / 3.7 / 971, 23.3 / 19.0 / 4.8 / 987, 4.1, 86; aynı + `storm_reach_km` 3000 3.7 / 3.7 / 973, 23.0 / 18.9 / 4.8 / 990, 5.3, 86;
4 föhn (`foehn_frac` 0.3) 5.9 / 5.9 / 964 / −14.1 / 17.1, 25.0 / 19.0 / 4.3 / 971, 4.3, 85;
5 sırt etrafından dolaşma (`block_detour_frac` 0.5) 4.6 / 4.7 / 964, değişim yok (Dünya ayarında engellenme zayıf);
6 kıyıda soğuk su (`upwell_k` 0.1) 7.0 / 7.1 / 942, 25.5 / 19.8 / 4.2 / 956, 5.0, 84 (ada A 9 → 3, Cw 6 → 11);
7 kar albedosu (`snow_albedo_k` 4) 4.0 / 4.0 / 968 / −15.8, 24.2 / 18.5 / 4.2 / 974, 1.6, 85;
8 kurak genlik (`dry_amp_k` 0.3) 4.6 / 4.6 / 964 / 16.6, 24.3 / 18.7 / 4.3 / 972, 1.0, 85;
9 albedo eğrisi gezegenden: bu dalda koşulmadı (dönüş ve eğiklik Dünya'nınki, eğri aynı çıkar);
10 plato ısıtması (`plateau_hpa_per_km` 4) 4.5 / 4.5 / 1063, 20.2 / 15.6 / 3.8 / 1054, 14.8, 85.
Birleşik (sırt 600 + geri buharlaşma 20 + föhn 0.3 + soğuk su 0.1): 8.2 / 10.6 / 892 / −14.2 / 17.8, 27.3 / 20.8 / 4.0 / 922, 11.2, 84.
Sonuç: hiçbiri tek başına çanağı bozkıra çevirmiyor; en büyük kazançlar soğuk su (+2.4) ve sırt engeli (+1.9), birleşik +3.6 puan.
Çanağın yağışı 964 → 892 mm, eşik ~277 mm; bozkırı yalnız engellenme ayarı (§11b, 300/2500 ile %26) belirgin değiştiriyor.
Plato ısıtması ve siklonlar ters yönde. Panel `yerel_koppen.png`.

### 14. Froude sayısına dayalı engelleme (30 Kasım; 0.25°, taban 5° kuzey + 13 °C)

`blocking_froude` 1: eşik/e-katlama yerine Fr = U/(N h); ayırıcı akım çizgisi h(1−Fr) altındaki buhar geçemez, buhar ölçek
yüksekliği 2 km, kararlılık soğuk karada inversiyondan (1 km). Katsayılar bozkıra göre seçilmedi. Dağlık hücrelerde Fr ortancası
Ocak 0.11, Temmuz 0.37 (0.5° tanı). Çanak (BS / yağış / Haziran-Ağustos), kara (B / Cs / yağış), dışı değişen, ada Cs:
taban 4.6 / 964 / 167-188-179, 24.4 / 4.3 / 972, –, 85; **Froude 0.8 / 1264 / 230-259-239, 25.2 / 3.6 / 994, 16.8, 81**;
Froude + sırt 600 + geri buharlaşma 20 + föhn 0.3 + soğuk su 0.1: 3.4 / 1153, 27.5 / 3.3 / 936, 23.9, 78.
Fizikten türetilen engelleme Dünya ayarlı eşik şemasından (300 m serbest, 900 m e-katlama) dik sırtlarda ZAYIF: 2 km'lik buhar
sütununun yalnız alt kısmı kesiliyor. Güneydeki Mor sırtı daha az nem tutuyor, çanak ıslanıyor (yağış farkı `froude_yagis_fark.png`,
mavi = ıslandı). Bu modelin nem taşınımıyla fizik çanağı bozkır değil ıslak çıkarıyor. Dünya'da (Tibet) doğrulanmadı.
Panel `froude_koppen.png`.

### 15. Çanak neden ıslak, ne düzeltir (30 Kasım; 0.5°)

Ayrıştırma (taban 0.5°, yıllık 1074 mm): Ocak 13, Temmuz 205 mm. Temmuz: yakınsama 91, orografik 70, derin konveksiyon 31,
girdap 14. Yaz musonu alçağı −14.5 hPa (Ocak +13.4), güneybatıdan ~12 m/s; Temmuz'da çanak hücrelerinin %83'ünün izi denize
ulaşıyor (Ocak %4). Çanağın güneybatısı iç denize açık (40-42°K, −2..2°D, 400-900 m). İç deniz deney-dunya'da +5 °C
(Temmuz 17.9, açık okyanus 15.0).
Çanak (BS / yağış), kara (B / C / Cs / yağış), dışı değişen: taban 1.6 / 1074, 25.2 / 23.5 / 4.6 / 985;
`conserve_moisture` 1: 5.2 / 696, 32.9 / 17.7 / 3.3 / 736, 23.5; iç deniz ana daldaki değere: 2.2 / 1006, 30.3 / 19.8 / 3.4 / 906, 18.0;
ikisi: 5.7 / 636, 36.3 / 15.6 / 2.0 / 671, 35.3; korunum + Dünyam dengesi (land_recycle 0.65, eddy_blend 0.02): 1.2 / 1587, 25.7.
Korunum bütçe hatasını düzeltir, çanak yağışını üçte bir azaltır; ama 636-696 mm eşiğin (~285) iki katı. Kalan ıslaklık coğrafya:
yaz musonunun yönünde, denize açık bir koridorun ucunda duran çanak bu motorda ıslak çıkar.

### 16. Nem korunumu açık, katman zinciri (30 Kasım; 0.25°)

`conserve_moisture` 1 dünya dosyasına işlendi, zincir baştan koşuldu (iklim 0.25 ve 0.5, bitki, buzul izleri, su, toprak, yaşam,
tarım, hayvan, atlas, delta), test 36/36. Atlas: 12/12 tutarlılık, kara yağışı 726 mm (önce ~970), surum 8cc2b549b5.
Çanakta (poligon, alan ağırlıklı) bitki: serin karışık orman 52 → 41, tayga 33 → 36, tundra 8 → 9, **bozkır 5 → 7**, ılıman yaprak
döken 2 → 4; hayvan: ılıman orman 45 → 39, kuzey ormanı 24 → 31, sulak alan 16 → 12, dağ 10 → 10, **bozkır sürüleri 4 → 6**.
Yayındaki Dünyam'da aynı ölçüt 63 / 59. Korunum doğru yönde ama çanak orman kalıyor; sebep §15'teki coğrafya (yaz musonu, denize
açık güneybatı koridoru).

### 17. Güneybatıda açıklık YOK (düzeltme, 30 Kasım)

§15-16'daki "denize açık güneybatı koridoru" YANLIŞTI (4 derecelik kaba örneklemeden okunmuştu). Temmuz'da çanaktan rüzgâra karşı
izlenen yolların %88'i denize ulaşıyor, ama yoldaki en yüksek nokta ortanca 2942 m (%25-75: 2280-3774): nem Kaynak Sırası (41-48°K,
−6..−4°D) ve Mor'un üstünden aşıyor (`canak_nem_yolu.png`). Sırt eğimleri 0.25°'de 21-27 m/km, engellenme eşiğinin (12 m/km) üstünde.
44°K kesiti (Temmuz, korunum açık): sırt önünde buhar 14.8 mm, tepede 8.9, hemen arkasında 12.2. Bulut suyunun adım başına yalnız
%6'sı yağıyor (`precip_efficiency` 0.06); sırtı geçen bulut suyu rüzgâr altında yeniden buharlaşıyor. Sırtın buhar kaybı ~%18;
gerçek sıradağlarda izotoplarla ölçülen kurutma oranı %30-50 (Smith 2014; Smith ve Evans 2007, Güney And'lar ~%50).

### 18. Bulut suyu düşme süresi (30 Kasım)

`cloud_fall_tau_s`: adımda yağan bulut suyu payı sabit %6 değil, 1 − exp(−adım süresi / τ); τ = 2000 s literatürden (Smith ve
Barstad 2004, dönüşüm + düşme). Sırt kurutma oranı (0.5°, Temmuz, sırt önündeki en çok buhar ile 150-350 km arkası):
Kaynak Sırası 43-46°K %23/21/19/34 → %60/51/39/42; Mor 14/20/26°D %40/44/72 → %50/56/73 (gerçek %30-50). 0.25°, korunum açık
taban → τ 2000: çanak BS 9.7 → 12.9, B 10.8 → 14.1, yağış 591 → 547 (Temmuz 120 → 99); kara B 33.8 → 34.8, C 18.3 → 18.1,
D 28.2 → 27.4; sınıfı değişen kara %5.6; ada Cs 77 → 77. Dünya dosyasına işlendi, zincir yeniden koşuldu (§19).

### 19. Korunum + düşme süresi ile zincir (30 Kasım; 0.25°)

Çanakta bitki: serin karışık orman 41 → 38, tayga 36 → 36, **bozkır 7 → 10**, tundra 9, ılıman yaprak döken 4 → 5;
hayvan: ılıman orman 39 → 38, kuzey ormanı 31, sulak alan 12 → 10, dağ 10, **bozkır sürüleri 6 → 9**.
Başlangıçtan (§11b tabanı, korunumsuz) bugüne: bozkır biyomu 5 → 10, bozkır sürüleri 4 → 9; çanak Köppen BS 4.6 → 12.9.
Yayındaki Dünyam: 63 / 59. Fizik düzeltmeleri çanağı kurutuyor ama orman kuşağından çıkarmıyor.

### 20. Yangınla ayakta kalan otlak (30 Kasım; bitki katmanı)

Kural ve dayanak `uretim/bitki/README.md` sonunda. Çanakta bitki: bozkır 10 → 18, serin karışık orman 38 → 36, tayga 36 → 32; hayvan: bozkır
sürüleri 9 → 16. Bütün karada bozkır biyomu %4.4 → %9.6. Dönüşen yerler orman ile otlak arasındaki geçiş şeritleri
(`yangin_otlagi.png`, kırmızı). Çanağın ortası (nem oranı ~1.0) orman kalıyor: yakıt kurumuyor. Test 36/36.

### 21. Gün uzunluğu taraması (1 Aralık; 0.25°, nem korunumu + düşme süresi, diğerleri Dünya)

Çanak (BS / B / yağış / Temmuz), kara (B / C / D / Cs / yağış), sınıfı değişen kara (24 saate göre), ada Cs / Cf:
24 s 12.9 / 14.1 / 547 / 99, 34.8 / 18.1 / 27.4 / 3.4 / 720, –, 77 / 0; 20 s 7.6 / 7.6 / 521 / 88, 29.1 / 24.0 / 30.1 / 3.8 / 813, 35.6, 48 / 39;
17 s 10.7 / 10.7 / 477 / 77, 31.1 / 30.4 / 23.3 / 4.8 / 848, 54.8, 14 / 78; **15 s 35.6 / 35.6 / 367 / 66, 38.1 / 33.6 / 12.5 / 7.5 / 822,
64.4, 10 / 81**; 12 s 38.7 / 92.3 (çöl) / 162 / 33, 40.3 / 35.7 / 7.8 / 12.1 / 764, 70.3, 1 / 38. 15 saatte çanağın batı yarısı BSk, doğusu
Dwb kalıyor; kıtanın kuzeybatısında 45-60°K boyunca geniş soğuk çöl (BWk) açılıyor; ada Akdeniz'den Cfa'ya dönüyor. Panel `gun_koppen.png`.

### 22. Ters dönüş, 15 saat (1 Aralık; 0.25°)

`rotation_sign` −1 + 15 saat; akıntılar aynalandı (`deney/akinti_ters.json`: her jirin batı/doğu kenarı özgün 15 saatlik sıcak/soğuk
değerini ve genişliğini değiş tokuş eder, yollar ters, ekvator soğuk dili batıda). Çanak (BS / yağış / Temmuz), kara (B / C / D / BS /
Cs / yağış), ada Cs / Cf: 15 s düz 35.6 / 367 / 66, 38.1 / 33.6 / 12.5 / 24.4 / 7.5 / 822, 10 / 81;
**15 s ters, aynalı akıntı 69.2 / 292 / 55, 39.9 / 32.2 / 11.4 / 30.4 / 3.1 / 812, 9 / 84**; 15 s ters, akıntı aynı 72.0 / 286 / 54,
40.2 / 32.1 / 11.2 / 30.6 / 3.5 / 849, 8 / 84. Kaynak Sırası'nın batısı (40-50°K) Dwa/Dwb'ye döndü, kuru kuşak dağların doğusunda
kalıyor; 52°K kuzeyinde batıda soğuk çöl (BWk) şeridi sürüyor. Ada Akdeniz değil (Cfa). Panel `ters_koppen.png`.

### 23. Dağların payı (1 Aralık; 0.25°, teşhis)

Çevre dağlar 30-62°K, −16..42°D kutusunda 1100 m'de kırpıldı (arazi değişikliği değil, `tara.py` `dag_kes`). Çanak (BS / yağış / Temmuz):
24 s dağlı 12.9 / 547 / 99, dağsız 2.0 / 901 / 181 (dağlar yağışın %39'unu kesiyor); 15 s ters dağlı 69.2 / 292 / 55, dağsız 53.2 / 360 / 78
(%19). Dağlar işe yarıyor; kalan yağışı kuşak ve rüzgâr yönü belirliyor. Panel `dagsiz_koppen.png`.

### 24. Ters dönüşte gün taraması (1 Aralık; 0.5°)

Çanak (BS / yağış) | 45°K kuzeyindeki karada kurak (B) payı (BW) | kara B / D / Cs:
24 s düz 12.7 / 568 | 4.0 (0.7) | 35.7 / 27.6 / 3.7; 15 s düz 34.8 / 404 | 62.8 (24.0) | 39.7 / 12.7 / 5.5;
15 s ters 63.8 / 313 | 64.6 (13.5) | 40.6 / 12.1 / 3.0; 15.5 s ters 46.5 / 350 | 55.8 (11.1); 16 s ters 23.6 / 393 | 46.2 (9.2);
17 s ters 7.9 / 486 | 32.7 (5.2); 18 s ters 5.8 / 561 | 26.5 (3.2); 20 s ters 3.2 / 593 | 13.9 (1.5); 24 s ters 7.7 / 652 | 13.0 (0.5).
Çanağı kurutan her gün uzunluğu aynı enlem kuşağının tamamını kurutuyor (çanak 36-54°K, kuru kuşak da o enlemlerde):
çanak BS ile kuzeyin kurak payı birlikte iniyor. Kuşaktan bağımsız ayrım ancak boylama bağlı etkenlerle (dağlar, denize uzaklık).
Panel `gun_ters_koppen.png`.

### 25. Yönlü bırakma ve sırt yükseltme (1 Aralık; 0.25°)

Teşhis: sırtları yükseltmek (izotrop yayılmayla) çanağı kurutmuyordu: Kaynak +1000 516 mm, Mor +1000 540, ikisi +1000 503, ikisi
+2000 480 (taban 547). Sebep engellenen nemin her yöne 800 km yayılması: dar sırtta tutulan nem arkaya sızıyor. `blocking_spread_dir`
yayılmayı yalnız rüzgâr üstüne yapar (özyinelemeli üstel çekirdek). Sırt ekleme: 1000 m'de 0, 2000 m ve üstünde tam (`dag_ekle`);
Kaynak kutusu 39-51°K −9..−1°D, Mor 34-44°K 8..37°D. Çanak (BS / B / yağış / Temmuz), kara (B / C / D / yağış), çanak dışı değişen:
yönlü, bugünkü sırtlar 26.6 / 27.6 / 439 / 77, 38.0 / 18.0 / 24.5 / 758, 8.7; Kaynak +1000 44.5 / 45.7 / 397 / 68, 40.3 / 22.1, 8.9;
Mor +1000 38.8 / 40.0 / 396 / 69, 39.8 / 22.1, 9.9; **ikisi +1000 57.3 / 59.1 / 355 / 60, 42.3 / 18.2 / 19.5 / 758, 10.1**. Ada Cs 81.
Kuzeybatı ıslak kalıyor (15 saatlik gündeki kuzey çöl kuşağı yok). Panel `yonlu_sirt_koppen.png`.

### 26. Kaynak Sırası +1000 m ve yönlü bırakma, zincir (1 Aralık; 0.25°)

Dünya dosyasında `blocking_spread_dir` 1; arazide Kaynak Sırası (39-51°K, −9..−1°D) 1000 m üstü yamaçlar +1000 m'ye kadar (en yüksek
3955 → 4955 m; 16k'da yaklaşık X 7713-7993, Y 2229-2610). GEÇİCİ: sahibi Merak'ta yapana kadar; kabartma görseli eski. Doğrulama: çanak
BS 43.9, yağış 401 mm (deneme 44.5 / 397). Zincir, test 36/36. Çanakta bitki: **bozkır 18 → 46**, serin karışık orman 36 → 20, tayga
32 → 13, ılıman yaprak döken 8, tundra 7, soğuk çöl 3; hayvan: **bozkır sürüleri 16 → 41**, ılıman orman 25, kuzey ormanı 11, dağ 9,
sulak alan 7. Yayındaki Dünyam: 63 / 59. Haritalar `kaynak1000_bitki.png`, `kaynak1000_hayvan.png`.

### 27. Sahibin Kaynak düzenlemesi (1 Aralık; 0.25°)

`kaynak_arti_16k.png` (girdi/dunyam_ana_16k.png yerine): 16k'da 49976 piksel (X 7794-8308, Y 1989-2613), tuvalde 5150 piksel,
39.5-57.2°K −6.6..7.8°D, ortalama +218 m, en çok +550 m; bölgede en yüksek 3955 → 4349 m. Benim geçici +1000 m denemem geri alındı.
Yönlü bırakma açık. Çanak (Köppen BS / yağış / Temmuz) 34.2 / 429 / 75 (eski sırt 26.6 / 439 / 77, +1000 deneme 43.9 / 401 / 68).
Çanakta bitki: **bozkır 40**, serin karışık orman 24, tayga 18, tundra 8, ılıman yaprak döken 4, soğuk çöl 3; hayvan: **bozkır sürüleri 36**,
ılıman orman 27, kuzey ormanı 15, dağ 9, sulak alan 8. Zincir bir kez bitki adımından sonra sessizce kesildi, kaldığı yerden sürdü.

### 28. Kurak mevsim yağışı (1 Aralık; 0.5°)

Savan teşhisi (0.5°, şimdiki deney): Aw karanın %7.1'i, %78'i güneybatı kıtasında 0-15°K, kıyıya ortanca 78 km. Aw'de yıllık 1260 mm,
en kurak ay 3.8 mm, 5 ay < 60 mm (Am için en kurak ay ≥ 50 gerekir). ITCZ −7..+7°; Ocak'ta rüzgâr kıtadan denize (v −6.2 m/s),
Temmuz'da denizden (+2.6). Kara min/max ay oranı 0.044 (Dünya gözlemi 0.249).
Denemeler (Aw / Am / Af / min-max, kara B / C / yağış, çanak BS / yağış): taban 7.1 / 0.6 / 0.1 / 0.044, 37.3 / 17.8 / 790, 22.9 / 520;
`moist_crit_soft` 0.1 7.0 / 0.9 / 0.5 / 0.070, 32.4 / 21.7 / 822, 24.3 / 507; `div_var_frac` 0.15 değişim yok;
yeni `coast_moist_frac` 0.6 (deniz meltemi nemi, sıcaklıktaki yerel terimle aynı katsayılar) 6.6 / 1.2 / 0.7 / 0.073, 29.7 / 22.3 / 987,
13.3 / 609; ikisi 4.9 / 1.7 / 2.5 / 0.110, 23.4 / 27.4 / 1047, 11.4 / 611. Meltem tabanı her adımda yeniden uygulandığı için kıyı
sınırsız bir nem kaynağı gibi davranıyor, nem içeri taşınıp bütün kıtayı ıslatıyor (kara yağışı +25 %, çanak bozkırı kayboluyor);
savan ise az azalıyor. Hiçbiri uygulanmadı.

## Kıta içi kış yağışı düzeltmesi denemesi (6 Aralık)

Sahibi: "motorun bilinen kusuru düzeltilsin, deneyelim". Düzenek `dogrulama/` (motor gerçek Dünya'da: ETOPO 60″ arazi, kaba
akıntılar `dunya_kur.py`, Dünyam'ın params'ı aynen; WorldClim 2.1 ve Beck 1 km Köppen ile kıyas `kiyas.py`, 1°). Motor
değişikliği `uretim/iklim/motor/moisture.py` `eddy_baro_k` (varsayılan 0 = kapalı, bit bit eski): gezici girdapların nem taşıması
deniz seviyesine indirilmiş sıcaklığın kuzey-güney eğimiyle büyür (Stone 1972; fırtına yolları kışın güçlü).

**Gerçek Dünya (kara, alan ağırlıklı):**

| ayar | Köppen ana grup | tam sınıf | yıllık yağış r | kış, kıyıdan 0-300 / 700-1200 / >2000 km (model/gözlem) | B payı (Beck %33) |
|---|---|---|---|---|---|
| Dünyam'ın bugünkü params'ı | 0,488 | 0,209 | 0,29 | 0,64 / 0,10 / 0,02 | %68 |
| + eddy_baro_k 8 | 0,529 | 0,209 | 0,27 | 0,84 / 0,56 / 0,31 | %60 |
| + eddy_baro_k 16 | 0,556 | 0,221 | 0,23 | 1,13 / 0,87 / 0,53 | %55 |
| motor varsayılanı (korunum ve bulut düşme süresi kapalı) | 0,621 | 0,233 | 0,45 | 1,01 / 0,44 / 0,38 | %37 |

Yan bulgu: Dünyam'ın bugünkü params'ı (nem korunumu, bulut düşme süresi 2000 s) gerçek Dünya'da motor varsayılanından belirgin
kötü; bu ayarlar Dünya'da hiç sınanmamıştı. Fırtına terimi (`storm_c`) kıta içine etkisiz çıktı.

**Dünyam (0,5°):**

| ayar | sınıfı değişen kara | kara yağışı | ≥50°K Kasım-Mart yağışı | bozkır poligonu: yağış / BS | buzul doruğu buzu (sıfırdan) | bugünkü iklimle sıfırdan buz |
|---|---|---|---|---|---|---|
| bugünkü | | 798 mm | 133 mm | 550 mm / %19 | %5,0 | %0,8 |
| k 8 | %19 | 891 mm | 217 mm | 903 mm / %5 | %9,2 | %2,5 |
| k 16 | %25 | 1026 mm | 287 mm | 1283 mm / %1 | %16,2 | %5,4 |

k 16'da tohumsuz, şişirmesiz bir kuzey örtüsü çıkıyor (50°K kuzeyinin %58'i; -2 K soğuk başlangıçla %74): 2'nin kuzeyi,
1'in kuzeybatı ucu, Mor'un doğu ucu. Bedeli: Tuzak Çanağı'nın yağışı 2,3 katına çıkıyor ve bozkır kalmıyor (girdap nemi
kuru çukurlara da taşıyor, yalnız kışın değil yazın da); gerçek Dünya'da yıllık yağışın uzamsal korelasyonu 0,29 → 0,23;
bugünkü iklimde dağlarda buz (%5,4). Görsel `uretim/buzul/kita_buzu_kis.png`.

**Köppen haritası** (`dogrulama/koppen_kiyas.png`, 0,5°): değişim kuzeyde. Kuzey ve Tuzak Çanağı'nda BSk ve Dwb/Dwc'nin bir
kısmı Dfb/Dfc'ye döner (kurak kış kalkar), poligonda BSk neredeyse biter. Güneydeki çöller (BWk, BWh) yerinde kalır, yer yer
genişler. Ana gruplar: bugünkü A 8, B 36, C 18, D 26, E 12; k 8: 7 / 34 / 17 / 30 / 12; k 16: 7 / 32 / 18 / 31 / 12.

**Fizik dışı yanlar (dürüst döküm):**
- Yeni kuralın YÖNÜ fiziksel (girdap taşıması baroklinikliğe bağlı), BÜYÜKLÜĞÜ ayar: k 8'de etkin girdap difüzivitesi ~2,3e6,
  k 16'da ~4,3e6 m²/s; motor notundaki fiziksel değer ~1e6. k 16 gerçekçi değerin ~4 katını istiyor: eksik bir süreci
  (gezici siklonların kendisi) büyütülmüş difüzyonla telafi ediyor. eddy_baro_ref (5 K/1000 km) ve üst sınır (0,5) sayısal seçim.
- Dünyam'da kural mevsim seçmiyor: kara ağırlıklı kuzeyde deniz seviyesi sıcaklığının kuzey-güney eğimi yazın da kışınki kadar
  (medyan 4,8 / 4,5 K/1000 km; Dünya'da kış yazın ~2 katı). Çanak'ın yaz yağışının da artması buradan.
- Önceden var olan ve fiziksel mekanizması olmayan girdi: "İç Deniz mevsimsel genlik" (iç denize elle +4..+10,6 °C, 900 km;
  30 Kasım "çöl ve ada" isteği). Akıntılar elle yazılı (bilerek, CLAUDE.md 2.1). k_itcz 0,3 Dünya'da doğrulanmış 0,2'den
  büyük ve kuşaklar ITCZ ile katı kayıyor (CLAUDE.md 8).
- Buz modelinde buz-albedo yok (bilerek); "tohum" senaryoları şişirmeydi ve kullanılmıyor.

**Mevsim denemesi (eddy_baro_mevsim):** motorun sıcaklık alanında kuzey-güney eğimi mevsimle pek değişmiyor (35-65°K kış/yaz:
gerçek Dünya'da motor 1,2, Dünyam'da 0,94; WorldClim gözlemi 1,7), o yüzden sıcaklıktan türeyen kural kışı seçemiyor.
Mevsim, atmosfer üstü ışınımın kuzey-güney eğiminden alındı (45°K'de kış/yaz ~4,9; üs 0,33 ile gözlenen 1,7'ye iner;
yalnız eğiklik ve yıldan). Gerçek Dünya'da kıta içi yaz fazlası biraz azaldı (1200-2000 km: 1,53 → 1,37), kış biraz arttı.
Dünyam'da etkisi küçük: Tuzak Çanağı k 8'de 903 → 893 mm (yaz 593 → 545, kış 182 → 214), BS %5 → %6.

**Teşhis:** Çanak yağışı mevsimden değil yöntemden artıyor. Girdap karışımı (`grid.smooth`) nemi araziye bakmadan yayıyor: sırtlar
(Çanak Sıraları, Mor) engel değil. Kapalı çanak tanımı gereği nem çukuru olduğu için her karışım artışı oraya su taşıyor.
Gerçekte alçak seviye nem taşınımını sırtlar keser. Sıradaki fiziksel adım: girdap karışımına engellenme (sırt yüksekliğine
göre kısılan komşu karışımı); 23 Eylül'de çöl denemesinde benzeri yazılmıştı (`_col`).


**Engelli girdap denemesi (eddy_engel_m 1000, eddy_engel_serbest_m 600; mevsim 0,33):** girdap karışımı Gauss yerine iki yönlü
üstel süzgeçle, her hücre sınırında geçirgenlik exp(-max(0, |dz| - 600 m) / 1000 m). Gerçek Dünya (1°):

| ayar | Köppen ana | r | kış, kıyıdan 0-300 / 700-1200 / >2000 km | yaz 1200-2000 km |
|---|---|---|---|---|
| bugünkü | 0,488 | 0,29 | 0,64 / 0,10 / 0,02 | 1,10 |
| k 16 mevsimli, engelsiz | 0,553 | 0,23 | 1,22 / 0,96 / 0,57 | 1,37 |
| k 8 mevsimli, engelli | 0,516 | 0,27 | 0,79 / 0,43 / 0,13 | 1,07 |
| k 16 mevsimli, engelli | 0,542 | 0,24 | 0,97 / 0,71 / 0,26 | 1,11 |

Dünyam (0,5°):

| ayar | sınıfı değişen | kara yağışı | ≥50°K kış | Çanak (kış / yaz) | Çanak BS | buzul doruğu buzu | 50°K kuzeyi | bugünkü iklimle sıfırdan |
|---|---|---|---|---|---|---|---|---|
| bugünkü | | 798 | 133 | 550 (52 / 414) | %19 | %5,0 | %16 | %0,8 |
| k 16 mevsimli, engelsiz | %25 | 1032 | 303 | 1217 (349 / 669) | %2 | %16,0 | %58 | %5,4* |
| k 8 mevsimli, engelli | %20 | 869 | 180 | 671 (121 / 450) | %9 | %6,9 | %24 | |
| k 16 mevsimli, engelli | %25 | 989 | 219 | 838 (192 / 506) | %5 | %10,6 | %34 | %3,3 |

(*engelsiz mevsimsiz k 16.) Engel çanağı kısmen korur ama kuzeye giden kış nemini de keser: Dünyam'da kuzey ovalarına giden
nem de sırtların (Çanak Sıraları, Kaynak) üstünden geçiyor. Bozkır ile kıta buzu aynı nemi paylaşıyor; tek bir gezegen çapında
kural ikisini birden vermiyor. Görseller `uretim/buzul/kita_buzu_engel.png`, `dogrulama/koppen_kiyas_engel.png`.

