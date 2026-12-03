"""Akdeniz (Cs) batı kıyısında mı? python deney/batikiyi.py ad_res [ad_res ...]

Batı kıyısı: hücreden aynı enlem boyunca batıya giderek ilk denize kadarki uzaklık <= 1000 km ve o deniz
Batı Okyanusu (boylam < -35; iç deniz sayılmaz). Yazdıkları (alan ağırlıklı, kara payı %):
Cs toplam; Cs'nin batı kıyısında olan kesri; batı kıyısı dışındaki Cs; 30-45°K batı kıyısı şeridinde Cs;
ekvator bandı (7°G-5°K) Af ve Aw; kara BSk; bozkır poligonunda BS.
"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__))
poli = json.load(open(os.path.join(D, "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
for ad in sys.argv[1:]:
    z = np.load(os.path.join(D, "k_%s.npz" % ad)); K, land, lat, lon = z["K"], z["land"].astype(bool), z["lat"], z["lon"]
    h, w = K.shape; dl = abs(lat[1] - lat[0]); dg = abs(lon[1] - lon[0])
    A = np.cos(np.radians(lat))[:, None] * np.ones((h, w))
    km = 111.32 * dg * np.cos(np.radians(lat))
    # batıdaki ilk denize uzaklık (hücre), boylamda sarmalı
    d = np.full((h, w), np.inf); dj = np.full((h, w), -1)
    for i in range(h):
        sat = land[i]; cur = np.inf; son = -1
        for _ in range(2):
            for j in range(w):
                if not sat[j]: cur = 0; son = j
                else: cur += 1
                if _ == 1: d[i, j] = cur; dj[i, j] = son
    # yalnız açık okyanus: batıdaki ilk deniz hücresi Batı Okyanusu'nda (boylam < -35)
    okyanus = (dj >= 0) & (lon[np.clip(dj, 0, w - 1)] < -35)
    bati = land & okyanus & (d * km[:, None] <= 1000)
    Cs = np.isin(K, [8, 9, 10]); p = lambda m, n: 100 * A[m].sum() / max(A[n].sum(), 1e-9)
    LA = lat[:, None] * np.ones((h, w))
    ek = land & (LA >= -7) & (LA < 5); serit = bati & (LA >= 30) & (LA <= 45)
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).polygon([((x - lon[0]) / dg + .5, (lat[0] - y) / dl + .5) for x, y in poli], fill=1)
    M = np.array(im).astype(bool) & land
    print("%-26s Cs %4.1f | batı kıyısında %%%2.0f | kıyı dışı Cs %4.1f | 30-45K batı şeridinde Cs %%%2.0f | ekvator Af %4.1f Aw %4.1f | BSk %4.1f | poligon BS %4.1f"
          % (ad, p(land & Cs, land), p(land & Cs & bati, land & Cs), p(land & Cs & ~bati, land), p(serit & Cs, serit),
             p(ek & np.isin(K, [1]), ek), p(ek & np.isin(K, [3]), ek), p(land & (K == 7), land), p(M & np.isin(K, [6, 7]), M)))
