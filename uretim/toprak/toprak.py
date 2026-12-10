"""Toprak türleri: iklim, bitki örtüsü, eğim, nehir ve volkan verisinden.

    python uretim/toprak/toprak.py          # ~30 s; data/toprak.png ve toprak.json yazar

Yöntem: WRB (Dünya Referans Temeli, FAO/IUSS 2015) referans grup adları,
**bölgesel (zonal) toprak** kavramıyla eşlenmiş — her iklim/bitki kuşağının
kendi karakteristik toprağı olduğu, 19. yy Rus toprak biliminden gelen ve
WRB'nin ilk düzeyinde hâlâ izi olan klasik fikir (Dokuchaev). Kaynak:
FAO toprak sınıflandırma bölümü, WRB özeti (aşağıda). Girdiler `uretim/bitki/`
(biyom kodu, nem oranı = AET/PE), `uretim/su/` (yıllık yağış, nehir debisi, kapalı
göl/havza), `uretim/tektonik/` (volkan kuşakları) — hepsi aynı kaynak ızgarada
(~0.088°, `uretim/bitki/_bitki.npz` ile aynı).

**Bölgesel taban (biyom → toprak):**
  tropik yağmur/mevsimsel orman     Ferralsol   — şiddetle yıkanmış, demir/
                                                   alüminyum oksitli, verimsiz
  savan / kuru orman, kuru ağaçlık  Lixisol     — savan, belirgin kurak
                                                   mevsim, kilin B ufkunda
                                                   birikmesi
  ılık yaprak dökmeyen orman        Acrisol     — nemli (sub)tropik orman,
                                                   asit, düşük baz doygunluğu
  ılıman yaprak döken orman         Luvisol     — ılıman orman, kil birikmeli,
                                                   yüksek baz doygunluğu
  serin karışık orman               Cambisol    — genç, az gelişmiş orman
                                                   toprağı
  tayga, soğuk yaprak döken orman   Podzol      — iğne yapraklı, asit,
                                                   kül-gri yıkanma ufku
  maki                              Luvisol     — Akdeniz "kırmızı toprağı"
                                                   ayrı WRB grubu değil,
                                                   çoğu Luvisol/Cambisol
  bozkır (P ≥ 400 mm)               Chernozem   — nemli step, derin siyah,
                                                   humusça zengin
  bozkır (P < 400 mm), kurak çalılık Kastanozem — kurak step, kestane rengi
  tundra                            Cryosol     — donmuş katman 100 cm içinde
  çöl (sıcak/soğuk)                 Calcisol    — kurak, kireç birikmeli

**Örtüler (bölgesel tabanın üstüne, sırayla — sonraki önceki geçersiz kılar):**
  dağlık (eğim eşiği üstü)          Leptosol    — sığ, taşlı, dağ toprağı
  volkan kuşağı (`data/tektonik.json`) Andosol   — taze volkanik külden,
                                                   hafif ama verimli
  kapalı havza (`su` kapalı göl/çukur) Solonchak — tuz birikimi, dışa akışsız
  alüvyon ovası (dağ önü, düz, alçak, nehir ağı yoğun) Fluvisol — önülke havzası
  taşkın ovası (büyük nehir, düz)   Fluvisol    — genç, tortul, her taşkında
                                                   yenilenir
  buz/kalıcı kar                    (toprak yok) — çıplak buz/kaya

Kaynaklar: FAO Toprak Sınıflandırma (fao.org/soils-portal); Kastanozem ve
Chernozem yağış eşiği (200-450 / 400-550 mm, Wikipedia "Kastanozem"); WRB
bölgesel dağılım (ScienceDirect, Distribution patterns of World Reference
Base soil groups). uretim/toprak/README.md'de ayrıntı ve denetim.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
sys.path.insert(0, os.path.join(_Y.U("su"))); _Y.ekle("iklim")
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "ortak")); from sade import ton as _ton  # noqa: E401,E402

# kod: (ad, açıklama, Dünya'da örnek, renk)
TOPRAK = {
    1: ("Ferralsol", "Şiddetle yıkanmış tropikal toprak; geriye demir ve alüminyum oksitleri kalır, besinlerin çoğu bitki örtüsündedir.",
        "Amazon, Kongo Havzası", (150, 92, 58)),
    2: ("Lixisol", "Savan toprağı; kurak mevsimi belirgindir, kil alt katmanda (B ufku) birikir. Verimi orta.",
        "Batı Afrika savanı, Hint Yarımadası", (176, 138, 78)),
    3: ("Acrisol", "Nemli tropikal ve astropikal orman toprağı; asitli ve yıkanmıştır, baz doygunluğu düşüktür.",
        "Güneydoğu Asya, Güney Çin", (140, 100, 66)),
    4: ("Luvisol", "Ilıman orman ya da Akdeniz toprağı; kil alt katmanda (B ufku) birikir, baz doygunluğu yüksektir.",
        "Orta Avrupa, Akdeniz kıyıları", (168, 122, 74)),
    5: ("Cambisol", "Genç, az gelişmiş orman toprağı; belirgin bir alt katman (B ufku) henüz oluşmamıştır.",
        "Kuzey Avrupa, dağ eteği ormanları", (150, 130, 92)),
    6: ("Podzol", "İğne yapraklı orman toprağı; asitlidir, kül grisi bir yıkanma katmanının altında demir birikir.",
        "Sibirya, Kanada tayga kuşağı", (172, 168, 150)),
    7: ("Chernozem", "Nemli bozkır toprağı; derin, siyah ve humusça çok zengindir. Dünyanın en verimli topraklarındandır.",
        "Ukrayna, Kuzey Amerika prerileri", (58, 46, 38)),
    8: ("Kastanozem", "Kurak bozkır toprağı; kestane rengindedir, Chernozem'den az humus içerir ve kireç katmanı daha sığdır.",
        "Kazakistan bozkırı, Moğolistan", (120, 84, 54)),
    9: ("Cryosol", "Donmuş toprak; ilk 100 cm içinde kalıcı don (permafrost) bulunur, yazın yalnız üst katman çözülür.",
        "Sibirya ve Kanada tundrası", (140, 156, 158)),
    10: ("Calcisol", "Kurak bölge toprağı; buharlaşma kireci yüzeye yakın biriktirir, organik madde çok azdır.",
         "Sahra, Orta Asya çölleri", (206, 186, 140)),
    11: ("Leptosol", "Sığ, taşlı dağ toprağı; ana kaya ilk 25 cm içindedir, aşınma toprağı sürekli yeniler.",
         "Alp ve Himalaya yamaçları, her yüksek dağ", (144, 132, 118)),
    12: ("Andosol", "Taze volkanik külden oluşur; hafif ve süngerimsidir, suyu iyi tutar, genelde verimlidir.",
         "Java, Etiyopya ve Meksika yaylaları", (98, 90, 70)),
    13: ("Solonchak", "Tuzlu toprak; dışa akışı olmayan havzalarda buharlaşma tuzu yüzeye taşır.",
         "Hazar çevresi, Büyük Tuz Gölü Havzası", (196, 192, 176)),
    14: ("Fluvisol", "Taşkın ovası toprağı; genç ve katmanlıdır, her taşkında yenilenir. Nehir tarımının temelidir.",
         "Nil, Ganj, Mekong deltaları", (108, 88, 62)),
    15: ("Buz ve çıplak kaya", "Toprak oluşmamış; kalıcı buz ya da aşınmamış kaya.",
         "Antarktika, yüksek buzullar", (232, 236, 240)),
    # 8 Aralık: ana kayadan gelen üç tür (aşağıda "ana kaya kuralları")
    16: ("Vertisol", "Bazalttan ayrışan şişen kilden kara toprak; yağışta şişer, kurakta derin çatlaklarla yarılır. Verimli ama işlemesi zor.",
         "Dekkan Yaylası (kara pamuk toprağı), Sudan Cezire Ovası, Etiyopya yaylası", (92, 78, 96)),
    17: ("Arenosol", "Kum toprağı; çöl kumu ya da kumlu çökel üstünde, katmanlanmamış ve gevşek. Su ve besin tutmaz.",
         "Sahra ergleri, Kalahari kumları, Arap Yarımadası", (236, 222, 168)),
    18: ("Leptosol (rendzik)", "Kireçtaşı ya da mermer üstünde sığ, taşlı, kireçli toprak; ince kara humus doğrudan kayanın üstünde durur.",
         "Toroslar, Dinar Alpleri, Jura Dağları", (176, 172, 150)),
    # 9 Aralık: gerçek Dünya'da ayarlı taban (toprak_ayar.py) SoilGrids'in üç yaygın türünü de getirdi
    19: ("Regosol", "Gelişmemiş, gevşek malzemeli genç toprak; kurak ya da eğimli yerde ufuk oluşamamıştır.",
         "İran ve Anadolu yaylaları, Sahra kenarı, Sibirya'nın dağ eteği", (190, 170, 130)),
    20: ("Histosol", "Turba toprağı; soğuk ve sulak düzlükte bitki artığı çürümeden birikir, organik madde çok.",
         "Batı Sibirya bataklıkları, Hudson Körfezi ovası, İrlanda turbalıkları", (74, 84, 52)),
    21: ("Gleysol", "Yer altı suyu yüksek ya da yüzeyde su biriken toprak; havasız, gri ve pas lekeli.",
         "Batı Sibirya ovası, Amazon taşkın düzlükleri, Bengal", (110, 130, 140)),
}
TOPRAK = {k: v[:-1] + (_ton(v[-1]),) for k, v in TOPRAK.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 10 Aralık, KATMAN_TASARIMI 4. aşama (sahibi görselle: "2: WRB, %30 sakin"): WRB 2022 Ek 6'nın toprak grubu renkleri
# (JRC toprak atlaslarını izler), doygunluk %30 az. 15 buz ve çıplak kaya WRB'de yok (beyaz); 18 rendzik Leptosol, Leptosol
# grisinin mavimsi tonu (VARSAYIM)
TOPRAK_RENK = {1: (255, 135, 33), 2: (255, 190, 190), 3: (247, 152, 4), 4: (250, 132, 132), 5: (254, 190, 0), 6: (12, 217, 0), 7: (145, 77, 53), 8: (202, 147, 127), 9: (75, 61, 172), 10: (254, 244, 0), 11: (209, 209, 209), 12: (254, 0, 0), 13: (254, 0, 250), 14: (0, 254, 253), 15: (236, 240, 244), 16: (197, 0, 255), 17: (245, 212, 161), 18: (186, 196, 214), 19: (254, 227, 164), 20: (112, 107, 102), 21: (128, 131, 217)}
TOPRAK = {k: v[:-1] + (_ton(TOPRAK_RENK[k], 0.55, 0.0),) for k, v in TOPRAK.items()}   # 10 Aralık, sahibi: "Rengi biraz daha soluk olsa daha iyi olur" (%30 → %45 az doygun)

EGIM_ESIK = 220.0    # m/hücre (~9.5 km, 2 hücrelik Gauss yumuşatmalı): bu üstü Leptosol (dağlık). Kalibrasyon 27 Eylül:
                      # karanın 85. yüzdelik dilimi (kara medyanı ~950 m, Dünya'dan bilerek
                      # yüksek — CLAUDE.md §6); 55'te Leptosol %35'e çıkıyordu (7.2'deki gibi
                      # çözünürlüğe duyarlı, bu koşuda ~9.5 km adımda kalibre edildi)
NEHIR_Q = 50.0        # uretim/su/disa.py ile aynı: bu debinin üstü "büyük nehir"
TASKIN_EGIM = 25.0    # m/hücre altı düz sayılır
TASKIN_UZAK_HUCRE = 2  # nehirden bu kadar hücre içi taşkın ovası
VOLKAN_KM = 5.0        # yarık volkanizması buffer'ı (km, uretim/tektonik/uygulama.py'deki CEPHE_KM'den küçük: nokta veri)
HAVZA_UZAK_HUCRE = 6
# Ana kaya kuralları (8 Aralık, sahibi: "hepsini yap"; kaya haritası uretim/kaya/kaya_taslak.py). Toprak iklim kadar ana
# kayadan da gelir (Jenny 1941, beş etken: iklim, canlılar, topoğrafya, ana materyal, zaman). Yalnız gevşek örtünün
# altında kalmayan, açıktaki ana kayaya uygulanır:
#   kireçtaşı, mermer + eğimli (eğim >= RENDZ_EGIM) ya da dağlık  -> Leptosol (rendzik); çölde Calcisol kalır
#   ofiyolit (serpantinit)                                       -> Leptosol (sığ, cılız; magnezyum çok, kalsiyum az)
#   bazalt, yarık bazaltı + düz + mevsimsel nem (VERT_ALFA)      -> Vertisol (Dekkan, Etiyopya; WRB: şişen kil, kurak mevsim)
#   tuz + kurak (alfa < 0,5)                                     -> Solonchak
#   gevşek örtü + çöl biyomu                                     -> Arenosol (kum)
RENDZ_EGIM = 0.35 * 220.0   # m/hücre; dağlık eşiğinin üçte biri: tepelik kireçtaşı
VERT_EGIM = 0.5 * 220.0
VERT_ALFA = (0.2, 0.8)      # nem oranı: yarı kurak-yarı nemli (kurak mevsimli; Sudan Cezire ~0,2); sürekli nemli ya da çöl değil
# alüvyon ovası (önülke havzası): yüksek dağın önündeki düz, alçak, nehir ağı yoğun
# ova, dağdan inen nehirlerin tortusuyla dolar (İndus-Ganj, Po, Mezopotamya).
# Sahibi 1 Ekim: "duvarın güneyinin çok verimli olmasını istiyordum". Eşikler bu
# ızgarada ölçülerek seçildi: karanın %12.7'si, Duvar'ın güney şeridinin %36'sı.
ALUVYON_Z = 700.0        # m altı
ALUVYON_EGIM = 60.0      # m/hücre altı (yumuşatılmış eğim)
ALUVYON_NEHIR_Q = 20.0   # m³/s: yoğunluğa sayılan dere
ALUVYON_YOGUNLUK = 0.06  # 4 hücrelik Gauss içinde nehir hücresi payı
ALUVYON_DAG_HUCRE = 50   # 2000 m üstü araziye en çok ~490 km   # kapalı gölden bu kadar hücre içi (~55 km) tuzlu toprak etkisi


def kaya_oku(kesit, shape, tur=False):
    """Kaya haritasını (uretim/kaya/kaya_taslak.py, data/kaya_veri.png: R = ana kaya + 1, B > 127 gevşek örtülü, 200 + tür) başka bir
    ince ızgaraya (kesit [batı, güney, doğu, kuzey], shape) en yakın pikselle taşır. Döndürür: ana kaya kodu dizisi
    (kaya.json'un "kod"u, örn. "karbonat"; denizde ""), örtülü (bool). Kaya ızgarası harita dokusunun ızgarasıdır,
    toprak ve bitkininkiyle aynı piksel boyunda; yalnız kutu farklı."""
    yol = os.path.join(KOK, "data", "kaya.json")
    if not os.path.exists(yol):
        return np.full(shape, "", object), np.zeros(shape, bool)
    K = json.load(open(yol, encoding="utf-8"))
    kod = np.array([""] + [K["gruplar"][str(i)].get("kod", "") for i in range(1, len(K["gruplar"]) + 1)], object)
    v = np.array(Image.open(os.path.join(KOK, "data", "kaya_veri.png")))
    lo0, la0, lo1, la1 = K["kesit"]; Hk, Wk = v.shape[:2]
    H, W = shape
    lat = kesit[3] - (np.arange(H) + 0.5) * (kesit[3] - kesit[1]) / H
    lon = kesit[0] + (np.arange(W) + 0.5) * (kesit[2] - kesit[0]) / W
    ii = np.floor((la1 - lat) / (la1 - la0) * Hk).astype(int); jj = np.floor((lon - lo0) / (lo1 - lo0) * Wk).astype(int)
    ic = (ii >= 0) & (ii < Hk); jc = (jj >= 0) & (jj < Wk)
    R = np.zeros(shape, np.int32); B = np.zeros(shape, bool); TR = np.zeros(shape, np.int32)
    sub = v[np.clip(ii, 0, Hk - 1)][:, np.clip(jj, 0, Wk - 1)]
    m = ic[:, None] & jc[None, :]
    R[m] = sub[..., 0][m]; B[m] = sub[..., 2][m] > 127          # 9 Aralık: B = 200 + örtü türü
    if tur:                                                       # örtü türü (kaya.json ortu_turleri, 1-7; 0 örtüsüz)
        TR[m] = np.where(sub[..., 2][m] > 200, sub[..., 2][m].astype(np.int32) - 200, 0)
        return kod[R], B, TR
    return kod[R], B


def _egim(z):
    # ham gradyan tuz-biber gürültülü (§7.2 tuzağı: ince ızgara pürüzlü);
    # uretim/tektonik/app.js'teki kabartma yumuşatmasıyla aynı yarıçap (2 hücre)
    gy, gx = np.gradient(np.maximum(z, 0))
    return ndimage.gaussian_filter(np.hypot(gx, gy), 2)


def _poligon_icinde(pts, poly):
    """Ray-casting (tek geçiş, vektörleştirilmiş): pts (N,2), poly [(x,y)..].
    matplotlib yok (CLAUDE.md: numpy/scipy/pillow dışında bağımlılık yasak)."""
    x, y = pts[:, 0], pts[:, 1]
    icinde = np.zeros(len(pts), bool)
    poly = np.asarray(poly)
    x1, y1 = poly[:, 0], poly[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    for a1, b1, a2, b2 in zip(x1, y1, x2, y2):
        kesen = ((b1 > y) != (b2 > y))
        if not kesen.any():
            continue
        xk = a1 + (y[kesen] - b1) * (a2 - a1) / (b2 - b1 + 1e-30)
        icinde[kesen] ^= x[kesen] < xk
    return icinde


def _volkan_maske(lat, lon, shape, T=None):
    """uretim/tektonik/uygulama.py'nin data/tektonik.json'una yazdığı yay kuşağı
    çokgenlerini (on+arka, fark kodlu) ızgaraya rasterize eder. T verilirse o sözlük
    (uretim/kaya/kaya_taslak.py yarıksız okur)."""
    yol = os.path.join(KOK, "data", "tektonik.json")
    if T is None:
        if not os.path.exists(yol):
            return np.zeros(shape, bool)
        T = json.load(open(yol, encoding="utf-8"))
    ny, nx = shape
    maske = np.zeros(shape, bool)
    ii, jj = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")

    def coz(kod):
        n = len(kod) // 2; x = 0; y = 0; out = []
        for i in range(n):
            x += kod[2 * i]; y += kod[2 * i + 1]; out.append((x / 100, y / 100))
        return out

    for k in T.get("kusaklar", []):
        on = coz(k["on"]); arka = coz(k["arka"])
        poly = on + arka[::-1]
        lo = [p[0] for p in poly]; la = [p[1] for p in poly]
        lo0, lo1, la0, la1 = min(lo) - 0.1, max(lo) + 0.1, min(la) - 0.1, max(la) + 0.1
        j0 = max(0, int(np.searchsorted(lon, lo0)) - 1); j1 = min(nx, int(np.searchsorted(lon, lo1)) + 1)
        i0 = max(0, int(np.searchsorted(-lat, -la1)) - 1); i1 = min(ny, int(np.searchsorted(-lat, -la0)) + 1)
        if j1 <= j0 or i1 <= i0:
            continue
        sub_i, sub_j = ii[i0:i1, j0:j1], jj[i0:i1, j0:j1]
        pts = np.column_stack([lon[sub_j.ravel()], lat[sub_i.ravel()]])
        icinde = _poligon_icinde(pts, poly).reshape(sub_i.shape)
        maske[i0:i1, j0:j1] |= icinde
    # yarıklar: nokta/çizgi veri, küçük tampon (uzaklık dönüşümüyle)
    for r in T.get("yariklar", []):
        n = len(r["p"]) // 2; x = 0; y = 0
        for i in range(n):
            x += r["p"][2 * i]; y += r["p"][2 * i + 1]
            j = int(np.argmin(np.abs(lon - x / 100))); ii2 = int(np.argmin(np.abs(lat - y / 100)))
            r_hucre = max(1, int(VOLKAN_KM / (111.2 * abs(lat[1] - lat[0]))))
            i0, i1 = max(0, ii2 - r_hucre), min(ny, ii2 + r_hucre + 1)
            j0, j1 = max(0, j - r_hucre), min(nx, j + r_hucre + 1)
            maske[i0:i1, j0:j1] = True
    return maske


def siniflandir(kb, alfa, P, z, q, kapali, lat, lon):
    ny, nx = kb.shape
    # 1) bölgesel taban: biyom kodundan (bitki.BIYOM 1-16)
    BOLGESEL = {1: 1, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 6, 9: 4, 10: 8, 12: 9, 13: 10, 14: 10, 15: 9, 16: 2, 17: 11}
    k = np.full(kb.shape, 10, np.uint8)   # varsayılan çöl (kb==0 deniz/göl sonra elenir)
    for bkod, tkod in BOLGESEL.items():
        k[kb == bkod] = tkod
    # bozkır (11): nemli step Chernozem, kurak step Kastanozem (Wikipedia
    # "Kastanozem": 200-450 mm; "Chernozem": 400-550 mm; eşik 400 mm)
    step = kb == 11
    k[step & (P >= 400)] = 7
    k[step & (P < 400)] = 8
    # sıcak kurak çalılık (10, yalnız Köppen BSh/BWh): Kastanozem serin bozkırın toprağıdır,
    # sıcak yarı kurakta değil (2 Aralık: Kastanozem'in %36'sı BSh/BWh'deydi). WRB: sıcak
    # kurak-yarı kurakta 500 mm altı Calcisol (kireç birikimi), üstü Lixisol (Sahel, Doğu
    # Afrika dikenli savanı)
    sicak_kurak = kb == 10
    k[sicak_kurak & (P < 500)] = 10
    k[sicak_kurak & (P >= 500)] = 2
    # 2) örtüler: sırayla, sonraki önceki geçersiz kılar
    egim = _egim(z)
    k[egim >= EGIM_ESIK] = 11                                    # dağlık
    yog = ndimage.gaussian_filter(((q >= ALUVYON_NEHIR_Q) & (z >= 0)).astype(np.float32), 4)
    dag = ndimage.distance_transform_edt(~(z >= 2000))
    aluvyon = (z >= 0) & (z < ALUVYON_Z) & (egim < ALUVYON_EGIM) & (yog >= ALUVYON_YOGUNLUK) & (dag <= ALUVYON_DAG_HUCRE)
    k[aluvyon] = 14                                              # alüvyon ovası (önülke)
    k[_volkan_maske(lat, lon, kb.shape)] = 12                    # volkan kuşağı
    havza = ndimage.distance_transform_edt(~kapali) <= HAVZA_UZAK_HUCRE
    k[havza & (alfa < 0.5)] = 13                                 # kapalı/kurak havza
    nehir = (q >= NEHIR_Q) & ~kapali
    taskin = (ndimage.distance_transform_edt(~nehir) <= TASKIN_UZAK_HUCRE) & (egim < TASKIN_EGIM)
    k[taskin] = 14                                               # taşkın ovası
    return k


# Bölgesel taban (9 Aralık; sahibi: "Bu eksikleri, tam olmayanları, uyumluluk sorunları üzerine çalışalım"): eski sabit
# biyom eşlemesi gerçek Dünya'da SoilGrids'le %21 uyuşuyordu; toprak_ayar.py'nin tablosu (biyom, nem oranı, en soğuk ay,
# rölyef, gevşek örtü) %49, bölge dışı sınamada %30. Azonal türler (Fluvisol, Andosol, Vertisol, Solonchak, rendzik
# Leptosol) yine aşağıdaki kurallarla üste konur.
AYARLI_TABAN = os.environ.get("TOPRAK_ESKI_TABAN") is None
# Önülke alüvyon ovası (1 Ekim, sahibinin "Duvar'ın güneyi verimli olsun" isteği). 9 Aralık'ta kapatıldı (sahibi, görselle
# A/B seçiminde "B: kuralı kaldır"): Duvar yeni hikâyede yok; kuralla Fluvisol %9,6, kuralsız %4,0 (gerçek Dünya %1,6).
ONULKE_FLUVISOL = os.environ.get("TOPRAK_ONULKE", "0") == "1"


def ayarli_taban(I, ortu):
    import toprak_ayar as TA
    A, T = TA.tablo_yukle()
    kara = I["kara"] & (I["k"] > 0)
    km_y = abs(float(I["lat"][0] - I["lat"][1])) * 111.2
    rol = TA.rolyef_km(I["z"], km_y, kara)
    K = TA.kodla(I["k"][kara], I["alfa"][kara], I["Tc"][kara], rol[kara], ortu[kara])
    P = TA.olasilik_hizli(K, T, len(A["siniflar"]))
    s = TA.sec(P, np.array(A["agirlik"]))
    k = np.full(I["k"].shape, 10, np.uint8)
    k[kara] = np.array(A["siniflar"], np.uint8)[s]
    return k


def ince_siniflandir(G, I, nehir, z, q, kapali, alfa, lat, lon, kaya=None):
    """Aynı kurallar ince ızgarada (uretim/ortak/ince.py): bölgesel taban ince biyom ve ince yağıştan;
    eğim, alüvyon yoğunluğu, kapalı havza ve volkan maskeleri kaba ızgarada sahibin onayladığı
    eşiklerle hesaplanıp yumuşak ara değerle büyütülür (eşikler çözünürlüğe duyarlı, §7.2);
    taşkın ovası su.json'un ince nehir çizgilerinden (uzaklık F ile çarpılır)."""
    kb, P, zf = I["k"], I["P"], I["z"]
    if kaya is not None and AYARLI_TABAN:
        k = ayarli_taban(I, kaya[1])
    else:
        BOLGESEL = {1: 1, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 6, 9: 4, 10: 8, 12: 9, 13: 10, 14: 10, 15: 9, 16: 2, 17: 11}
        k = np.full(kb.shape, 10, np.uint8)
        for bkod, tkod in BOLGESEL.items():
            k[kb == bkod] = tkod
        step = kb == 11
        k[step & (P >= 400)] = 7
        k[step & (P < 400)] = 8
        sicak_kurak = kb == 10                      # kaba siniflandir ile aynı (K-5, 2 Aralık)
        k[sicak_kurak & (P < 500)] = 10
        k[sicak_kurak & (P >= 500)] = 2
    egim = _egim(z)
    egimf = G.ara(egim, doldur=False)
    zonal = k.copy()
    if kaya is not None:
        ana, ortu, ot = kaya
        acik = ana != ""
        acik &= ~ortu
        bazik = acik & np.isin(ana, ["bazalt", "yarik"])
        k[bazik & (egimf < VERT_EGIM) & (I["alfa"] >= VERT_ALFA[0]) & (I["alfa"] <= VERT_ALFA[1]) & np.isin(zonal, (2, 4, 5, 7, 8, 19))] = 16
        k[acik & (ana == "tuz") & (I["alfa"] < 0.5)] = 13
        if AYARLI_TABAN:                            # yüzey çökel türüyle bağ (kaya.json ortu_turleri)
            k[ot == 2] = 17                         # kumul kumu -> Arenosol
            k[(ot == 6) & (I["alfa"] < 0.5)] = 13   # kurakta göl ve tuzla çökeli -> Solonchak
        else:
            k[ortu & np.isin(kb, (13, 14)) & (zonal == 10)] = 17
    if not AYARLI_TABAN:                            # ayarlı tabanda dağ toprağı rölyeften gelir (Leptosol, Regosol)
        k[egimf >= EGIM_ESIK] = 11
    if kaya is not None:
        karb = acik & np.isin(ana, ["karbonat", "mermer"]) & (zonal != 10)
        k[karb & ((egimf >= RENDZ_EGIM) | (k == 11))] = 18
        k[acik & (ana == "ofiyolit")] = 11
    yog = ndimage.gaussian_filter(((q >= ALUVYON_NEHIR_Q) & (z >= 0)).astype(np.float32), 4)
    dag = ndimage.distance_transform_edt(~(z >= 2000))
    aluvyon = G.maske((yog >= ALUVYON_YOGUNLUK) & (dag <= ALUVYON_DAG_HUCRE)) & (zf >= 0) & (zf < ALUVYON_Z) & (egimf < ALUVYON_EGIM)
    if ONULKE_FLUVISOL:
        k[aluvyon] = 14
    k[G.maske(_volkan_maske(lat, lon, z.shape))] = 12
    havza = G.maske(ndimage.distance_transform_edt(~kapali) <= HAVZA_UZAK_HUCRE)
    k[havza & (I["alfa"] < 0.5)] = 13
    nf = (nehir > 0) & ~G.maske(kapali)
    taskin = (ndimage.distance_transform_edt(~nf) <= TASKIN_UZAK_HUCRE * G.F) & (egimf < TASKIN_EGIM)
    if AYARLI_TABAN and kaya is not None:
        # 9 Aralık: taşkın ovası kaya haritasının alüvyonuyla aynı yer (yüzey çökel türü 1, nehir koridoru ve delta;
        # koridor eni debiden). Eski kural büyük nehrin ~20 km çevresinin tamamını Fluvisol yapıyordu (%13; Dünya %1,6).
        taskin = (ot == 1) & (ndimage.distance_transform_edt(~nf) <= TASKIN_UZAK_HUCRE * G.F)
    k[taskin] = 14
    return k


def main():
    b = np.load(os.path.join(_Y.U("bitki"), "_bitki.npz"))
    a = np.load(os.path.join(_Y.U("su"), "_akim.npz"))
    su = np.load(os.path.join(_Y.U("su"), "_su.npz"))
    kb, alfa, lat, lon = b["k"], b["alfa"], b["lat"], b["lon"]
    z, P, q, kapali = a["z"], a["P"], su["q"], su["kapali"]
    import pickle
    disa = pickle.load(open(os.path.join(_Y.U("su"), "_disa.pkl"), "rb"))
    kara = (z >= 0) & ~disa["gm"]
    k = siniflandir(kb, alfa, P, z, q, kapali, lat, lon)
    k[a["buzul"]] = 15
    k[~kara] = 0
    np.savez_compressed(os.path.join(BURASI, "_toprak.npz"), k=k, lat=lat, lon=lon)
    # İnce ızgara (2 Aralık, 5. aşama; uretim/ortak/ince.py)
    sys.path.insert(0, os.path.join(_Y.U("ortak")))
    import ince
    G = ince.Izgara(lat, lon, kara)
    I = ince.ince_oku()
    assert I["k"].shape == G.shape, "bitki/_bitki_ince.npz eski: önce bitki/bitki.py"
    karaf = I["kara"]   # göller bitki_ince'de çıkarıldı (uygulamanın göl çokgenleri, ince.Izgara.goller; 10 Aralık)
    kf = ince_siniflandir(G, I, ince.nehirler(G, (NEHIR_Q,)), z, q, kapali, alfa, lat, lon, kaya_oku(G.kesit, G.shape, tur=True))
    kf[I["buzul"]] = 15
    kf[~karaf] = 0
    kf = ince.yumusak_argmax(kf)
    kf[~karaf] = 0
    np.savez_compressed(os.path.join(BURASI, "_toprak_ince.npz"), k=kf)   # uretim/tarim/tarim.py okur
    wgt = G.wgt(karaf)
    pay = {int(c): float(wgt[kf == c].sum() / wgt.sum()) for c in TOPRAK}
    wk = np.cos(np.radians(lat))[:, None] * kara
    print("toprak          ince   (kaba)")
    for c, (ad, *_r) in TOPRAK.items():
        print("%2d %-14s %%%5.1f  (%%%4.1f)" % (c, ad, 100 * pay[c], 100 * float(wk[k == c].sum() / wk.sum())))
    im = Image.fromarray(ince.gol_kenari(kf), "P")
    pal = [12, 24, 34] * 256
    for c, (_a, _n, _o, r) in TOPRAK.items():
        pal[3 * c:3 * c + 3] = list(r)
    im.putpalette(pal)
    im.save(os.path.join(KOK, "data", "toprak.png"), optimize=True, transparency=0)
    veri = dict(ne="Dünyam toprak türleri (toprak/toprak.py); yöntem TOPRAK.md",
                kesit=G.kesit,
                topraklar={str(c): dict(ad=a_, ne=n, ornek=o, renk=list(r), pay=round(pay[c], 4)) for c, (a_, n, o, r) in TOPRAK.items()})
    with open(os.path.join(KOK, "data", "toprak.json"), "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, indent=1)
    veri_rgb = np.stack([kf, np.zeros_like(kf), np.zeros_like(kf)], -1).astype(np.uint8)
    Image.fromarray(veri_rgb, "RGB").save(os.path.join(KOK, "data", "toprak_veri.png"), optimize=True)
    print("toprak.png %dx%d %.0f KB" % (kf.shape[1], kf.shape[0], os.path.getsize(os.path.join(KOK, "data", "toprak.png")) / 1024))


if __name__ == "__main__":
    main()
