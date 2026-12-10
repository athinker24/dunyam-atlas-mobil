"""Görünüm: doğal renk portresi (9 Aralık; belge/arastirma/KATMAN_TASARIMI.md §3.3, sahibinin kapsam kararı "İçerik de").

Görünüm katmanı 70 türlü bir sınıf haritası yerine Hal Shelton'un ve Natural Earth II'nin doğal renk geleneğinde bir
portredir: her pikselin rengi ağaç, ot, çalı ve çıplak zemin paylarının karışımıdır (Patterson ve Kelso 2004'ün MODIS VCF
yolu). Paylar örtü yapısından (uretim/bitki/yapi.py), ağaç rengi biyomdan, ot rengi kuraklık ve yaz sıcaklığından, çıplak
zeminin rengi yüzey çökeli ve ana kayadan; üstüne buz ve sulak alan. Paylar ve renk alanları yumuşatılır: doğada
keskin olmayan geçiş haritada da yumuşak (Shelton). Türler (gorunum.py) kartta kalır.

Sahibi (9 Aralık), görselle sunulan üç biçimden önce "2: yumuşak karışım" (paylar σ 1,5, renk alanları σ 3 piksel); sonra
"Bulanık gibi gözüküyor. Ayrıca ayırt edilebilirlik çok düşük" ve ikinci turda "2: keskin, ayırt edilir": paylar σ 0,6,
renk alanları σ 1 piksel, AYIRT paleti. Üçüncü tur (yakın ölçek: "Çok bulanık"): görselle "Yumuşatma yok"; paylar ve
renk alanları yumuşatılmaz, sınırları uygulamanın keskin sınır çizimi (katSec) çizer.
gorunum.py en sonda çağırır: data/gorunum.png bu portredir (paletli, 255 renge nicelenmiş, indeks 0 boş); türler
gorunum_veri.png ve gorunum.json'da kalır; gorunum.json "dogal" alanı doğal lejanttır (ana renkler ve payları).
Deneme: python uretim/gorunum/dogal.py [cikti.png] [sigma]
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "ortak")); import yollar as _Y  # noqa: E402
_Y.ekle("ortak", "toprak", "su", "iklim")
KOK = _Y.KOK

# ağaç rengi, biyoma göre (Shelton ve Tóth geleneği: yağmur ormanı en koyu ve mavimsi, kuru orman zeytin)
AGAC = {1: (30, 74, 40), 2: (46, 88, 42), 3: (92, 100, 52), 4: (48, 86, 48), 5: (64, 100, 50), 6: (48, 82, 52),
        7: (40, 68, 52), 8: (60, 82, 54), 9: (88, 98, 58), 10: (112, 106, 68), 11: (100, 104, 60), 12: (80, 88, 66),
        13: (112, 106, 68), 14: (104, 100, 70), 15: (80, 88, 66), 16: (98, 100, 54), 17: (82, 92, 62)}
OT_NEMLI, OT_KURU, OT_SOGUK = (146, 156, 80), (192, 174, 112), (142, 146, 120)
CALI_NEMLI, CALI_KURU = (112, 112, 72), (156, 140, 98)
ZEMIN = dict(col=(224, 202, 160), kumul=(234, 210, 152), tuzla=(238, 236, 226), los=(212, 190, 148),
             koyu=(112, 100, 94), kristal=(198, 180, 162), kirmizi=(206, 168, 128), soguk=(156, 152, 148))
BUZ, SULAK = (244, 247, 250), (86, 118, 98)
LEJANT = [("Yağmur ormanı", AGAC[1]), ("Ilıman orman", AGAC[5]), ("Kuzey ormanı", AGAC[7]), ("Otlak", OT_NEMLI),
          ("Kuru otlak ve bozkır", OT_KURU), ("Çalılık", CALI_KURU), ("Tundra ve dağ çayırı", OT_SOGUK), ("Çöl ve çıplak zemin", ZEMIN["col"]),
          ("Buz ve kar", BUZ), ("Sulak alan", SULAK), ("Savan ve kuru ağaçlık", AGAC[3])]
# ayırt edilir palet (9 Aralık; sahibi ilk portre için: "Bulanık gibi gözüküyor. Ayrıca ayırt edilebilirlik çok düşük"):
# aynı doğal renk aileleri, ama orman türleri ayrı tonlarda (yağmur ormanı mavimsi, ılıman taze yeşil, kuzey koyu deniz
# yeşili), ot parlak sarı yeşil, bozkır saman, çöl kumu sarı, kaya kızıl ve gri
AYIRT = dict(
    AGAC={1: (14, 88, 60), 2: (40, 110, 48), 3: (120, 128, 48), 4: (30, 100, 70), 5: (70, 130, 40), 6: (50, 105, 70),
          7: (28, 72, 64), 8: (80, 100, 60), 9: (110, 120, 50), 10: (150, 130, 60), 11: (120, 128, 60), 12: (100, 108, 90),
          13: (150, 130, 60), 14: (140, 125, 80), 15: (100, 108, 90), 16: (125, 125, 45), 17: (95, 110, 70)},
    OT=((160, 190, 70), (215, 185, 100), (150, 150, 140)), CALI=((120, 130, 60), (176, 140, 90)),
    ZEMIN=dict(col=(236, 210, 150), kumul=(245, 215, 130), tuzla=(245, 245, 240), los=(220, 190, 135), koyu=(95, 80, 78),
               kristal=(200, 180, 165), kirmizi=(205, 140, 95), soguk=(165, 160, 158)),
    BUZ=(244, 247, 250), SULAK=(60, 130, 120), KAYA=(150, 140, 135))
DOGAL = dict(AGAC=AGAC, OT=(OT_NEMLI, OT_KURU, OT_SOGUK), CALI=(CALI_NEMLI, CALI_KURU), ZEMIN=ZEMIN, BUZ=BUZ, SULAK=SULAK,
             KAYA=(150, 145, 140))
# örtü yapısı (1 kapalı orman … 7 çıplak) → ağaç, ot, çalı, çıplak payı
PAY = {1: (0.9, 0.1, 0.0, 0.0), 2: (0.45, 0.45, 0.0, 0.1), 3: (0.1, 0.25, 0.45, 0.2), 4: (0.03, 0.9, 0.0, 0.07),
       5: (0.0, 0.65, 0.0, 0.35), 6: (0.0, 0.2, 0.2, 0.6), 7: (0.0, 0.0, 0.0, 1.0)}


def portre(sigma=1.5, renk_sigma=3.0, palet="dogal", kayalik=False):
    Pl = AYIRT if palet == "ayirt" else DOGAL
    AGAC, (OT_NEMLI, OT_KURU, OT_SOGUK), (CALI_NEMLI, CALI_KURU) = Pl["AGAC"], Pl["OT"], Pl["CALI"]
    ZEMIN, BUZ, SULAK = Pl["ZEMIN"], Pl["BUZ"], Pl["SULAK"]
    import ince, toprak as TP
    I = ince.ince_oku()
    kb, Tc, Tw, alfa = I["k"], I["Tc"], I["Tw"], I["alfa"]
    kara = I["kara"] & (kb > 0)
    H, W = kb.shape
    kes = [float(v) for v in I["kesit"]]
    bv = np.array(Image.open(os.path.join(KOK, "data", "bitki_veri.png")))
    yap = (bv[..., 0] >> 5).astype(int); biy = (bv[..., 0] & 31).astype(int)
    ana, ortu, ot = TP.kaya_oku(kes, (H, W), tur=True)
    sulak = np.array(Image.open(os.path.join(KOK, "data", "hayvan_veri.png")))[..., 0] == 10
    yum = lambda a, s=sigma: ndimage.gaussian_filter(a.astype(np.float32), s) if s > 0 else a.astype(np.float32)
    agirlik = np.maximum(yum(kara), 1e-3)
    # paylar, yumuşatılmış (karada normalize)
    pay = np.zeros((4, H, W), np.float32)
    for k, p in PAY.items():
        m = (yap == k) & kara
        for i in range(4):
            pay[i] += m * p[i]
    kay = None
    if kayalik:                                     # dağda kayalık payı çıplak kaya olarak görünür (toprak kalınlığından)
        kv = np.array(Image.open(os.path.join(BURASI, "toprak_kalinlik_veri.png")))[..., 0] / 255.0
        kay = np.clip(kv, 0, 1) * kara
        pay = pay * (1 - 0.7 * kay)[None]; pay[3] += 0.7 * kay
    pay = np.stack([yum(pay[i] * kara) / agirlik for i in range(4)])
    pay /= np.maximum(pay.sum(0), 1e-3)
    # renk alanları (geniş yumuşatma: biyomdan biyoma renk akar)
    def alan(renk_haritasi):
        return np.stack([yum(renk_haritasi[..., c] * kara, renk_sigma) / np.maximum(yum(kara, renk_sigma), 1e-3) for c in range(3)], -1)
    agac = np.zeros((H, W, 3), np.float32)
    for b, r in AGAC.items():
        agac[biy == b] = r
    agac = alan(agac)
    kuru = np.clip((0.6 - alfa) / 0.45, 0, 1)[..., None]                  # 0 nemli, 1 kurak
    soguk = np.clip((12 - Tw) / 6, 0, 1)[..., None]                       # yaz serinse ot tundra grisine
    ot_r = np.array(OT_NEMLI) * (1 - kuru) + np.array(OT_KURU) * kuru
    ot_r = ot_r * (1 - soguk) + np.array(OT_SOGUK) * soguk
    cali = np.array(CALI_NEMLI) * (1 - kuru) + np.array(CALI_KURU) * kuru
    zemin = np.zeros((H, W, 3), np.float32); zemin[:] = ZEMIN["col"]
    zemin[np.isin(ana, ["kalkan", "kok", "granit", "eskikiv", "mermer"])] = ZEMIN["kristal"]
    zemin[np.isin(ana, ["bazalt", "yarik", "ofiyolit", "yesiltas", "yay"])] = ZEMIN["koyu"]
    zemin[np.isin(ana, ["molas", "tuz"])] = ZEMIN["kirmizi"]
    zemin[ot == 2] = ZEMIN["kumul"]; zemin[ot == 3] = ZEMIN["los"]; zemin[ot == 6] = ZEMIN["tuzla"]
    sg = (Tw < 10)
    zemin[sg] = zemin[sg] * 0.4 + np.array(ZEMIN["soguk"]) * 0.6
    if kay is not None:
        kayk = (kay > 0.4) & ~np.isin(ot, (2, 3, 6))
        zemin[kayk] = zemin[kayk] * 0.5 + np.array(Pl["KAYA"]) * 0.5
    zemin = alan(zemin)
    c = pay[0][..., None] * agac + pay[1][..., None] * ot_r + pay[2][..., None] * cali + pay[3][..., None] * zemin
    s = yum(sulak & kara)[..., None] / agirlik[..., None]
    c = c * (1 - 0.55 * s) + np.array(SULAK) * 0.55 * s
    b = np.clip(yum(I["buzul"] | (kb == 15)) / agirlik, 0, 1)[..., None]
    c = c * (1 - b) + np.array(BUZ) * b
    # doğal lejant: her pikselin baskın bileşeni (buz, sulak, orman türü, ot türü, çalı, çıplak), alan ağırlıklı pay
    ana_ = np.argmax(pay, 0)
    l = np.full((H, W), 0, np.uint8)
    l[ana_ == 0] = np.where(np.isin(biy, (1, 2))[ana_ == 0], 1, np.where(np.isin(biy, (7, 8))[ana_ == 0], 3, 2))
    # savan ve kuru ağaçlık (biyom 3, 16; tropikte açık ağaçlık) ayrı örtü: "Ilıman orman" sayılıyordu (9 Aralık, sahibi:
    # "renkler ile tıklandığında çıkan şeyler birbirine uymuyor"; savan türlerinin %7,6'sı lejantta ılıman ormandı)
    sav = (np.isin(biy, (3, 16)) | ((yap == 2) & (Tc >= 15))) & np.isin(ana_, (0, 1))
    k0, s0 = kuru[..., 0], soguk[..., 0]
    l[ana_ == 1] = np.where(s0[ana_ == 1] > 0.5, 7, np.where(k0[ana_ == 1] > 0.5, 5, 4))
    l[ana_ == 2] = 6; l[ana_ == 3] = np.where(s0[ana_ == 3] > 0.5, 7, 8)
    l[sav] = 11
    l[s[..., 0] > 0.5] = 10; l[b[..., 0] > 0.5] = 9; l[~kara] = 0
    aw = np.cos(np.radians(I["lat"]))[:, None] * kara; top = aw.sum()
    lejant = [dict(ad=a, renk=[int(v) for v in r_], pay=round(float((aw * (l == i)).sum() / top), 4))
              for i, (a, r_) in enumerate(zip([x[0] for x in LEJANT], [AGAC[1], AGAC[5], AGAC[7], OT_NEMLI, OT_KURU, CALI_KURU, OT_SOGUK,
                                                                       ZEMIN["col"], BUZ, SULAK, AGAC[3]]), 1)]
    portre.sinif = l                                  # piksel başına doğal lejant sınıfı (1-10; gorunum_veri B üst dört bit)
    return np.clip(c, 0, 255), kara, lejant


def yaz(c, kara, yol):
    import ince
    rgb = Image.fromarray(np.where(kara[..., None], c, 0).astype(np.uint8), "RGB")
    q = rgb.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    idx = np.array(q).astype(np.uint16) + 1; idx[~kara] = 0
    idx = ince.gol_kenari(idx)
    pal = [12, 24, 34] + q.getpalette()[:255 * 3]
    o = Image.fromarray(idx.astype(np.uint8), "P"); o.putpalette(pal + [0] * (768 - len(pal)))
    o.save(yol, optimize=True, transparency=0)


if __name__ == "__main__":
    yol = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BURASI, "_dogal.png")
    sig = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    c, kara, lej = portre(sig, sig, "ayirt")
    yaz(c, kara, yol)
    print(yol)
