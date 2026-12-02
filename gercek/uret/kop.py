# -*- coding: utf-8 -*-
"""Köppen-Geiger döşemeleri: Beck vd. (2023) 1991-2020, 1 km (1/120 derece).

    python gercek/uret/kop.py        # HAM/koppen_geiger_0p00833333.tif okur

Paletli PNG, renkler Beck'in legend.txt'si (uygulamadaki KPAL ve uret.LEG ile
aynı), 0 = okyanus (saydam). Seviye 0-5: z5 32768 piksel genişlik, ekvatorda
~1.2 km; kaynak 0.93 km. Örnekleme en yakın komşu (sınıf ara değerlenmez).
Natural Earth 10m kara dışı ve göller boş (Beck Hazar ve Aral'ı da sınıflandırıyor).
Yalnız okyanus olan döşeme yazılmaz.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

ADLAR = ["", "Af", "Am", "Aw", "BWh", "BWk", "BSh", "BSk", "Csa", "Csb", "Csc", "Cwa", "Cwb", "Cwc",
         "Cfa", "Cfb", "Cfc", "Dsa", "Dsb", "Dsc", "Dsd", "Dwa", "Dwb", "Dwc", "Dwd",
         "Dfa", "Dfb", "Dfc", "Dfd", "ET", "EF"]
RENK = [(0, 0, 0), (0, 0, 255), (0, 120, 255), (70, 170, 250), (255, 0, 0), (255, 150, 150), (245, 165, 0),
        (255, 220, 100), (255, 255, 0), (200, 200, 0), (150, 150, 0), (150, 255, 150), (100, 200, 100),
        (50, 150, 50), (200, 255, 80), (100, 255, 80), (50, 200, 0), (255, 0, 255), (200, 0, 200),
        (150, 50, 150), (150, 100, 150), (170, 175, 255), (90, 120, 220), (75, 80, 180), (50, 0, 135),
        (0, 255, 255), (55, 200, 255), (0, 125, 125), (0, 70, 95), (178, 178, 178), (102, 102, 102)]
UST = 5


def main():
    Image.MAX_IMAGE_PIXELS = None
    K = np.asarray(Image.open(os.path.join(O.HAM, "koppen_geiger_0p00833333.tif")))
    print("kaynak", K.shape, "en büyük kod", int(K.max()))
    pal = []
    for r in RENK:
        pal += list(r)
    pal += [0, 0, 0] * (256 - len(RENK))
    import zemin
    kara_h = list(zemin.cokgenler("ne_10m_land.zip"))
    gol_h = list(zemin.cokgenler("ne_10m_lakes.zip"))
    sayi = {}
    for z in range(UST + 1):
        H, W = O.seviye_boyu(z)
        L = O.yeniden_ornekle(K, H, W)
        # Beck büyük gölleri de (Hazar, Aral) sınıflandırıyor; su, Natural Earth
        # kara ve göl çokgenleriyle boşaltılır (zemin dokusu orayı su çizer)
        L = np.where(zemin.maske_cizim(kara_h, H, W) & ~zemin.maske_cizim(gol_h, H, W), L, 0).astype(np.uint8)

        def yaz(p, yol):
            im = Image.fromarray(p.astype(np.uint8), "P")
            im.putpalette(pal)
            im.save(yol + ".png", optimize=True, transparency=0)
        var = O.dosemele(L, z, "kop", yaz, bos=lambda p: not p.any())
        sayi[z] = var
        print("z%d: %d döşeme" % (z, len(var)))
    # alan ağırlıklı küresel paylar (kara, z5'ten)
    H, W = O.seviye_boyu(3)
    L = O.yeniden_ornekle(K, H, W)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    kara = L > 0
    pay = {ADLAR[k]: round(100 * float(wgt[L == k].sum() / wgt[kara].sum()), 2) for k in range(1, 31)}
    bilgi = {"seviyeler": UST, "dosemeler": sayi, "adlar": ADLAR, "renkler": RENK, "pay": pay,
             "kaynak": "Beck vd. 2023, Scientific Data 10, 724; 1991-2020, 1 km"}
    with open(os.path.join(O.VERI, "kop.json"), "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
