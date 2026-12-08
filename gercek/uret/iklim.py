# -*- coding: utf-8 -*-
"""Aylık sıcaklık ve yağış döşemeleri: WorldClim 2.1 (1970-2000 normalleri,
2.5 yay dakikası, ~4.6 km; Fick ve Hijmans 2017), ve bunlardan Dünyam
uygulamasının kar modeliyle (app.js karHesapla) kar örtüsü.

    python gercek/uret/iklim.py

  t0..t3/z/x_y.png  RGB, üç ay bir döşemede (t0 = Ocak Şubat Mart ...):
                    değer = (T + 60) * 2, 0 = veri yok (okyanus); 0.5 °C adım
  p0..p3/z/x_y.png  RGB, aynı düzen: değer = 1 + 5.68 * kök(P mm), 0 = veri yok
                    (2000 mm/ay'a kadar)
  kar/z/x_y.png     RGB: R = kar örtülü aylar Ocak-Ağustos (bit), G = Eylül-Aralık
                    (bit 0-3); B = 1 veri var + 2 kalıcı (hiç erimiyor) + 4 kar
                    yağıyor (en az bir ay)
Seviye 0-3; z3 ekvatorda ~4.9 km. Okyanus döşemesi yazılmaz.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

UST = 3
# app.js ile aynı (karHesapla): kar payı -2..+4 °C arasında doğrusal, erime
# 75 mm/°C/ay, örtü eşiği ay ortasında 10 mm su, yağıyor eşiği 5 mm
KAR_ALT, KAR_UST, ERIME, ORTU_ESIK, YAGAR_ESIK = -2.0, 4.0, 75.0, 10.0, 5.0


def oku(ad):
    import tifffile
    a = tifffile.imread(os.path.join(O.HAM, "wc", ad)).astype(np.float32)
    a[(a < -1e4) | ~np.isfinite(a)] = np.nan
    return a


def kar_hesapla(T, P):
    n = T.shape[1:]
    s = np.zeros(n, np.float32)
    gecen = None
    swe = np.zeros_like(T); kar = np.zeros_like(T)
    for tur in range(3):
        for m in range(12):
            k = P[m] * np.clip((KAR_UST - T[m]) / (KAR_UST - KAR_ALT), 0, 1)
            bas = s.copy()
            M = ERIME * np.maximum(0, T[m])
            s = s + k
            s = s - np.minimum(s, M)
            if tur == 2:
                kar[m] = k
                swe[m] = np.maximum(0, bas + (k - M) / 2)
        if tur == 1:
            gecen = s.copy()
    kalici = s > gecen + 1
    ortu = np.zeros(n, np.uint16); yagar = np.zeros(n, np.uint16)
    for m in range(12):
        ortu |= ((swe[m] >= ORTU_ESIK).astype(np.uint16) << m)
        yagar |= ((kar[m] >= YAGAR_ESIK).astype(np.uint16) << m)
    return ortu, yagar, kalici


def main():
    T = np.stack([oku("wc2.1_2.5m_tavg_%02d.tif" % (m + 1)) for m in range(12)])
    P = np.stack([oku("wc2.1_2.5m_prec_%02d.tif" % (m + 1)) for m in range(12)])
    print("WorldClim", T.shape, float(np.nanmin(T)), float(np.nanmax(T)), float(np.nanmax(P)))
    veri = np.isfinite(T[0]) & np.isfinite(P[0])
    Tk = np.where(veri, T, 0); Pk = np.where(veri, P, 0)
    ortu, yagar, kalici = kar_hesapla(Tk, Pk)
    tv = np.where(veri, np.clip(np.round((Tk + 60) * 2), 1, 255), 0).astype(np.uint8)
    pv = np.where(veri, np.clip(np.round(1 + 5.68 * np.sqrt(np.maximum(Pk, 0))), 1, 255), 0).astype(np.uint8)
    kr = np.dstack([(ortu & 255).astype(np.uint8), ((ortu >> 8) & 15).astype(np.uint8),
                    (1 + 2 * kalici + 4 * (yagar > 0)).astype(np.uint8)])
    kr[~veri] = 0
    del T, P, Tk, Pk
    from PIL import Image

    def yaz(p, yol):
        Image.fromarray(p).save(yol + ".png", optimize=True)
    for z in range(UST + 1):
        H, W = O.seviye_boyu(z)
        v = O.yeniden_ornekle(veri, H, W)
        bos = lambda p: not p.any()
        for q in range(4):
            O.dosemele(np.dstack([O.yeniden_ornekle(tv[3 * q + i], H, W) for i in range(3)]), z, "t%d" % q, yaz, bos)
            O.dosemele(np.dstack([O.yeniden_ornekle(pv[3 * q + i], H, W) for i in range(3)]), z, "p%d" % q, yaz, bos)
        O.dosemele(O.yeniden_ornekle(kr, H, W), z, "kar", yaz, bos)
        print("z%d %dx%d veri %.3f" % (z, W, H, float(v.mean())))
    with open(os.path.join(O.VERI, "iklim.json"), "w", encoding="utf-8") as f:
        json.dump({"ust": UST, "t": {"ofset": 60, "olcek": 2}, "p": {"ofset": 1, "olcek": 5.68, "kok": True},
                   "kar": {"alt": KAR_ALT, "ust": KAR_UST, "erime": ERIME, "ortu": ORTU_ESIK, "yagar": YAGAR_ESIK},
                   "kaynak": "WorldClim 2.1, 1970-2000, 2.5 yay dakikası (Fick ve Hijmans 2017)"}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
