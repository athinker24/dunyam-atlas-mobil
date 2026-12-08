# -*- coding: utf-8 -*-
"""Gerçek Dünya atlası: ortak döşeme yardımcıları.

Döşeme düzeni eşit dereceli (plate carrée), Dünyam uygulamasıyla aynı izdüşüm.
Seviye z'de dünya 1024 * 2^z piksel genişliğinde, 512 * 2^z yüksekliğinde;
döşeme 512 x 512 piksel, yani bir döşeme 180 / 2^z derece. Döşeme (x, y):
x batıdan doğuya 0..2^(z+1)-1, y kuzeyden güneye 0..2^z-1.
Ekvatorda piksel boyu: z0 39 km, z1 19.5, z2 9.8, z3 4.9, z4 2.4, z5 1.2 km.

Ham veriler HAM klasöründe (git'te değil, README.md'de nereden indirildiği yazılı).
"""
from __future__ import annotations

import os

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))       # gercek/
VERI = os.path.join(KOK, "veri")
HAM = os.environ.get("GERCEK_HAM", os.path.join(KOK, "_ham"))
DOSEME = 512


def seviye_boyu(z: int):
    """(yükseklik, genişlik) piksel, numpy dizisi sırasıyla."""
    return 512 * 2 ** z, 1024 * 2 ** z


def doseme_sayisi(z: int):
    return 2 ** (z + 1), 2 ** z


def yeniden_ornekle(a: np.ndarray, H: int, W: int, yontem: str = "en_yakin") -> np.ndarray:
    """Küresel eşit dereceli ızgarayı (H, W) boyuna getirir. Hücre merkezleri
    hizalı: kaynak ve hedef ikisi de -180..180, 90..-90'ı tam kaplar."""
    h, w = a.shape[:2]
    if yontem == "en_yakin":
        yi = ((np.arange(H) + 0.5) * h / H).astype(np.int64)
        xi = ((np.arange(W) + 0.5) * w / W).astype(np.int64)
        return a[yi][:, xi]
    if yontem == "ortalama":
        if h % H == 0 and w % W == 0:
            fy, fx = h // H, w // W
            return a.reshape(H, fy, W, fx, *a.shape[2:]).mean(axis=(1, 3))
        from scipy import ndimage
        return ndimage.zoom(a, (H / h, W / w) + (1,) * (a.ndim - 2), order=1, mode="nearest", grid_mode=True)
    raise ValueError(yontem)


def dosemele(img: np.ndarray, z: int, ad: str, yaz, bos=None):
    """img: (H, W[, k]) seviye boyunda dizi. yaz(parca, yol) dosyayı yazar.
    bos(parca) True dönerse döşeme yazılmaz. Yazılan döşeme listesini döner."""
    nx, ny = doseme_sayisi(z)
    os.makedirs(os.path.join(VERI, ad, str(z)), exist_ok=True)
    var = []
    for y in range(ny):
        for x in range(nx):
            p = img[y * DOSEME:(y + 1) * DOSEME, x * DOSEME:(x + 1) * DOSEME]
            if bos is not None and bos(p):
                continue
            yaz(p, os.path.join(VERI, ad, str(z), "%d_%d" % (x, y)))
            var.append([x, y])
    return var
