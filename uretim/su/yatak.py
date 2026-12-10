"""Nehir yatağı oyması (10 Aralık, SU_TASARIMI.md 1. aşama; sahibi: yatak "Evet, hafifçe").

    python uretim/su/yatak.py        # data/su.json'dan (ince_ag.py'den sonra); ~20 sn

Kabartma gölgesi tuvalden ve sahibin 16k haritasından (~3 km) gelir; nehir çizgisi ince ağın D8 yolundan. İkisi aynı
vadiyi göstermiyordu: yakında çizgi yamaçta kalıyordu (çizgi noktalarının ~%30'u vadi tabanında değil, 10 m
toleransla). Burada çizilen nehirlerin yatağı, harita dokusunun ızgarasında (doku.png ile aynı, ~0,033°) bir derinlik
alanı olarak yazılır; uygulama bunun eğiminden kabartma gölgesine yatak ekler (görüntüdür, veri değildir: ölçüm,
kart ve iklim gerçek yükseklikten okur). Girdi ve yükseklik dokuları değişmez.

Derinlik (0-1): d = 0,2 + 0,15 log10(Q / 50), en çok 1. Vadi yarı genişliği: 0,8 + 0,5 log10(Q / 50) piksel (~3-9 km).
İlk ayar (d 0,25 + 0,25 lq, yarı genişlik 1,2 + 1,3 lq, gölge katsayısı 0,9) sahibine göre "çok derin ve kalın". Kesit
yumuşak V: d (1 − (r / yarı genişlik)²), r kola uzaklık.

Yazar: data/yatak.png (L, 0 = oyulmamış, 255 = en derin).
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)


def main():
    B = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    H, W = np.array(Image.open(os.path.join(_Y.DATA, "doku.png"))).shape[:2]
    su = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
    piks = lambda lo, la: ((B[3] - la) / (B[3] - B[1]) * H - 0.5, (lo - B[0]) / (B[2] - B[0]) * W - 0.5)
    derin = np.zeros((H, W), np.float32); yari = np.zeros((H, W), np.float32)
    for n in su["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), axis=0) / 100.0
        Q = 10 ** (np.asarray(n["q"], float) / 10.0)
        for a in range(len(xy) - 1):
            q = max(Q[a], Q[min(a + 1, len(Q) - 1)])
            lq = np.log10(max(q, 50.0) / 50.0)
            d = min(1.0, 0.2 + 0.15 * lq); w = 0.8 + 0.5 * lq
            (i1, j1), (i2, j2) = piks(*xy[a]), piks(*xy[a + 1])
            m = int(max(abs(i2 - i1), abs(j2 - j1)) * 3) + 2
            ii = np.clip(np.round(np.linspace(i1, i2, m)).astype(int), 0, H - 1)
            jj = np.clip(np.round(np.linspace(j1, j2, m)).astype(int), 0, W - 1)
            derin[ii, jj] = np.maximum(derin[ii, jj], d); yari[ii, jj] = np.maximum(yari[ii, jj], w)
    r, (ri, rj) = ndimage.distance_transform_edt(derin <= 0, return_indices=True)
    d = derin[ri, rj]; w = np.maximum(yari[ri, rj], 1e-3)
    v = np.where(r < w, d * (1 - (r / w) ** 2), 0.0)
    kara = np.array(Image.open(os.path.join(_Y.DATA, "doku.png")))[..., 0] >= 128
    v = ndimage.gaussian_filter(v * kara, 0.5)
    Image.fromarray(np.clip(np.round(v * 255), 0, 255).astype(np.uint8), "L").save(os.path.join(_Y.DATA, "yatak.png"), optimize=True)
    print("yatak.png %dx%d, oyulan kara %%%.1f, %.0f KB" % (W, H, 100 * (v > 0.02)[kara].mean(),
                                                         os.path.getsize(os.path.join(_Y.DATA, "yatak.png")) / 1024))


if __name__ == "__main__":
    main()
