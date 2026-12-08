# -*- coding: utf-8 -*-
"""Yakın ölçekte arazi ayrıntısı için yardımcı doku: data/ayrinti.png.

Uygulama (app.js, gölgelendiricide `erozyon`) yakınlaşınca kabartma gölgesini editör görselinden
yükseklikten hesaplanan gölgeye geçirir ve dağlara Johansen'in aşınma süzgecini (2026, MPL-2.0)
ekler. Süzgecin girdisi taban eğimi ve ayrıntının gücü; ikisi burada, ince yükseklik dokusundan
harita dokularıyla aynı yoldan ondalıklı ince yükseklikten (doku._ince_metre) yarı çözünürlükte (~0,066°) hesaplanır:

  R, G = doğu ve kuzey eğimi (m/m), e = clamp(g / 0.25, -1, 1), değer = 0.5 + 0.5·işaret(e)·√|e|
  B    = ayrıntı gücü 0..1: yerel yükseklik farkı (3 doku pikseli Gauss pencerede standart sapma) / 250 m
         (ovalar düz kalsın); denizde 0, kıyıda Gauss ile söner

Üretilen ayrıntı görüntüdür, veri değildir: ölçüm, kart ve iklim gerçek yükseklikten okur.
veri.yml koşmaz; arazi değişince elle:  python uretim/iklim/ayrinti.py
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

K = os.path.dirname(os.path.abspath(__file__))
import sys as _s; _s.path.insert(0, os.path.join(K, "..", "ortak")); import yollar as _Y  # noqa: E402
EGIM_UST = 0.25        # kodlanan en büyük eğim (m/m)
FARK_M = 250.0         # bu yükseklik farkında ayrıntı tam güç


def main():
    import sys
    sys.path.insert(0, K)
    import uret
    import doku
    Image.MAX_IMAGE_PIXELS = None
    d = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
    B = d["bounds"]
    dk = np.asarray(Image.open(os.path.join(_Y.DATA, "doku.png")))
    H, W = dk.shape[:2]
    # ondalıklı ince yükseklik, harita dokularıyla aynı yoldan (tuval + sahibin 16k ayrıntısı; doku._ince_metre).
    # 5 Aralık: önce 8 bitlik karekök kodlu yukseklik.png'den türetiliyordu; basamakları eğimde doku pikseli
    # boyunda kare sıçramalar yapıyor, telefonda yakında "piksel piksel" görünüyordu (sahibi)
    lat = B[3] - (np.arange(H) + .5) * (B[3] - B[1]) / H
    lon = B[0] + (np.arange(W) + .5) * (B[2] - B[0]) / W
    LON, LAT = np.meshgrid(lon, lat)
    w = uret.dunya_yukle()
    can, kara_t, metre = doku._tuval(w)
    CH, CW = can.shape
    cy = (90.0 - LAT) / 180.0 * CH - 0.5; cx = (LON + 180.0) / 360.0 * CW - 0.5
    m, _ = doku._ince_metre(w, metre, cy, cx)
    del can, metre, LON, LAT, cy, cx
    kara = dk[..., 0] > 127
    m = ndimage.gaussian_filter(np.where(kara, np.maximum(m, 0), 0).astype(np.float32), 0.5)
    dx = (B[2] - B[0]) / W * 111320.0 * np.cos(np.radians(lat))[:, None]
    dy = (B[3] - B[1]) / H * 111320.0
    g1, g2 = np.gradient(m)
    gx, gy = g2 / dx, -g1 / dy
    sd = np.sqrt(np.maximum(ndimage.gaussian_filter(m * m, 3) - ndimage.gaussian_filter(m, 3) ** 2, 0))
    # güç: kare yayma (en büyük değer süzgeci) kıyıda kare platolar bırakıyordu; yerine Gauss
    guc = np.clip(ndimage.gaussian_filter(np.clip(sd / FARK_M, 0, 1) * kara, 1.5), 0, 1)

    def kod(g):
        e = np.clip(g / EGIM_UST, -1, 1)
        return 0.5 + 0.5 * np.sign(e) * np.sqrt(np.abs(e))
    rgb = np.stack([kod(gx), kod(gy), guc], -1)
    # yarı çözünürlük: alan ortalaması (uygulama kübik B-spline örnekler, doku pikseli sınırı görünmez)
    h2, w2 = H // 2, W // 2
    rgb = rgb[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2, 3).mean((1, 3))
    yol = os.path.join(_Y.DATA, "ayrinti.png")
    Image.fromarray(np.clip(np.round(rgb * 255), 0, 255).astype(np.uint8)).save(yol, optimize=True)
    print(f"ayrinti.png {w2}x{h2}, {os.path.getsize(yol) // 1024} KB; eğim |g| p99 {np.percentile(np.hypot(gx, gy)[kara], 99):.3f}, "
          f"tam güçte kara %{100 * np.mean(guc[kara] >= 1):.1f}, sıfır güçte kara %{100 * np.mean(guc[kara] < .05):.1f}")


if __name__ == "__main__":
    main()
