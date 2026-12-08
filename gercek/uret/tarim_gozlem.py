# -*- coding: utf-8 -*-
"""Gözlenen tarım alanı (karşılaştırma katmanı): Potapov vd. (2021) küresel tarım alanı haritası, 2019.

    GERCEK_HAM=... python gercek/uret/tarim_gozlem.py     # kop döşemelerinden sonra

Kaynak: GLAD, Maryland Üniversitesi, 3 km'lik özet (Global_cropland_3km_2019.tif; 30 m uydu haritasından, her pikselde tarım
alanı yüzdesi 0-100; tek yıllık ve çok yıllık otsu ürünler, meyve bahçeleri, otlak ve kaydırmalı tarım yok).
Kapsam 70°K..60°G; ötesi boş. İndirme: https://glad.geog.umd.edu/Potapov/Global_Crop/Data/Global_cropland_3km_2019.tif
(Potapov vd. 2021, Nature Food 2, 1-13; lisans CC BY 4.0). Model değil gözlemdir: Tarım katmanının doğal
elverişliliğiyle karşılaştırmak için. Gerçek tarım ekonomi ve tarihe de bağlıdır (sulama, yerleşim, politika).

Çıktı: veri/tg/z/x_y.png (paletli, indeks = yüzde + 1, z0-z4), veri/tgv/4/x_y.png (R = yüzde, G = 255 kapsam içi)
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
import tarim as T  # noqa: E402

DURAK = [(0, (52, 58, 62)), (1, (240, 232, 190)), (10, (226, 196, 120)), (30, (204, 150, 64)), (60, (160, 96, 32)), (100, (96, 48, 14))]


def main():
    import rasterio
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(4)
    kop = T.birlestir_doseme("kop", 4, kanal=1)
    kara = kop > 0
    with rasterio.open(os.path.join(O.HAM, "Global_cropland_3km_2019.tif")) as r:
        a = r.read(1); sol, ust, adim = r.bounds.left, r.bounds.top, r.transform.a
    lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
    yi = np.floor((ust - lat) / adim).astype(int); xi = np.floor((lon - sol) / adim).astype(int)
    iy = (yi >= 0) & (yi < a.shape[0]); ix = (xi >= 0) & (xi < a.shape[1])
    kapsam = iy[:, None] & ix[None, :]
    yy = np.clip(yi, 0, a.shape[0] - 1); xx = np.clip(xi, 0, a.shape[1] - 1)
    v = np.where(kapsam, a[yy][:, xx], 0).astype(np.uint8)
    v[~kara] = 0; kapsam &= kara
    x = np.array([d[0] for d in DURAK], float); c = np.array([d[1] for d in DURAK], float)
    pal = [12, 24, 34] * 256
    for p in range(101):
        pal[3 * (p + 1):3 * (p + 2)] = [int(round(np.interp(p, x, c[:, i]))) for i in range(3)]
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    k_ = kara & kapsam
    ort = float((v * wgt)[k_].sum() / wgt[k_].sum())
    print("kapsamdaki karada alan ağırlıklı ortalama tarım payı %%%.1f" % ort)
    for z in range(4, -1, -1):
        k = 2 ** (4 - z)
        if z == 4:
            im = np.where(kapsam, v.astype(np.int32) + 1, 0).astype(np.uint8)
        else:
            m, g = T.blok_ort(v.astype(np.float32), k, kapsam)
            im = np.where(g, np.clip(np.round(m), 0, 100) + 1, 0).astype(np.uint8)
        n = T.doseme_yaz(im, "tg", z, pal)
        print("tg z%d: %d döşeme" % (z, len(n)), flush=True)
    veri = np.stack([v, np.where(kapsam, 255, 0).astype(np.uint8), np.zeros_like(v)], -1)
    T.doseme_yaz(veri, "tgv", 4)
    import json
    with open(os.path.join(O.VERI, "tarim_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump({"yil": 2019, "durak": [[p, list(c_)] for p, c_ in DURAK], "ortalama": round(ort, 1),
                   "kaynak": "Potapov vd. 2021, Nature Food 2, 1-13; GLAD, Maryland Üniversitesi; 3 km, 2019"},
                  f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
