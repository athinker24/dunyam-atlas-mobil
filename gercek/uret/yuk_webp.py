# -*- coding: utf-8 -*-
"""Kart yüksekliği döşemelerini (yuk/*/*.png) kayıpsız WebP'ye çevirir; yükseklik
4 m adıma yuvarlanır (en çok 2 m hata); z2'den ince seviyelerde deniz pikselleri
sıfırlanır (kart deniz derinliğini z2'den okur). PNG'nin yaklaşık yarısı. Tarayıcı kayıpsız
WebP'yi bit bit çözer, kart değeri getImageData ile okunur.

    python gercek/uret/yuk_webp.py      # zemin.py ve ince.py'den sonra, dizin.py'den önce
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

ADIM = 4


def main():
    n = 0
    for f in sorted(glob.glob(os.path.join(O.VERI, "yuk", "*", "*.png"))):
        a = np.asarray(Image.open(f).convert("RGB")).copy()
        v = a[..., 0].astype(np.int32) * 256 + a[..., 1]
        v = np.clip(np.round(v / ADIM) * ADIM, 0, 65535).astype(np.int32)
        a[..., 0], a[..., 1] = v >> 8, v & 255
        if int(os.path.basename(os.path.dirname(f))) > 2:
            a[(a[..., 2] & 128) == 0] = 0      # ince seviyede yalnız kara; deniz derinliği z2'den
        Image.fromarray(a).save(f[:-4] + ".webp", "WEBP", lossless=True, quality=100, method=6)
        os.remove(f)
        n += 1
    print("webp", n)


if __name__ == "__main__":
    main()
