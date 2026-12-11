# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın bitki örtü yapısı: gözlem ve Dünyam'ın yapı kuralları, z3 (~4,9 km). Bitki katmanının "Örtü yapısı" seçeneği.

    python uretim/bitki/yapi_ayar.py gercek/_ham/yapi      # _yapi_ayar.npz (model, 10'); yapi_ayar.json değişmez
    python gercek/uret/yapi_gozlem.py                      # yasam_gozlem.py'den (yg/3) sonra; birkaç saniye

Dünyam'daki Bitki → Örtü yapısı'nın (uretim/bitki/yapi.py) gerçek Dünya karşılığı (11 Aralık; sahibi: "gerçek dünya kısmına
eklemediğimiz şeyleri ekle").

  gözlem  Ramankutty ve Foley 1999'un 15 sınıfı (yg/3 G kanalı) yedi yapı sınıfına yapi_ayar.py'nin RF_YAPI eşlemesiyle
          (ormanlar kapalı orman, orman ve ağaçlık savan açık ağaçlık, çalılık, otlak, tundra, çöl seyrek, kutup çölü ve kaya
          çıplak). Köppen EF çıplak; RF'siz kara kıyıda 6 piksele kadar en yakın sınıfla.
  model   Dünyam'ın yapı kuralları (yapi.py yapi_sinifla, gerçek Dünya'da ayarlı eşikler) WorldClim 10' (~18 km) iklimiyle
          (yapi_ayar.py'nin _yapi_ayar.npz'si). Dünyam'daki yer düzeltmeleri (bakı, çukurluk, kaya, nehir vadisi) yok.

Çıktı (veri/): og/z ve om/z paletli, indeks = yapı kodu (data/bitki.json yapilar renkleri), z0-z3; yapi_gozlem.json
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uretim", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
YG = _yukle("yasam_gozlem", os.path.join(BURASI, "yasam_gozlem.py"))
TG = _yukle("toprak_gozlem", os.path.join(BURASI, "toprak_gozlem.py"))
RF_YAPI = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 2, 10: 4, 11: 3, 12: 6, 13: 5, 14: 7, 15: 7}   # yapi_ayar.py ile aynı
Z = 3
CIPLAK = 7


def main():
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; buz = kop == 30
    rf = GT.birlestir_doseme("yg", Z, kanal=3)[..., 1]
    cevir = np.zeros(256, np.uint8)
    for a, b in RF_YAPI.items():
        cevir[a] = b
    g = np.where(kara, cevir[rf], 0).astype(np.uint8)
    g[buz] = CIPLAK
    g = TG.doldur(g, kara, 6); g[kara & (g == 0)] = CIPLAK
    M = np.load(os.path.join(_Y.U("bitki"), "_yapi_ayar.npz"))["y"]
    yi = ((np.arange(H) + 0.5) * M.shape[0] / H).astype(int); xi = ((np.arange(W) + 0.5) * M.shape[1] / W).astype(int)
    m = np.where(kara, M[yi][:, xi], 0).astype(np.uint8)
    m[buz] = CIPLAK
    m = TG.doldur(m, kara, 8); m[kara & (m == 0)] = CIPLAK
    J = json.load(open(os.path.join(_Y.DATA, "bitki.json"), encoding="utf-8"))["yapilar"]
    sinif = {int(c): v for c, v in J.items()}
    pal = YG.palet({c: tuple(v["renk"]) for c, v in sinif.items()})
    YG.Z = Z
    print("og", YG.piramit("og", g, kara, sinif, pal), flush=True)
    print("om", YG.piramit("om", m, kara, sinif, pal), flush=True)
    wgt = np.cos(np.radians(lat))[:, None] * kara; top = wgt.sum()
    pg = {c: float(wgt[g == c].sum() / top) for c in sinif}; pm = {c: float(wgt[m == c].sum() / top) for c in sinif}
    gec = kara & ~buz
    uyum = float(wgt[gec & (g == m)].sum() / wgt[gec].sum())
    A = json.load(open(os.path.join(_Y.U("bitki"), "yapi_ayar.json"), encoding="utf-8"))
    print("uyum (z3, buzsuz) %.3f; yapi_ayar %.3f" % (uyum, A["uyum"]))
    for c in sinif:
        print("  %-14s gözlem %%%5.1f  model %%%5.1f  Dünyam %%%5.1f" % (sinif[c]["ad"], 100 * pg[c], 100 * pm[c], 100 * sinif[c]["pay"]))
    veri = dict(ne="Gerçek Dünya'nın bitki örtü yapısı (gercek/uret/yapi_gozlem.py)",
                kaynak="Ramankutty ve Foley 1999 (SAGE), 15 sınıf yedi yapıya; model WorldClim 2.1 10'",
                uyum=round(uyum, 3),
                siniflar={str(c): dict(ad=v["ad"], ne=v.get("ne", ""), renk=v["renk"], pay=round(pg[c], 4), mpay=round(pm[c], 4),
                                       dpay=round(v["pay"], 4)) for c, v in sinif.items()})
    with open(os.path.join(O.VERI, "yapi_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
