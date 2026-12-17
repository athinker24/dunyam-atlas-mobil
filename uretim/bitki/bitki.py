"""Bitki örtüsü: iklimden doğal (potansiyel) bitki örtüsü, biyom haritası.

    python uretim/bitki/bitki.py            # ~1 dk; data/bitki.png ve uretim/bitki/bitki.json yazar

Yöntem: BIOME1 (Prentice vd. 1992, J. Biogeography 19:117-134) biyoiklim
sınırlarından uyarlanmış kural tablosu. Değişkenler:
- Tc: en soğuk ay ortalaması (°C), Tw: en sıcak ay ortalaması
- GDD5, GDD0: 5 ve 0 °C üstü gün-derece toplamı (aylık ortalamadan, ay gün
  sayısı gezegenin yılından)
- alfa: yıllık gerçek buharlaşma / potansiyel buharlaşma (AET/PE). BIOME1'de
  Priestley-Taylor alfası; burada su modelinin (uretim/su/akim.py) Oudin PE'si ve
  150 mm toprak kovasıyla bulunan AET. Aynı büyüklük (0 kurak, 1 nemli).
İklim su modeliyle aynı yoldan kaynak araziye (~0.088°) indirilir, yani
dağlarda sıcaklık yükseklikle düşer (5.2 K/km) ve ağaç sınırı kendiliğinden
çıkar.

Eşikler (bitki işlev tipleri, Prentice vd. 1992 Tablo 1):
  tropik yaprak dökmeyen      Tc >= 15.5, alfa >= 0.80   (burada Tc >= 18, Köppen A)
  tropik yağmurla yeşeren     Tc >= 15.5, 0.45 <= alfa <= 0.95   (burada Tc >= 18)
  ılık yaprak dökmeyen        Tc >= 5,    alfa >= 0.65
  ılıman yaz yeşil (yaprak döken) -15 <= Tc <= 15.5, GDD5 >= 1200, alfa >= 0.65
  serin iğne yapraklı         -19 <= Tc <= 5, GDD5 >= 900, alfa >= 0.65
  boreal iğne yapraklı        -35 <= Tc <= -2, GDD5 >= 350, alfa >= 0.75
  boreal yaz yeşil            Tc <= 5, GDD5 >= 350, alfa >= 0.65
  sert yapraklı / sukulent    Tc >= 5, alfa >= 0.28
  sıcak ot/çalı               Tw >= 22, alfa >= 0.18
  serin ot/çalı               GDD5 >= 500, alfa >= 0.33   (17 Aralık'a dek yanlışlıkla GDD0)
  soğuk ot/çalı (tundra)      GDD0 >= 100, alfa >= 0.33
  sıcak çöl çalısı            Tw >= 22
  soğuk çöl çalısı            GDD0 >= 100
Ağaçlar otlardan, otlar çöl çalılarından baskındır (BIOME1 baskınlık
sırası); biyom baskın tiplerin birleşiminden adlandırılır.

Denetim (17 Aralık): eşikler Tablo 1'in Szelepcsényi vd. 2022'deki (Hungarian Geographical
Bulletin 71(1):3-19, Tablo 1-2) aynen basımıyla karşılaştırıldı. Tek yazım hatası serin otun
GDD0 >= 500 yazılmasıydı (makalede GDD5); düzeltildi. Biyom birleşimlerindeki farklar
uretim/bitki/README.md "BIOME1 denetimi" bölümünde.

Kalıcı kar (su modelinde hiç erimeyen kar) buz sayılır. Göl ve deniz
boştur (uygulamada su katmanı çizer).
"""
import json, os, sys
import numpy as np
from scipy import ndimage
from PIL import Image
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
sys.path.insert(0, os.path.join(_Y.U("su"))); _Y.ekle("iklim")
import akim
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "ortak")); from sade import ton as _ton  # noqa: E401,E402

# kod: (ad, açıklama, Dünya'da örnek, renk)
BIYOM = {
    1: ("Tropikal yağmur ormanı", "Yıl boyu sıcak ve nemli; yaprağını dökmeyen, çok katlı sık orman.",
        "Amazon, Kongo, Borneo", (22, 92, 48)),
    2: ("Tropikal mevsimsel orman", "Sıcak ve kurak bir mevsimi var; ağaçlar kurak aylarda yapraklarının bir kısmını döker.",
        "Hindistan'ın batı kıyısı, Güneydoğu Asya muson ormanları", (60, 128, 52)),
    3: ("Tropikal kuru orman ve savan", "Kurak mevsim uzun; seyrek ağaçlı otlak ya da kurak mevsimde yaprak döken orman.",
        "Serengeti, Brezilya Cerrado'su", (176, 170, 62)),
    4: ("Ilık yaprak dökmeyen orman", "Kışı ılık, yağışı bol; defne, meşe, kâfur gibi geniş yapraklı yeşil orman.",
        "Güney Çin, Güney Japonya, Karadeniz'in doğusu", (48, 138, 108)),
    5: ("Ilıman yaprak döken orman", "Kışı soğuk, yazı ılık ve nemli; kayın, meşe, akçaağaç.",
        "Batı ve Orta Avrupa, ABD'nin doğusu", (120, 170, 70)),
    6: ("Serin karışık orman", "Yaprak döken ağaçlarla iğne yapraklıların karışımı; kışları sert.",
        "Güney İskandinavya, Büyük Göller çevresi", (70, 118, 90)),
    7: ("Tayga (iğne yapraklı kuzey ormanı)", "Uzun, çok soğuk kış, kısa yaz; ladin, köknar, çam.",
        "Sibirya, Kanada", (40, 84, 78)),
    8: ("Soğuk yaprak döken orman", "Kışı çok soğuk ve kuru; iğne yapraklarını kışın döken karaçam ormanı.",
        "Doğu Sibirya karaçam ormanları", (112, 132, 112)),
    9: ("Maki ve sert yapraklı çalılık", "Ilık, kurak yaz; kuraklığa dayanıklı sert yapraklı çalı ve seyrek ağaç.",
        "Akdeniz kıyıları, Kaliforniya chaparral'ı", (150, 128, 72)),
    10: ("Kurak çalılık ve dikenli savan", "Sıcak ve yarı kurak, yağışı yazın; kuraklığa dayanıklı dikenli çalı, seyrek ağaç ve ot.",
         "Sahel, Hindistan'ın dikenli çalılıkları, Brezilya Caatinga'sı", (214, 176, 96)),
    11: ("Bozkır (serin otlak)", "Soğuk kışlı, yarı kurak; uzun ya da kısa otlu ağaçsız ova.",
         "Kazak ve Moğol bozkırı, Kuzey Amerika çayırları", (208, 200, 138)),
    12: ("Tundra", "Ağaç yetişemeyecek kadar kısa ve serin yaz; yosun, liken, cüce çalı.",
         "Kuzey Kanada, Sibirya kıyısı; dağlarda ağaç sınırının üstü", (156, 176, 170)),
    13: ("Sıcak çöl", "Sıcak ve çok az yağışlı; seyrek çalı ya da çıplak toprak.",
         "Sahra, Arabistan", (232, 206, 146)),
    14: ("Soğuk çöl ve yarı çöl", "Az yağışlı, kışı soğuk; seyrek çalı (pelin, geven).",
         "Gobi, Tibet'in kuzeyi, Patagonya", (190, 176, 150)),
    16: ("Kuru ağaçlık ve açık orman", "Kışı uzun ve kurak, yağışı yazın; kışın yaprağını döken seyrek ağaçların altında ot ve çalı. İklim kurak sayılmaz ama ağaçlar kapalı orman oluşturamaz.",
         "Hindistan'ın kuru yaprak döken ormanları, Güney Afrika bushveld'i", (132, 150, 78)),
    15: ("Buz ve kutup çölü", "Kalıcı kar ve buz ya da bitkilerin yaşayamayacağı kadar soğuk.",
         "Antarktika, Grönland; en yüksek zirveler", (238, 242, 246)),
    # 8 Aralık: iklimden değil ana kayadan (aşağıda SERPANTIN)
    17: ("Serpantin çalılığı", "Ofiyolitin serpantinit toprağı (magnezyum çok, kalsiyum az, nikel) kapalı ormana izin vermez; iklim orman kaldırsa da bodur ağaç, çalı ve bu toprağa özgü otlar.",
         "Klamath Dağları (Kaliforniya), Yeni Kaledonya makisi, Balkanların serpantin tepeleri", (122, 132, 96)),
}
BIYOM = {k: v[:-1] + (_ton(v[-1]),) for k, v in BIYOM.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 9 Aralık, KATMAN_TASARIMI 3. aşama (sahibi görselle: "Yeni paleti al"): Görünüm'ün doğal renk aileleri; aynı ailedeki
# sınıflar yakın tonlarda (ılıman orman taze yeşiller, kuzey ormanı koyu deniz yeşili, çöl kum, bozkır saman)
BIYOM_RENK = {1: (14, 88, 60), 2: (52, 118, 54), 3: (150, 148, 58), 16: (112, 122, 46), 4: (48, 130, 78), 5: (96, 146, 44), 6: (76, 108, 58), 7: (26, 66, 62), 8: (70, 96, 84), 9: (128, 120, 56), 10: (178, 140, 82), 17: (106, 112, 84), 11: (214, 186, 104), 12: (150, 152, 142), 13: (238, 212, 150), 14: (206, 188, 156), 15: (244, 247, 250)}
BIYOM = {k: v[:-1] + (_ton(BIYOM_RENK[k], 0.8, 0.0),) for k, v in BIYOM.items()}   # 10 Aralık, sahibi: "Doygunluğu biraz azaltabiliriz"
# Serpantin kuralı (8 Aralık, sahibi: "hepsini yap"): ofiyolit (uretim/kaya/kaya_taslak.py, açıktaki ana kaya) üstünde
# orman ve ağaçlık biyomları serpantin çalılığına döner (Brady vd. 2005, "Evolutionary ecology of plant adaptation to
# serpentine soils"; Kruckeberg 2002). Otlak, çöl, tundra değişmez: zaten ağaçsızlar.
SERPANTIN_ORMAN = (1, 2, 3, 4, 5, 6, 7, 8, 9, 16)


def degiskenler(d, w):
    T = d["Tay"]
    _, ay_gun = akim.ay_gunleri(w)
    Tc, Tw = T.min(0), T.max(0)
    gdd5 = (np.maximum(T - 5, 0) * ay_gun).sum(0)
    gdd0 = (np.maximum(T, 0) * ay_gun).sum(0)
    alfa = np.where(d["PE"] > 1, d["AET"] / np.maximum(d["PE"], 1), 1.0)
    return Tc, Tw, gdd5, gdd0, np.clip(alfa, 0, 1)


def siniflandir(Tc, Tw, gdd5, gdd0, alfa, buz, K=None):
    # bitki işlev tipleri (Prentice vd. 1992 Tablo 1)
    # Tropik eşiği BIOME1'de Tc >= 15.5 °C; burada Köppen A sınırı 18 °C
    # (27 Eylül, sahibi işaretli bölge: "iklim olarak çok az kısmı savan").
    # 15.5-18 °C'lik kışı ılık C iklimleri (Cwa, Cwb, Cfa) tropik sayılıp
    # savan çıkıyordu; atlasın iklim haritası oraya C diyor. Köppen'in 18 °C
    # sınırı da bitki örtüsünden türetilmişti (sıcak ister "megaterm" bitkiler).
    TROPIK = 18.0
    te = (Tc >= TROPIK) & (alfa >= 0.80)
    tr = (Tc >= TROPIK) & (alfa >= 0.45) & (alfa <= 0.95)
    wte = (Tc >= 5) & (alfa >= 0.65)
    ts = (Tc >= -15) & (Tc <= 15.5) & (gdd5 >= 1200) & (alfa >= 0.65)
    ctc = (Tc >= -19) & (Tc <= 5) & (gdd5 >= 900) & (alfa >= 0.65)
    bec = (Tc >= -35) & (Tc <= -2) & (gdd5 >= 350) & (alfa >= 0.75)
    bs = (Tc <= 5) & (gdd5 >= 350) & (alfa >= 0.65)
    ss = (Tc >= 5) & (alfa >= 0.28)
    wg = (Tw >= 22) & (alfa >= 0.18)
    cg = (gdd5 >= 500) & (alfa >= 0.33)
    cold = (gdd0 >= 100) & (alfa >= 0.33)
    hd = Tw >= 22
    cd = gdd0 >= 100
    k = np.full(Tc.shape, 15, np.uint8)          # varsayılan: kutup çölü
    # baskınlık sırası: aşağıdan yukarı yazılır, üstteki kural öncekini ezer
    k[cd] = 14
    k[hd] = 13
    k[cold] = 12
    k[cg & ~hd | cg & (Tw < 22)] = 11
    k[wg] = 10
    k[cg & wg & (Tc < 5)] = 11                   # soğuk kışlı sıcak yazlı otlak: bozkır
    k[ss] = 9
    k[bs] = 8
    k[bec] = 7
    k[ctc & ~bec] = 6                            # serin iğne yapraklı (ts'siz): karışık/iğne yapraklı
    # BIOME1: ılıman yaprak döken orman = yaz yeşil (ts) baskın; boreal iğne
    # yapraklı (bec) da yetişiyorsa serin karışık orman
    k[ts & bec] = 6
    k[ts & ~bec] = 5
    k[wte & ~te & ~tr] = 4
    k[wte & ts & (Tc < 5)] = 5
    k[tr & ~te] = 3
    # Tropik ormanlar nem oranıyla (8 Aralık, gerçek Dünya sınaması; sahibi: "Bitki ve hayvan
    # şeylerini düzeltme işine"). BIOME1'de tropik yaprak dökmeyen (α >= 0.80) ile yağmurla
    # yeşeren (0.45-0.95) birlikteyse biyom mevsimsel ormandı: yağmur ormanı için α > 0.95
    # gerekiyordu. Gerçek Dünya'da gözlenen yağmur ormanının α medyanı 0.92 (çeyrekler
    # 0.83-0.99), yaprak döken tropik ormanınki 0.69 (0.55-0.79); eski kural gözlenen yağmur
    # ormanının %36'sını buluyordu, bu %74'ünü (Ramankutty ve Foley 1999; gercek/README.md).
    # Şimdi: α >= 0.80 yağmur ormanı, 0.70-0.80 mevsimsel orman, 0.45-0.70 kuru orman ve savan.
    k[(Tc >= TROPIK) & (alfa >= 0.70) & (alfa < 0.80)] = 2
    k[te] = 1
    # Köppen'le (motorun kendi sınıfı, aynı ızgarada) üç düzeltme, 27 Eylül
    # denetimi (sahibi: "savan çok mu oldu", "dünyamın bilgilerine uygun"):
    # 1) Tundra: serin ot (27 Eylül'de yanlışlıkla GDD0 >= 500 yazılmıştı) Tw < 10 °C yerleri de
    #    kapsıyordu ve Köppen ET'nin yarısı bozkır çıkıyordu (GDD5 medyan 62,
    #    Tw 6.5 °C). En sıcak ay 10 °C altı ya da GDD5 < 350 ise tundra
    #    (Köppen'in ET sınırı ağaç sınırıdır; 350 BIOME1'in boreal ağaç eşiği).
    k[(k == 11) & ((Tw < 10) | (gdd5 < 350))] = 12
    if K is not None:
        Cs = np.isin(K, (8, 9, 10))
        # 2) BIOME1 yağışın ZAMANINA bakmaz: kışı ılık (Tc >= 15.5) Akdeniz
        #    ikliminde (Köppen Cs) kurak mevsim yaza düşer, sert yapraklılar
        #    baskındır: savan değil maki. Önceki sürüm Cs'yi kendi ölçütüyle
        #    arıyordu ve tropikte kurak mevsim en sıcak aylara denk geldiği
        #    için Aw'nin yarısını da maki yapıyordu; artık yalnız Köppen Cs.
        k[(k == 3) & Cs] = 9
        # 3) Sert yapraklı çalı Cs dışında (yağış yazın; BSh, kurak Cw):
        #    maki değil kurak çalılık ve dikenli savan (BIOME1'in "xerophytic
        #    woods/scrub" biyomu ikisini birlikte tutar).
        k[(k == 9) & ~Cs] = 10
        # 4) Köppen Am (muson iklimi) muson ormanıdır. Burada nem oranı
        #    düşük çıkıyor (Am medyan 0.74 < 0.80) çünkü motorun yağışı
        #    Dünya'nınkinin iki katı mevsimsel (CLAUDE.md §8): yağış birkaç
        #    ayda boşalıp akışa gidiyor. Am'de savan -> mevsimsel orman.
        k[(K == 2) & np.isin(k, (3, 10))] = 2
        # 5) Köppen f (her ay yağışlı: Cfa, Cfb, Df) kurak çalılık olamaz;
        #    nem oranı 0.65'in biraz altında kalan bu yerler ormandır (ılık
        #    kışlıysa yaprak dökmeyen, değilse yaprak döken).
        # 6) Kurak çalılık yalnız Köppen B'de (BS, BW). İklimi kurak olmayan
        #    (Cw, Dw) ama nem oranı ormana yetmeyen yerde (0.28-0.65) örtü
        #    kuru ağaçlık / açık ormandır (sahibi işaretli bölge, 27 Eylül:
        #    "iklim olarak çok az kısmı savan ama tamamen kurak bitki örtüsü").
        B = np.isin(K, (4, 5, 6, 7))
        k[(k == 10) & ~B & ~np.isin(K, (14, 15, 16, 25, 26, 27, 28))] = 16
        f = np.isin(K, (14, 15, 16, 25, 26, 27, 28))
        k[(k == 10) & f & (Tc >= 5)] = 4
        k[(k == 10) & f & (Tc < 5)] = 5
        # 7) "Kurak çalılık ve dikenli savan" SICAK kurak iklimin örtüsüdür (Köppen h: yıllık
        #    ortalama >= 18 °C). BIOME1 sıcak otu yalnız en sıcak aya bakar (Tw >= 22), kışı
        #    soğuk yarı kuraklar da girer: bu biyomun %43'ü BSk'deydi, hayvan katmanında savan
        #    sürüsü, toprakta Kastanozem olarak görünüyordu (2 Aralık, sahibi: "toprak iklimle,
        #    hayvan sürüleri iklimle uyuşmuyor"). Soğuk kurakta (k): BSk bozkır, BWk soğuk çöl.
        k[(k == 10) & (K == 7)] = 11
        k[(k == 10) & (K == 5)] = 14
        # 8) Çöl de aynı ölçütle: "Sıcak çöl" Köppen BWh, BWk soğuk çöl ve yarı çöl (8 Aralık).
        #    BIOME1'in sıcak çöl çalısı yalnız en sıcak aya bakıyordu (Tw >= 22): kışı soğuk
        #    çöller (gerçek Dünya'da İran platosu, Gobi'nin güneyi, Taklamakan) sıcak çöl çıkıyordu.
        k[(k == 13) & (K == 5)] = 14
    k[buz] = 15
    return k


# YANGINLA AYAKTA KALAN OTLAK (30 Kasım, deney). BIOME1 potansiyel örtüdür,
# yangını bilmez. Gerçekte nemli otlakların büyük kısmı yangınla ayakta kalır:
# yangınsız bir dünyada kapalı orman bitkili alanın %27'sinden %56'sına çıkar
# (Bond, Woodward ve Midgley 2005); Kuzey Amerika'nın uzun otlu çayırı
# 625-1200 mm yağışta, ormanın yetişebileceği iklimde, yangın sıklığıyla
# (10 yılda bir ya da daha sık) otlak kalır; orman yangından korunan dere
# yataklarında ve yarlarda tutunur (USDA FEIS).
#
# 8 Aralık: kural bütün enlemlere genişletildi (sahibi, gerçek Dünya sınamasından
# sonra: "1 olsun"). Önce yalnız kışı soğuk (Tc < 5) ormanlara uygulanıyordu. Gerçek
# Dünya'da (gercek/README.md, "Yangın"): modelin orman, gözlemin savan dediği tropik
# yerlerde kurak mevsim uzun (kurak ay 4, ormanda 2; su açığı -323 mm, ormanda -138),
# ılık kuşakta açık alanlar daha kuru ve düz. Gezegen çapında tek kural; bir orman
# hücresi (tropik, ılık, ılıman, karışık, kuru ağaçlık) şu dördü birlikteyse yanar:
#  - nem oranı < YANGIN_ALFA (0.90, önceki kuralla aynı): yakıt kuruyabiliyor
#  - kurak mevsimin birikimli su açığı (yağış eksi potansiyel buharlaşma, iki yıl
#    dönülür) yıllık potansiyel buharlaşmanın YANGIN_ACIK_ORAN'ından (%25) derin:
#    ot kurur (Malhi vd. 2009'un MCWD'si gibi; oran, çünkü sabit bir mm eşiği serin
#    iklimde çok sert: -300 mm Tuzak Çanağı'nın bozkırını %44'ten %34'e indiriyordu)
#  - en az bir büyüme ayında (T > 5 °C) yağış < potansiyel buharlaşmanın yarısı
#  - düz arazi: ~50 km pencerede yükseklik farkı < YANGIN_ROLYEF; yangın
#    kesintisiz düzlükte yayılır, yarlar ve sırtlar onu keser
# Yanan ormanın yerine gelen açık örtü kışa göre: Tc >= 18 tropik savan (3),
# 5-18 kuru ağaçlık ve açık orman (16), < 5 bozkır (11). Eşikler gerçek Dünya'da
# Ramankutty ve Foley 1999 ile seçildi (biyom uyumu %48,2 -> 48,8, RESOLVE topluluk 59,6 -> 59,7;
# -300 mm ve 0.85 gerçek Dünya'da biraz daha iyiydi, 49,1 ve 59,9, ama çanağı bozuyordu);
# kazanç küçük: aynı iklimde orman ile savan iki kararlı durum, hangisinin olduğunu
# yangın geçmişi belirler (Staver vd. 2011), kural yalnız çoğunluğu tutturabilir.
YANGIN = True
YANGIN_ALFA = 0.90
YANGIN_ACIK_ORAN = 0.25
YANGIN_ROLYEF = 300.0
YANGIN_PENCERE_KM = 50.0
# tayga (7) ve soğuk yaprak döken orman (8) dışarıda: kuzey ormanı yanar ama yeniden
# ormanlaşır, otlağa dönmez; kural tayga düzlüklerini bozkır yapıyordu (2 Aralık:
# bozkır biyomunun %17'si Dfc/Dwc/Dsc'deydi)
YANGIN_ORMAN = (1, 2, 4, 5, 6, 16)


def su_acigi(Pay, PEay):
    """Kurak mevsimin en derin birikimli su açığı (mm, <= 0): aylık yağış eksi
    potansiyel buharlaşma birikir, sıfırın üstüne çıkmaz; iki yıl dönülür."""
    c = np.zeros(Pay.shape[1:]); en = np.zeros(Pay.shape[1:])
    for _ in range(2):
        for m in range(Pay.shape[0]):
            c = np.minimum(0.0, c + Pay[m] - PEay[m]); en = np.minimum(en, c)
    return en


# Yer düzeltmesi (9 Aralık; sahibi: "Bitki katmanındaki düz biyom sınırlarını da düzelt"). Dünyam'ın iklimi düz ovalarda
# pürüzsüz ve enleme bağlı; biyom eşikleri (örn. en soğuk ay -15 °C) orada cetvelle çizilmiş eş sıcaklık çizgisine
# oturuyordu. Gerçekte sınır yerel koşullarla girintili çıkıntılıdır. Biyom seçimine girdiği sıcaklığa gezegen çapında,
# mevcut veriden bir düzeltme eklenir (iklim değerlerinin kendisi ve öbür katmanlara giden _bitki_ince.npz değişmez):
#   bakı: ekvatora bakan yamaç ılık, kutba bakan serin (orta enlemde güney ve kuzey yamaç farkı ~1-3 °C, Geiger vd.
#         "The Climate Near the Ground"): YER_BAKI °C / eğim (m/m), en çok ±1,5 °C
#   yerel çukurluk: kışın soğuk hava vadi tabanına çöker (en soğuk aya, ~15 km çevreye göre): YER_CUKUR °C / 100 m, ±2 °C
#   zemin: kumlu buzul ve kumul çökelinde iğne yapraklı öne geçer (kuru, besinsiz), nehir alüvyonunda ve löste yaprak
#          döken (nemli, besinli): eşdeğer sıcaklık kayması YER_ZEMIN °C. Örtüsüz yerde ana kaya: bazca zengin kaya
#          (kireçtaşı, mermer, bazalt, andezit) yaprak dökene, asitli kristalin ve kumtaşı iğne yapraklıya (YER_KAYA).
#          Kuzey orman ile yaprak döken orman geçişinde bu zemin farkı bilinir (Avrupa'da kireçtaşında kayın ve meşe,
#          granit ve kumda çam ve ladin); düz ovada sınırı oynatan asıl etken budur, bakı ve çukurluk orada sıfırdır.
#   nehir vadisi: büyük nehirlerin (>= 100 m³/s, data/su.json) boyunda yaprak döken orman ve çayır dil dil kutba uzanır
#          (korunaklı, besinli alüvyon, uzun ısınma; Rus ovasında "vadi ormanları"): YER_NEHIR °C, ~YER_NEHIR_KM km'de söner
YER_BAKI = 25.0
YER_CUKUR = 0.8
YER_ZEMIN = {2: -1.0, 4: -0.8, 1: 0.8, 3: 0.6}  # kaya.json örtü türü: 2 kumul, 4 buzul çökeli, 1 alüvyon, 3 lös
YER_NEHIR, YER_NEHIR_KM = 1.0, 10.0
YER_KAYA = {"karbonat": 0.8, "mermer": 0.8, "bazalt": 0.6, "yarik": 0.5, "yay": 0.5, "yesiltas": 0.3,
            "kalkan": -0.6, "granit": -0.7, "kok": -0.4, "eskikiv": -0.6, "ortu": -0.4, "molas": -0.2}


def yer_duzeltmesi(zf, latf, dy_km, dx_km, tur, ana=None, d_nehir=None):
    """Biyom seçimi için sıcaklık düzeltmesi (°C): (yıl boyu, yalnız en soğuk ay). zf ince yükseklik (m)."""
    gy = np.gradient(zf, axis=0) / (dy_km * 1000.0)              # satır güneye doğru artar: +gy = güneye inen yüzey
    gx = np.gradient(zf, axis=1) / (dx_km[:, None] * 1000.0)
    gy = ndimage.gaussian_filter(gy, 1.0); gx = ndimage.gaussian_filter(gx, 1.0)
    ekv = np.where(latf[:, None] >= 0, 1.0, -1.0)                 # kuzey yarıkürede ekvator güneyde
    # ekvatora bakan yamaç: yükseklik ekvatora doğru azalır; satır indeksi güneye arttığından +gy güneye yükselir
    dT_baki = np.clip(-YER_BAKI * gy * ekv, -1.5, 1.5)
    cev = ndimage.gaussian_filter(zf, 4.0)                         # ~15 km
    dTc = np.clip(YER_CUKUR * (zf - cev) / 100.0, -2.0, 2.0)
    dT_zemin = np.zeros_like(zf)
    if ana is not None:                                             # örtüsüz yerde ana kaya (tur 0)
        for a_, v in YER_KAYA.items():
            dT_zemin[(ana == a_) & (tur == 0)] = v
    for t_, v in YER_ZEMIN.items():
        dT_zemin[tur == t_] = v
    dT_zemin = ndimage.gaussian_filter(dT_zemin, 1.5)
    dT_nehir = YER_NEHIR * np.exp(-d_nehir / YER_NEHIR_KM) if d_nehir is not None else 0.0
    return dT_baki + dT_zemin + dT_nehir, dTc


def nehir_uzakligi(kes, shape, dy_km, dx_km, q_esik=100.0):
    """data/su.json nehir kollarının (debisi q_esik m³/s üstü kesimler) ince ızgarada uzaklığı (km)."""
    from PIL import ImageDraw
    H, W = shape
    su = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
    im = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(im)
    pix = lambda x, y: ((x - kes[0]) / (kes[2] - kes[0]) * W, (kes[3] - y) / (kes[3] - kes[1]) * H)
    for kol in su["nehirler"]:
        p = kol["p"]; X = np.cumsum(p[0::2]) / 100.0; Yy = np.cumsum(p[1::2]) / 100.0
        Q = 10 ** (np.asarray(kol["q"], float) / 10.0)
        for a in range(len(X) - 1):
            if max(Q[a], Q[min(a + 1, len(Q) - 1)]) >= q_esik:
                dr.line([pix(X[a], Yy[a]), pix(X[a + 1], Yy[a + 1])], fill=1, width=1)
    return ndimage.distance_transform_edt(~np.array(im), sampling=(dy_km, float(np.mean(dx_km))))


def yangin_maske(k, alfa, acik, PE, kurak_ay, rolyef):
    """Yanan orman hücreleri (bool). Girdiler aynı ızgarada: acik su_acigi (mm), PE yıllık
    potansiyel buharlaşma (mm), kurak_ay bool (bir büyüme ayında P < PE/2), rolyef m."""
    if not YANGIN:
        return np.zeros(k.shape, bool)
    return (np.isin(k, YANGIN_ORMAN) & (alfa < YANGIN_ALFA) & (acik < -YANGIN_ACIK_ORAN * np.maximum(PE, 1))
            & kurak_ay & (rolyef < YANGIN_ROLYEF))


def yangin_hedef(Tc):
    """Yanan ormanın yerine gelen açık örtü: tropik savan, açık orman ya da bozkır."""
    return np.where(Tc >= 18, 3, np.where(Tc >= 5, 16, 11)).astype(np.uint8)


def yangin_rolyef(d):
    """~50 km pencerede yükseklik farkı (m), su modelinin kaba ızgarasında (eşik bu ölçekte seçildi)."""
    from scipy import ndimage
    z = np.maximum(d["z"], 0.0)
    hucre_km = abs(float(d["lat"][0] - d["lat"][1])) * 111.0
    n = max(3, int(round(YANGIN_PENCERE_KM / hucre_km)) | 1)
    return ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)


def yangin_otlagi(k, alfa, Tc, d):
    kuru_ay = ((d["Tay"] > 5) & (d["Pay"] < 0.5 * d["PEay"])).any(axis=0)
    return yangin_maske(k, alfa, su_acigi(d["Pay"], d["PEay"]), d["PEay"].sum(0), kuru_ay, yangin_rolyef(d))


def main():
    iklim = os.path.join(_Y.U("buzul"), "_iklim_bugun025.npz")
    import uret
    w = uret.dunya_yukle()
    d = akim.hesapla(iklim)
    Tc, Tw, gdd5, gdd0, alfa = degiskenler(d, w)
    from motor import koppen
    K = koppen.classify(d["Tay"], d["Pay"])
    k = siniflandir(Tc, Tw, gdd5, gdd0, alfa, d["buzul"], K)
    yo = yangin_otlagi(k, alfa, Tc, d)
    k[yo] = yangin_hedef(Tc)[yo]
    print("yangınla açık kalan orman: %d hücre" % int(yo.sum()))
    z, lat, lon = d["z"], d["lat"], d["lon"]
    su = np.load(os.path.join(_Y.U("su"), "_su.npz"))
    gol = np.isfinite(su["sev"])
    kara = (z >= 0) & ~gol
    k[~kara] = 0
    np.savez_compressed(os.path.join(BURASI, "_bitki.npz"), k=k, Tc=Tc.astype(np.float32), Tw=Tw.astype(np.float32),
                        gdd5=gdd5.astype(np.float32), gdd0=gdd0.astype(np.float32), alfa=alfa.astype(np.float32), lat=lat, lon=lon)
    # İnce ızgara (2 Aralık, 5. aşama; uretim/ortak/ince.py): aynı kurallar harita dokusunun ~0,033°
    # pikselinde, sıcaklık ince yükseklikle. Önceki çıktı kaba sınıfın 2 kat büyütmesiydi (~0,044°).
    sys.path.insert(0, os.path.join(_Y.U("ortak")))
    import ince
    G = ince.Izgara(lat, lon, kara)
    zf, kara_hi = G.arazi()
    I = ince.iklim(d, G, zf)
    golf = G.goller()   # uygulamanın çizdiği göl çokgenleri (10 Aralık; ince.Izgara.goller)
    karaf = (kara_hi >= 0.5) & ~golf
    _, ay_gun = akim.ay_gunleri(w)
    T = I["Tay"]
    Tcf, Twf = T.min(0), T.max(0)
    g5 = (np.maximum(T - 5, 0) * ay_gun).sum(0); g0 = (np.maximum(T, 0) * ay_gun).sum(0)
    Kf = koppen.classify(T, I["Pay"])
    # biyom seçimi yer düzeltmeli sıcaklıkla (yukarıda YER_*); kaydedilen iklim değerleri düzeltmesiz
    sys.path.insert(0, os.path.join(_Y.U("toprak")))
    import toprak as _tp
    anak_, _, tur_ = _tp.kaya_oku(G.kesit, G.shape, tur=True)
    latf_ = G.lat
    dyk = abs(float(latf_[0] - latf_[1])) * 111.2; dxk = dyk * np.cos(np.radians(latf_))
    d_nehir_ = nehir_uzakligi(G.kesit, G.shape, dyk, dxk)
    dT, dTc = yer_duzeltmesi(np.where(karaf, zf, 0.0), latf_, dyk, dxk, tur_, anak_, d_nehir_)
    Ty = T + dT[None]
    Ty_c = Ty.min(0) + dTc
    g5y = (np.maximum(Ty - 5, 0) * ay_gun).sum(0); g0y = (np.maximum(Ty, 0) * ay_gun).sum(0)
    kf0 = siniflandir(Tcf, Twf, g5, g0, I["alfa"], I["buzul"], Kf)      # düzeltmesiz (yangın karşılaştırması için)
    kf = siniflandir(Ty_c, Ty.max(0), g5y, g0y, I["alfa"], I["buzul"], Kf)
    print("yer düzeltmesi: yıl boyu %%5-95 %.2f..%.2f °C, en soğuk ay ek %.2f..%.2f °C" % (
        *np.percentile(dT[karaf], [5, 95]), *np.percentile(dTc[karaf], [5, 95])))
    # yangın: rölyef (~50 km penceresi) kaba ızgarada, büyütülür; nem oranı, su açığı ve kurak ay ince
    # ızgarada ince yağışla (8 Aralık); açık örtü ince Tc ile seçilir
    kuruf = ((T > 5) & (I["Pay"] < 0.5 * I["PEay"])).any(axis=0)
    yf = yangin_maske(kf, I["alfa"], su_acigi(I["Pay"], I["PEay"]), I["PEay"].sum(0), kuruf, G.ara(yangin_rolyef(d), doldur=False))
    # yer düzeltmesinin biyomunu değiştirdiği piksel, düzeltmesiz hâli yanmıyorsa yanmaz (nehrin ılıttığı tayga dilleri
    # yaprak döken ormana dönüp yangın kuralıyla otlak oluyordu); geri kalanda yangın kuralı değişmez
    yf0 = yangin_maske(kf0, I["alfa"], su_acigi(I["Pay"], I["PEay"]), I["PEay"].sum(0), kuruf, G.ara(yangin_rolyef(d), doldur=False))
    yf &= ~((kf != kf0) & ~yf0)
    kf[yf] = yangin_hedef(Tcf)[yf]
    ana_, ortu_ = _tp.kaya_oku(G.kesit, G.shape)
    kf[(ana_ == "ofiyolit") & ~ortu_ & np.isin(kf, SERPANTIN_ORMAN)] = 17
    kf[~karaf] = 0
    kf = ince.yumusak_argmax(kf)
    kf[~karaf] = 0
    wgt = G.wgt(karaf)
    pay = {int(c): float(wgt[kf == c].sum() / wgt.sum()) for c in BIYOM}
    wk = np.cos(np.radians(lat))[:, None] * kara
    pay_kaba = {int(c): float(wk[k == c].sum() / wk.sum()) for c in BIYOM}
    print("biyom                                     ince   (kaba)")
    for c, (ad, *_r) in BIYOM.items():
        print("%2d %-38s %%%5.1f  (%%%4.1f)" % (c, ad, 100 * pay[c], 100 * pay_kaba[c]))
    # Görüntü paletli PNG (indeks = biyom kodu, palet = biyom rengi): tarayıcı
    # renkleri doğrudan çözer. Kartın okuduğu değerler aynı ızgarada bitki_veri.png'de
    # (R = kod, G = alfa*200, B = Tc+100).
    im = Image.fromarray(ince.gol_kenari(kf, golf), "P")
    pal = [12, 24, 34] * 256
    for c, (_a, _n, _o, r) in BIYOM.items():
        pal[3 * c:3 * c + 3] = list(r)
    im.putpalette(pal)
    im.save(os.path.join(KOK, "data", "bitki.png"), optimize=True, transparency=0)
    # örtü yapısı (görünüm profili 4. adım, 9 Aralık; yapi.py, eşikler gerçek Dünya'da ayarlı yapi_ayar.json)
    import yapi as YP
    yf = YP.yapi_sinifla(kf, I["alfa"], g5)
    yf[~karaf] = 0
    pay_y = {int(c): float(wgt[yf == c].sum() / wgt.sum()) for c in YP.YAPI}
    print("örtü yapısı:", " ".join("%s %%%.1f" % (YP.YAPI_AD[c], 100 * v) for c, v in pay_y.items()))
    imy = Image.fromarray(ince.gol_kenari(yf, golf), "P")
    paly = [12, 24, 34] * 256
    for c, (_a, _n, _o, r) in YP.YAPI.items():
        paly[3 * c:3 * c + 3] = list(r)
    imy.putpalette(paly)
    imy.save(os.path.join(KOK, "data", "bitki_yapi.png"), optimize=True, transparency=0)
    # R = biyom kodu + 32 × yapı kodu (biyom <= 17, yapı <= 7: en çok 241)
    veri_rgb = np.stack([kf + 32 * yf, np.round(I["alfa"] * 50) * 4, np.clip(np.round(Tcf + 100), 0, 255)], -1).astype(np.uint8)
    Image.fromarray(veri_rgb, "RGB").save(os.path.join(KOK, "data", "bitki_veri.png"), optimize=True)
    veri = dict(ne="Dünyam doğal bitki örtüsü (bitki/bitki.py); yöntem BITKI.md",
                kesit=G.kesit, kodlar="bitki.png: paletli, indeks = biyom kodu (0 boş), ince ızgara (~0,033°, harita dokusuyla aynı); bitki_yapi.png: paletli, indeks = örtü yapısı kodu; bitki_veri.png: aynı ızgara, R = biyom kodu + 32 × yapı kodu, G = alfa*200, B = en soğuk ay + 100 °C",
                biyomlar={str(c): dict(ad=a, ne=n, ornek=o, renk=list(r), pay=round(pay[c], 4)) for c, (a, n, o, r) in BIYOM.items()},
                yapilar={str(c): dict(ad=a, ne=n, ornek=o, renk=list(r), pay=round(pay_y[c], 4)) for c, (a, n, o, r) in YP.YAPI.items()})
    with open(os.path.join(KOK, "data", "bitki.json"), "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, indent=1)
    # toprak, tarım ve hayvanlar ince girdileri buradan okur (16k yüksekliği bir kez yüklenir)
    np.savez_compressed(os.path.join(BURASI, "_bitki_ince.npz"), k=kf, Tc=Tcf, Tw=Twf, gdd5=g5.astype(np.float32),
                        alfa=I["alfa"], T=T.mean(0), P=I["Pay"].sum(0), kuru_ay=((I["Pay"] < 25) & (T > 5)).sum(0).astype(np.float32),
                        AET=I["AET"], buzul=I["buzul"], z=zf, kara_hi=kara_hi, gol=golf, kara=karaf,
                        lat=G.lat, lon=G.lon, kesit=np.array(G.kesit), F=G.F)
    print("bitki.png %dx%d %.0f KB, bitki_veri.png %.0f KB" % (kf.shape[1], kf.shape[0], os.path.getsize(os.path.join(KOK, "data", "bitki.png")) / 1024,
                                                           os.path.getsize(os.path.join(KOK, "data", "bitki_veri.png")) / 1024))


if __name__ == "__main__":
    main()
