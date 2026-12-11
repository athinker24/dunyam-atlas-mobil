# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın yüzey çökelleri: Kaya katmanının "Yüzey" seçeneği, z3 (~4,9 km).

    python gercek/uret/yuzey_gozlem.py gercek/_ham/gum/GUM_v1.0     # kaya_gozlem.py'den (ky döşemeleri) sonra; saniyeler

Dünyam'daki Kaya → Yüzey'in (uretim/kaya/kaya_taslak.py ortu_turu) gerçek Dünya karşılığı (11 Aralık; sahibi: "gerçek dünya
kısmına eklemediğimiz şeyleri ekle"). Gevşek örtünün nerede olduğu GLiM'den (birinci düzey "su", pekişmemiş çökel; ky z3),
türü GUM v1.0'dan (Börker vd. 2018, 0,5° ızgara, hücrenin baskın sınıfı) uretim/kaya/yuzey_ayar.py'nin gum_tur eşlemesiyle:
alüvyon, kumul, lös, buzul, yamaç, göl ve tuzla, karışık. GUM hücresi tanımsızsa (ayrılmamış, buz, su, insan yapısı) bir
hücre (0,5°) içindeki en yakın tanımlı hücre, o da yoksa "karışık". Sınırlar GLiM'in (1:3,75 milyon), tür GUM'un çözünürlüğünde
(~55 km); tür sınırları kaba görünür. Gevşek örtü dışında ana kaya (GLiM) aynı renklerle kalır.

Çıktı (veri/): kyu/z paletli (1-14 GLiM sınıfı, 21-27 çökel türü), z0-z3; yuzey_gozlem.json (türler, paylar)
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uretim", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
YG = _yukle("yasam_gozlem", os.path.join(BURASI, "yasam_gozlem.py"))
YA = _yukle("yuzey_ayar", os.path.join(_Y.U("kaya"), "yuzey_ayar.py"))
Z = 3
SU = 1                 # GLiM "su": pekişmemiş çökel
OFS = 20               # çökel türü indeksi = OFS + tür (1-7)


def main(gum):
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    ky = GT.birlestir_doseme("ky", Z, kanal=1)
    a, bas = YA.asc_oku(os.path.join(gum, "gum_v1.0_0point5deg.txt.asc"))
    kodlar = {}
    with open(os.path.join(gum, "classnames.txt")) as f:
        next(f)
        for satir in f:
            p = [x.strip('"\n') for x in satir.split(";")]
            kodlar[int(p[1])] = p[3]
    t = np.zeros(a.shape, np.uint8)
    for v, k in kodlar.items():
        tt = YA.gum_tur(k)
        if tt:
            t[a == v] = tt
    # tanımsız hücre: bir hücre içindeki en yakın tanımlı tür
    d, (ii, jj) = ndimage.distance_transform_edt(t == 0, return_indices=True)
    t = np.where((t == 0) & (d <= 1.5), t[ii, jj], t)
    # z3'e: GUM satırı üstten (kuzey); yllcorner -90, nrows * 0,5
    ust = bas["yllcorner"] + bas["nrows"] * bas["cellsize"]
    r = np.floor((ust - lat) / bas["cellsize"]).astype(int)
    c = np.floor(((np.arange(W) + 0.5) * 360 / W - 180 - bas["xllcorner"]) / bas["cellsize"]).astype(int)
    ic = (r >= 0) & (r < t.shape[0])
    tz = np.zeros((H, W), np.uint8)
    tz[ic] = t[np.clip(r[ic], 0, t.shape[0] - 1)][:, np.clip(c, 0, t.shape[1] - 1)]
    su = ky == SU
    out = ky.copy()
    out[su] = OFS + np.where(tz[su] > 0, tz[su], 7)
    kara = ky > 0
    J = json.load(open(os.path.join(_Y.DATA, "kaya.json"), encoding="utf-8"))["ortu_turleri"]
    K = json.load(open(os.path.join(O.VERI, "kaya_gozlem.json"), encoding="utf-8"))["siniflar"]
    renk = {int(c): tuple(v["renk"]) for c, v in K.items()}
    renk.update({OFS + int(c): tuple(v["renk"]) for c, v in J.items()})
    pal = YG.palet(renk)
    YG.Z = Z
    print("kyu", YG.piramit("kyu", out, kara, renk, pal), flush=True)
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W)); buzsuz = kara & (ky != 14); top = wgt[buzsuz].sum()
    pay = {int(c): float(wgt[out == OFS + int(c)].sum() / top) for c in J}
    print("gevşek örtü (GLiM su) buz dışı karanın %%%.1f'i" % (100 * wgt[su].sum() / top))
    for c, v in J.items():
        print("  %-22s gerçek %%%5.1f  Dünyam %%%5.1f" % (v["ad"], 100 * pay[int(c)], 100 * v["pay"]))
    veri = dict(ne="Gerçek Dünya'nın yüzey çökelleri (gercek/uret/yuzey_gozlem.py)",
                kaynak="GLiM (Hartmann ve Moosdorf 2012) pekişmemiş çökel sınıfı; tür GUM v1.0 (Börker vd. 2018), 0,5°",
                ofs=OFS, gevsek=round(float(wgt[su].sum() / top), 4),
                turler={str(OFS + int(c)): dict(ad=v["ad"], ne=v["ne"], renk=v["renk"], pay=round(pay[int(c)], 4), dpay=round(v["pay"], 4))
                        for c, v in J.items()})
    with open(os.path.join(O.VERI, "yuzey_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
