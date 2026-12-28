"""Harita renkleri ve uzak ölçeğin genel haritaları.

Geçmiş (9 Aralık): sahibi telefon görüntüleriyle "Çok karmaşık ve mide bulandırıcı gözüküyorlar" dedi; ilk çözüm (sakin
renk, uzakta sınıf aileleri, güçlü yumuşatma) için: "Renkler çok soluk. Genelleştirme olayı aşırı fazla … Çok elle kabaca
boyanmış gibi çirkin bir görüntü oluyor bazılarında". Görselle sunulan seçeneklerden seçtikleri: renk "2: daha doygun,
koyu", uzakta "Bütün türler". Bugünkü hâl:

1. `ton(rgb)`: sınıf renkleri özgün renklerinden %15 daha doygun, %12 daha koyu. Üreticiler (kaya, bitki, toprak, tarım,
   hayvan, görünüm) renklerini buradan geçirir; Köppen paleti (Beck vd., sahibinin kararı) ve iklim rampaları dokunulmaz.
2. Genel haritalar (`python uretim/ortak/sade.py`, zincirin son adımı, ~1 dk): sınıflar aynı kalır; yalnız ~550 km²'den
   küçük benekler komşuya katılır ve sınırlar hafifçe yumuşatılır → data/<harita>_genel.png (paletli, indeks ayrıntılı
   haritanınkiyle aynı) ve data/sade.json (hangi haritaların genel hâli var). Uygulama kıta ölçeğinde genel haritayı,
   yakınlaşınca ayrıntılı haritayı çizer; lejant ve kart ayrıntılı sınıftandır.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yollar as _Y  # noqa: E402

DOYMA, KOYU = 1.15, 0.12          # renk: doygunluk çarpanı, koyulaştırma payı (ilk tur 0,55 doygunluk ve %12 açmaydı: "çok soluk")
GENEL_SIGMA, GENEL_EN_AZ = 1.2, 40    # genel harita: yumuşatma (ince piksel, ~4 km), en küçük parça (~550 km²); ilk tur 3,5 ve 250


def ton(rgb, doyma=DOYMA, koyu=KOYU):
    """Rengin doygunluğunu artırır, koyulaştırır. Girdi ve çıktı (r, g, b) tamsayı."""
    c = np.array(rgb, float); g = c.mean()
    c = (g + (c - g) * doyma) * (1 - koyu)
    return tuple(int(v) for v in np.clip(np.round(c), 0, 255))


def genel(t, sigma=GENEL_SIGMA, en_az=GENEL_EN_AZ):
    """Sınıf haritası (0 boş) → yumuşatılmış, küçük parçaları komşuya katılmış harita (yeni sınıf uydurmaz)."""
    en = None; u = np.zeros(t.shape, np.uint8)
    for c in np.unique(t):
        if c == 0:
            continue
        g = ndimage.gaussian_filter((t == c).astype(np.float32), sigma)
        if en is None:
            en = g; u[:] = c
        else:
            b = g > en; en[b] = g[b]; u[b] = c
    u[t == 0] = 0
    for c in np.unique(u):
        if c == 0:
            continue
        et, n = ndimage.label(u == c)
        if n:
            boy = np.bincount(et.ravel())[1:]
            kuc = np.isin(et, np.flatnonzero(boy < en_az) + 1)
            if kuc.any():
                _, (ii, jj) = ndimage.distance_transform_edt(kuc | (u == 0), return_indices=True)
                u[kuc] = u[ii[kuc], jj[kuc]]
    u[t == 0] = 0
    return u


# harita → indeksin eşlemesi (None: olduğu gibi). Kaya haritalarında il sınırının koyu tonu (17-32 grup + 16, 40-46 örtü
# türü + 7) temel sınıfa döner: uzakta il çizgisi çizilmez.
HARITALAR = {
    "toprak": None, "bitki": None, "bitki_yapi": None, "hayvan": None, "hayvan_tur": None, "insan": None,
    "tarim_ekin": None, "tarim_yagmur_ekin": None, "tarim_sistem": None,
    "kaya": {x: x - 16 for x in range(17, 33)},
    "kaya_yuzey": {**{x: x - 16 for x in range(17, 33)}, **{x: x - 7 for x in range(40, 47)}},
}


def main():
    sade = dict(ne="Uzak ölçeğin genel haritaları (uretim/ortak/sade.py): data/<harita>_genel.png, indeks ve palet ayrıntılı "
                   "haritayla aynı; küçük benekler komşuya katılmış, sınırlar hafif yumuşak",
                sigma=GENEL_SIGMA, en_az_piksel=GENEL_EN_AZ, haritalar=[])
    for ad, es in HARITALAR.items():
        yol = os.path.join(_Y.DATA, ad + ".png")
        if not os.path.exists(yol):
            continue
        im = Image.open(yol); t = np.array(im)
        if es:
            m = np.arange(256, dtype=np.uint8)
            for a, b in es.items():
                m[a] = b
            t = m[t]
        g = genel(t)
        o = Image.fromarray(g, "P"); o.putpalette(im.getpalette())
        o.save(os.path.join(_Y.DATA, ad + "_genel.png"), optimize=True, transparency=0)
        degisen = float(((g != t) & (t > 0)).sum() / max((t > 0).sum(), 1))
        sade["haritalar"].append(ad)
        print("%-18s değişen piksel %%%.1f" % (ad, 100 * degisen))
    json.dump(sade, open(os.path.join(_Y.DATA, "sade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
