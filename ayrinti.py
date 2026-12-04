# -*- coding: utf-8 -*-
"""Yakın ölçekte arazi ayrıntısı için yardımcı doku: data/ayrinti.png.

Uygulama (app.js, gölgelendiricide `erozyon`) yakınlaşınca kabartma gölgesini editör görselinden
yükseklikten hesaplanan gölgeye geçirir ve dağlara Johansen'in aşınma süzgecini (2026, MPL-2.0)
ekler. Süzgecin girdisi taban eğimi ve ayrıntının gücü; ikisi burada, ince yükseklik dokusundan
(data/yukseklik.png, harita dokusunun kutusu) yarı çözünürlükte (~0,066°) hesaplanır:

  R, G = doğu ve kuzey eğimi (m/m), e = clamp(g / 0.25, -1, 1), değer = 0.5 + 0.5·işaret(e)·√|e|
  B    = ayrıntı gücü 0..1: yerel yükseklik farkı (3 doku pikseli Gauss pencerede standart sapma) / 250 m
         (ovalar düz kalsın); denizde 0

Üretilen ayrıntı görüntüdür, veri değildir: ölçüm, kart ve iklim gerçek yükseklikten okur.
veri.yml koşmaz; arazi değişince elle:  python ayrinti.py
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

K = os.path.dirname(os.path.abspath(__file__))
EGIM_UST = 0.25        # kodlanan en büyük eğim (m/m)
FARK_M = 250.0         # bu yükseklik farkında ayrıntı tam güç


def main():
    Image.MAX_IMAGE_PIXELS = None
    d = json.load(open(os.path.join(K, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
    B, ust = d["bounds"], d["doku"]["yukseklik_ust"]
    y = np.asarray(Image.open(os.path.join(K, "data", "yukseklik.png")), np.float32)
    kara = np.asarray(Image.open(os.path.join(K, "data", "doku.png")))[..., 0] > 127
    H, W = y.shape
    m = ndimage.gaussian_filter((y / 255) ** 2 * ust, 0.7)          # 8 bit karekök basamakları yumuşasın
    lat = B[3] - (np.arange(H) + .5) * (B[3] - B[1]) / H
    dx = (B[2] - B[0]) / W * 111320.0 * np.cos(np.radians(lat))[:, None]
    dy = (B[3] - B[1]) / H * 111320.0
    g1, g2 = np.gradient(m)
    gx, gy = g2 / dx, -g1 / dy
    sd = np.sqrt(np.maximum(ndimage.gaussian_filter(m * m, 3) - ndimage.gaussian_filter(m, 3) ** 2, 0))
    guc = np.where(kara, np.clip(sd / FARK_M, 0, 1), 0)
    guc = ndimage.maximum_filter(guc, 3) * ndimage.binary_dilation(kara, iterations=3)   # kıyıda kesilmesin

    def kod(g):
        e = np.clip(g / EGIM_UST, -1, 1)
        return 0.5 + 0.5 * np.sign(e) * np.sqrt(np.abs(e))
    rgb = np.stack([kod(gx), kod(gy), guc], -1)
    # yarı çözünürlük: alan ortalaması (eğim alanı yumuşak, doku çift doğrusal örneklenir)
    h2, w2 = H // 2, W // 2
    rgb = rgb[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2, 3).mean((1, 3))
    yol = os.path.join(K, "data", "ayrinti.png")
    Image.fromarray(np.clip(np.round(rgb * 255), 0, 255).astype(np.uint8)).save(yol, optimize=True)
    print(f"ayrinti.png {w2}x{h2}, {os.path.getsize(yol) // 1024} KB; eğim |g| p99 {np.percentile(np.hypot(gx, gy)[kara], 99):.3f}, "
          f"tam güçte kara %{100 * np.mean(guc[kara] >= 1):.1f}, sıfır güçte kara %{100 * np.mean(guc[kara] < .05):.1f}")


if __name__ == "__main__":
    main()
