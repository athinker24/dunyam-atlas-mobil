# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın toprak türleri: gözlem (SoilGrids 2.0) ve Dünyam'ın toprak modeli, z3 (~4,9 km).

    TOPRAK_HARITA=gercek/_ham/toprak_model_10m.npy python uretim/toprak/toprak_ayar.py gercek/_ham/yapi gercek/_ham/soilgrids_wrb_z4.npy
    python gercek/uret/toprak_gozlem.py      # ~1 dk; kop döşemelerinden ve toprak_ham.py'den sonra

Dünyam'daki Toprak katmanının (uretim/toprak/toprak.py) gerçek Dünya karşılığı (11 Aralık; sahibi: "gerçek dünya kısmına
eklemediğimiz şeyleri ekle").

  gözlem  SoilGrids 2.0 WRB en olası sınıf (Poggio vd. 2021), z4'ten (~2,4 km) z3'e 2 x 2 çoğunlukla; 30 WRB grubu Dünyam'ın
          21 türüne uretim/toprak/toprak_ayar.py'nin SG_DUNYAM eşlemesiyle çevrilir. SoilGrids'in boş bıraktığı kara (buz,
          çıplak kaya, kent, 84°K kuzeyi ve 56°G güneyi) 6 piksele kadar en yakın türle doldurulur; Köppen EF (buz) ve
          kalan boşluk "Buz ve çıplak kaya" (15).
  model   Dünyam'ın toprak tabanı, gerçek Dünya'da ayarlandığı koşullu tablo (toprak_ayar.py; biyom, nem oranı, en soğuk ay,
          rölyef, gevşek örtü), WorldClim 10' (~18 km) iklimiyle. Azonal kurallar (nehir Fluvisol'ü, volkan Andosol'ü,
          kireçtaşı rendzik Leptosol'ü) Dünyam'ın nehir, volkan ve kaya katmanlarına bağlı; gerçek Dünya'da yok, uygulanmadı.

Çıktı (veri/):
  sg/z   paletli, indeks = Dünyam toprak kodu (data/toprak.json renkleri), z0-z3; gözlem
  sm/z   aynı, model
  toprak_gozlem.json  türler (ad, tarif, örnek, renk), gözlem ve model payı (bütün kara, alan ağırlıklı), Dünyam payı, uyum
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
TA = _yukle("toprak_ayar", os.path.join(_Y.U("toprak"), "toprak_ayar.py"))
Z = 3
BUZ = 15


def doldur(t, kara, en_cok):
    """kara & t == 0 pikselleri en çok en_cok piksel uzaktaki en yakın türle doldurur."""
    d, (ii, jj) = ndimage.distance_transform_edt(t == 0, return_indices=True)
    dol = kara & (t == 0) & (d <= en_cok)
    t = t.copy(); t[dol] = t[ii[dol], jj[dol]]
    return t


def main():
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; buz = kop == 30
    # gözlem: SoilGrids z4 -> Dünyam kodu -> z3 çoğunluk
    sg4 = np.load(os.path.join(O.HAM, "soilgrids_wrb_z4.npy"))
    cevir = np.zeros(256, np.uint8)
    for i, a in enumerate(TA.SG_AD):
        cevir[i] = TA.SG_DUNYAM[a]
    d4 = cevir[sg4]; del sg4
    bloklar = d4.reshape(H, 2, W, 2).transpose(0, 2, 1, 3).reshape(H, W, 4)
    en = np.zeros((H, W), np.uint8); ec = np.zeros((H, W), np.uint8)
    for c in range(1, 22):
        say = (bloklar == c).sum(-1).astype(np.uint8)
        daha = say > ec; en[daha] = c; ec[daha] = say[daha]
    del bloklar, d4
    g = np.where(kara, en, 0).astype(np.uint8)
    g[buz] = BUZ
    g = doldur(g, kara, 6)
    g[kara & (g == 0)] = BUZ
    # model: toprak_ayar.py'nin 10' tahmini
    M = np.load(os.path.join(O.HAM, "toprak_model_10m.npy"))
    yi = ((np.arange(H) + 0.5) * M.shape[0] / H).astype(int); xi = ((np.arange(W) + 0.5) * M.shape[1] / W).astype(int)
    m = np.where(kara, M[yi][:, xi], 0).astype(np.uint8)
    m[buz] = BUZ
    m = doldur(m, kara, 8)
    m[kara & (m == 0)] = BUZ
    # paylar ve uyum
    wgt = np.cos(np.radians(lat))[:, None] * kara
    J = json.load(open(os.path.join(_Y.DATA, "toprak.json"), encoding="utf-8"))["topraklar"]
    siniflar = {int(c): v for c, v in J.items()}
    pal = YG.palet({c: tuple(v["renk"]) for c, v in siniflar.items()})
    YG.Z = Z
    print("sg", YG.piramit("sg", g, kara, siniflar, pal), flush=True)
    print("sm", YG.piramit("sm", m, kara, siniflar, pal), flush=True)
    top = wgt.sum()
    pg = {c: float(wgt[g == c].sum() / top) for c in siniflar}
    pm = {c: float(wgt[m == c].sum() / top) for c in siniflar}
    buzsuz = kara & (g != BUZ) & (m != BUZ)
    uyum = float(wgt[buzsuz & (g == m)].sum() / wgt[buzsuz].sum())
    A = json.load(open(os.path.join(_Y.U("toprak"), "toprak_ayar.json"), encoding="utf-8"))
    print("uyum (z3, buzsuz) %.3f; toprak_ayar %.3f, bölge dışı %s" % (uyum, A["uyum"], A["uyum_bolge_disi"]))
    for c in sorted(siniflar, key=lambda c: -pg[c]):
        print("  %2d %-22s gözlem %%%5.1f  model %%%5.1f  Dünyam %%%5.1f" % (c, siniflar[c]["ad"], 100 * pg[c], 100 * pm[c], 100 * siniflar[c]["pay"]))
    veri = dict(
        ne="Gerçek Dünya'nın toprak türleri (gercek/uret/toprak_gozlem.py)",
        kaynak="SoilGrids 2.0, WRB en olası sınıf, 250 m (Poggio vd. 2021, SOIL 7, CC BY 4.0)",
        uyum=round(uyum, 3), uyum_bolge_disi=A["uyum_bolge_disi"],
        siniflar={str(c): dict(ad=v["ad"], ne=v["ne"], ornek=v["ornek"], renk=v["renk"], pay=round(pg[c], 4),
                               mpay=round(pm[c], 4), dpay=round(v["pay"], 4)) for c, v in siniflar.items()})
    with open(os.path.join(O.VERI, "toprak_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
